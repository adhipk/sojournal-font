from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess

import pytest
from fontTools.pens.recordingPen import RecordingPen
from fontTools.ttLib import TTFont

from sojournal_font.build import (
    COLOR_LEVEL_VALUES,
    COLOR_PIXEL_BASE,
    DEFAULT_FEATURES,
    DEFAULT_INPUT,
    DITHER_LEVELS,
    DITHER_PIXEL_BASE,
    PIXEL_EM_DIVISOR,
    build_font,
)


@pytest.fixture(scope="module")
def release_fonts(tmp_path_factory: pytest.TempPathFactory) -> dict[str, Path]:
    output = tmp_path_factory.mktemp("release-fonts")
    grayscale = build_font(
        input_path=DEFAULT_INPUT,
        feature_path=DEFAULT_FEATURES,
        output_path=output / "SojournalGrayscale-Regular.ttf",
        family="Sojournal Grayscale",
        pixel_family="grayscale",
        markdown_features=False,
    )
    color = build_font(
        input_path=DEFAULT_INPUT,
        feature_path=DEFAULT_FEATURES,
        output_path=output / "SojournalColor-Regular.ttf",
        family="Sojournal Color",
        pixel_family="color",
        markdown_features=False,
    )
    return {"grayscale": grayscale, "color": color}


@pytest.mark.parametrize(
    ("family", "expected_name", "palette_entries", "mapped_pixels"),
    [
        ("grayscale", "Sojournal Grayscale", 8, 8),
        ("color", "Sojournal Color", 512, 512),
    ],
)
def test_release_font_structure(
    release_fonts: dict[str, Path],
    family: str,
    expected_name: str,
    palette_entries: int,
    mapped_pixels: int,
) -> None:
    font = TTFont(release_fonts[family], lazy=False)
    required_tables = {"cmap", "glyf", "head", "hhea", "hmtx", "maxp", "name", "OS/2", "COLR", "CPAL"}
    assert required_tables <= set(font.keys())
    assert font["name"].getDebugName(1) == expected_name
    assert font["name"].getDebugName(6) == expected_name.replace(" ", "") + "Regular"
    assert font["COLR"].version == 0
    assert len(font["COLR"].ColorLayers) == mapped_pixels
    assert font["CPAL"].numPaletteEntries == palette_entries
    assert len(font["CPAL"].palettes) == 1


def test_every_grayscale_level_is_mapped_and_monotonic(release_fonts: dict[str, Path]) -> None:
    font = TTFont(release_fonts["grayscale"])
    cmap = font.getBestCmap()
    advance = round(font["head"].unitsPerEm / PIXEL_EM_DIVISOR)
    colors = font["CPAL"].palettes[0]

    for level in range(DITHER_LEVELS):
        glyph = cmap[DITHER_PIXEL_BASE + level]
        assert glyph == f"px_dither_{level}"
        assert font["hmtx"].metrics[glyph][0] == advance
        assert len(font["COLR"].ColorLayers[glyph]) == 1

    assert [color.red for color in colors] == sorted(
        (color.red for color in colors), reverse=True
    )
    assert all(color.red == color.green == color.blue for color in colors)


def test_every_color_combination_is_mapped_to_one_glyph(release_fonts: dict[str, Path]) -> None:
    font = TTFont(release_fonts["color"])
    cmap = font.getBestCmap()
    advance = round(font["head"].unitsPerEm / PIXEL_EM_DIVISOR)

    for red in range(8):
        for green in range(8):
            for blue in range(8):
                index = red * 64 + green * 8 + blue
                glyph = cmap[COLOR_PIXEL_BASE + index]
                assert glyph == f"px_color_{red}{green}{blue}"
                assert font["hmtx"].metrics[glyph][0] == advance
                layers = font["COLR"].ColorLayers[glyph]
                assert len(layers) == 1
                assert layers[0].colorID == index

    palette = font["CPAL"].palettes[0]
    for red in range(8):
        for green in range(8):
            for blue in range(8):
                index = red * 64 + green * 8 + blue
                color = palette[index]
                assert color.red == COLOR_LEVEL_VALUES[red]
                assert color.green == COLOR_LEVEL_VALUES[green]
                assert color.blue == COLOR_LEVEL_VALUES[blue]
                assert color.alpha == 255


@pytest.mark.parametrize("family", ["grayscale", "color"])
def test_all_glyph_outlines_decompile_and_draw(
    release_fonts: dict[str, Path], family: str
) -> None:
    font = TTFont(release_fonts[family], lazy=False)
    glyph_set = font.getGlyphSet()
    for glyph_name in font.getGlyphOrder():
        pen = RecordingPen()
        glyph_set[glyph_name].draw(pen)


@pytest.mark.parametrize("family", ["grayscale", "color"])
def test_ordinary_ascii_is_preserved(
    release_fonts: dict[str, Path], family: str
) -> None:
    source = TTFont(DEFAULT_INPUT)
    built = TTFont(release_fonts[family])
    source_cmap = source.getBestCmap()
    built_cmap = built.getBestCmap()
    for codepoint in range(0x20, 0x7F):
        source_glyph = source_cmap[codepoint]
        assert built_cmap[codepoint] == source_glyph
        assert built["hmtx"].metrics[source_glyph] == source["hmtx"].metrics[source_glyph]


@pytest.mark.parametrize("family", ["grayscale", "color"])
def test_font_round_trips_through_fonttools(
    release_fonts: dict[str, Path], family: str, tmp_path: Path
) -> None:
    font = TTFont(release_fonts[family], lazy=False)
    rewritten = tmp_path / f"{family}.ttf"
    font.save(rewritten)
    reopened = TTFont(rewritten, lazy=False)
    assert reopened["maxp"].numGlyphs == len(reopened.getGlyphOrder())
    assert reopened["head"].unitsPerEm == 2048


@pytest.mark.parametrize("family", ["grayscale", "color"])
def test_release_font_stays_under_one_megabyte(
    release_fonts: dict[str, Path], family: str
) -> None:
    assert release_fonts[family].stat().st_size < 1_000_000


@pytest.mark.parametrize(
    ("family", "text", "expected_count"),
    [
        ("grayscale", "".join(chr(DITHER_PIXEL_BASE + i) for i in range(8)), 8),
        ("color", "".join(chr(COLOR_PIXEL_BASE + i) for i in range(512)), 512),
        ("grayscale", "Ordinary ASCII text 123", 23),
        ("color", "Ordinary ASCII text 123", 23),
    ],
)
def test_harfbuzz_shapes_pixel_and_text_runs(
    release_fonts: dict[str, Path], family: str, text: str, expected_count: int
) -> None:
    hb_shape = shutil.which("hb-shape")
    if hb_shape is None:
        pytest.skip("hb-shape is not installed")
    result = subprocess.run(
        [hb_shape, str(release_fonts[family]), text, "--output-format=json"],
        check=True,
        capture_output=True,
        text=True,
    )
    shaped = json.loads(result.stdout)
    assert len(shaped) == expected_count


def test_demo_covers_paste_render_family_switch_and_png_copy() -> None:
    html = (Path(__file__).parents[1] / "docs/base64-image.html").read_text()
    assert "addEventListener('paste'" in html
    assert "source.addEventListener('input', scheduleRender)" in html
    assert "addEventListener('change', renderSource)" in html
    assert '<option value="grayscale">' in html
    assert '<option value="color">' in html
    assert "new ClipboardItem({ 'image/png': blob })" in html
    assert "output.addEventListener('copy'" in html
    assert "https://github.com/adhipk/sojournal-font" in html
