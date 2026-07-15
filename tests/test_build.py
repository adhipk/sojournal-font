from pathlib import Path

from fontTools.ttLib import TTFont

from sojournal_font.build import (
    COLOR_PIXEL_BASE,
    CUSTOM_GLYPHS,
    CODE_TEXT_ADVANCE_EM,
    DEFAULT_FEATURES,
    DEFAULT_INPUT,
    HEADING_LEVELS,
    DITHER_LEVELS,
    DITHER_PIXEL_BASE,
    PIXEL_EM_DIVISOR,
    TABLE_TEXT_ADVANCE_EM,
    build_font,
)


def _name_values(font: TTFont, name_id: int) -> set[str]:
    return {record.toUnicode() for record in font["name"].names if record.nameID == name_id}


def _gsub_feature_tags(font: TTFont) -> set[str]:
    gsub = font["GSUB"].table
    return {record.FeatureTag for record in gsub.FeatureList.FeatureRecord}


def test_builds_renamed_font_with_markdown_glyphs(tmp_path: Path) -> None:
    output_path = build_font(
        input_path=DEFAULT_INPUT,
        feature_path=DEFAULT_FEATURES,
        output_path=tmp_path / "SojournalSans-Regular.ttf",
    )

    font = TTFont(output_path)
    assert "Sojournal Sans" in _name_values(font, 1)
    assert "Sojournal Sans Regular" in _name_values(font, 4)
    assert CUSTOM_GLYPHS <= set(font.getGlyphOrder())


def test_build_adds_ligature_and_contextual_features(tmp_path: Path) -> None:
    output_path = build_font(
        input_path=DEFAULT_INPUT,
        feature_path=DEFAULT_FEATURES,
        output_path=tmp_path / "SojournalSans-Regular.ttf",
    )

    font = TTFont(output_path)
    assert {"liga", "calt"} <= _gsub_feature_tags(font)


def test_build_adds_eight_monochrome_dither_glyphs(tmp_path: Path) -> None:
    output_path = build_font(
        input_path=DEFAULT_INPUT,
        feature_path=DEFAULT_FEATURES,
        output_path=tmp_path / "SojournalSans-Regular.ttf",
    )

    font = TTFont(output_path)
    cmap = font.getBestCmap()
    assert {"COLR", "CPAL"} <= set(font.keys())
    assert cmap[DITHER_PIXEL_BASE] == "px_dither_0"
    assert cmap[DITHER_PIXEL_BASE + DITHER_LEVELS - 1] == "px_dither_7"
    assert font["hmtx"].metrics["px_dither_7"][0] == round(font["head"].unitsPerEm / PIXEL_EM_DIVISOR)


def test_build_adds_one_glyph_per_quantized_color(tmp_path: Path) -> None:
    output_path = build_font(
        input_path=DEFAULT_INPUT,
        feature_path=DEFAULT_FEATURES,
        output_path=tmp_path / "SojournalColor-Regular.ttf",
        family="Sojournal Color",
        pixel_family="color",
    )

    font = TTFont(output_path)
    cmap = font.getBestCmap()
    assert {"COLR", "CPAL"} <= set(font.keys())
    assert cmap[COLOR_PIXEL_BASE] == "px_color_000"
    assert cmap[COLOR_PIXEL_BASE + 511] == "px_color_777"
    assert font["hmtx"].metrics["px_color_777"][0] == round(font["head"].unitsPerEm / PIXEL_EM_DIVISOR)


def test_build_adds_heading_variants(tmp_path: Path) -> None:
    output_path = build_font(
        input_path=DEFAULT_INPUT,
        feature_path=DEFAULT_FEATURES,
        output_path=tmp_path / "SojournalSans-Regular.ttf",
    )

    font = TTFont(output_path)
    glyphs = set(font.getGlyphOrder())
    assert {f"h.md_h{level}" for level in HEADING_LEVELS} <= glyphs
    assert {f"space.md_h{level}" for level in HEADING_LEVELS} <= glyphs


def test_problem_marker_glyph_metrics(tmp_path: Path) -> None:
    output_path = build_font(
        input_path=DEFAULT_INPUT,
        feature_path=DEFAULT_FEATURES,
        output_path=tmp_path / "SojournalSans-Regular.ttf",
    )

    font = TTFont(output_path)
    assert font["hmtx"].metrics["md_code_fence"][0] == 0
    assert font["hmtx"].metrics["md_inline_code_fence_literal"][0] > 0
    assert font["hmtx"].metrics["md_code_fence_open"][0] == 0
    assert font["hmtx"].metrics["md_code_fence_close"][0] == 0
    assert font["hmtx"].metrics["md_h1_marker"][0] == 0
    assert font["hmtx"].metrics["md_list_bullet"][0] == 4096
    assert font["hmtx"].metrics["md_task_checked_item"][0] == 4096
    assert font["hmtx"].metrics["md_blockquote_marker"][0] == 2560
    assert font["hmtx"].metrics["md_thematic_break"][0] > 20000
    assert font["hmtx"].metrics["md_table_pipe"][0] > 0
    assert font["hmtx"].metrics["md_table_separator_full"][0] > 25000
    assert font["hmtx"].metrics["md_table_separator_plain"][0] > 9000
    assert font["hmtx"].metrics["md_link_url_marker"][0] == 0
    assert font["hmtx"].metrics["md_link_ref_marker"][0] == 0
    assert font["hmtx"].metrics["h.md_hidden"][0] == 0
    assert font["hmtx"].metrics["slash.md_hidden"][0] == 0
    table_advance = round(font["head"].unitsPerEm * TABLE_TEXT_ADVANCE_EM)
    code_advance = round(font["head"].unitsPerEm * CODE_TEXT_ADVANCE_EM)
    assert font["hmtx"].metrics["md_table_pipe"][0] == table_advance
    assert font["hmtx"].metrics["h.md_table"][0] == table_advance
    assert font["hmtx"].metrics["h.md_code"][0] == code_advance
