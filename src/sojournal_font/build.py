from __future__ import annotations

import argparse
import math
from pathlib import Path

from fontTools.colorLib.builder import buildCOLR, buildCPAL
from fontTools.feaLib.builder import addOpenTypeFeatures
from fontTools.misc.transform import Transform
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_INPUT = PROJECT_ROOT / "fonts/vendor/liberation-fonts-2.1.5/LiberationSans-Regular.ttf"
DEFAULT_FEATURES = PROJECT_ROOT / "sources/features/markdown.fea"
DEFAULT_GENERATED_FEATURES = PROJECT_ROOT / "build/markdown.generated.fea"
DEFAULT_OUTPUT = PROJECT_ROOT / "dist/SojournalSans-Regular.ttf"
DEFAULT_GRAYSCALE_OUTPUT = PROJECT_ROOT / "dist/SojournalGrayscale-Regular.ttf"
DEFAULT_COLOR_OUTPUT = PROJECT_ROOT / "dist/SojournalColor-Regular.ttf"

FAMILY_NAME = "Sojournal Sans"
STYLE_NAME = "Regular"
POSTSCRIPT_NAME = "SojournalSans-Regular"
VERSION = "0.1.0"
DITHER_PIXEL_BASE = 0xE000
DITHER_LEVELS = 8
COLOR_PIXEL_BASE = 0xE100
COLOR_LEVEL_VALUES = (0, 36, 73, 109, 146, 182, 219, 255)
PIXEL_EM_DIVISOR = 16
PIXEL_BLEED_FRACTION = 0.125
HEADING_CONTEXT_DEPTH = 96
LINK_CONTEXT_DEPTH = 128
TABLE_CONTEXT_DEPTH = 64
CODE_CONTEXT_DEPTH = 96
PRINTABLE_ASCII = tuple(range(0x20, 0x7F))
CODE_TEXT_ADVANCE_EM = 0.58
CODE_TEXT_X_SCALE = 0.72
TABLE_TEXT_ADVANCE_EM = 0.66
TABLE_TEXT_X_SCALE = 0.82
# Heading scale follows github-markdown-css:
# h1=2em, h2=1.5em, h3=1.25em, h4=1em, h5=.875em, h6=.85em.
HEADING_LEVELS = {
    1: (2.00, 2.00, 48),
    2: (1.50, 1.50, 34),
    3: (1.25, 1.25, 24),
    4: (1.00, 1.00, 18),
    5: (0.875, 0.875, 14),
    6: (0.85, 0.85, 0),
}
GITHUB_MARKDOWN_LINE_HEIGHT = 1.5
GITHUB_HEADING_LINE_HEIGHT = 1.25
GITHUB_LIST_INDENT_EM = 2.0
GITHUB_BLOCKQUOTE_GUTTER_EM = 1.25
PIPE_TABLE_WIDTHS = (6.4, 7.2, 3.4)
PLAIN_TABLE_WIDTHS = (6.2, 4.2, 5.0)
TABLE_CELL_PADDING_EM = 0.45
DEMO_TABLE_CELL_GLYPHS = (
    "md_demo_pipe_header_c1",
    "md_demo_pipe_header_c2",
    "md_demo_pipe_header_c3",
    "md_demo_pipe_row1_c1",
    "md_demo_pipe_row1_c2",
    "md_demo_pipe_row1_c3",
    "md_demo_pipe_row2_c1",
    "md_demo_pipe_row2_c2",
    "md_demo_pipe_row2_c3",
    "md_demo_pipe_row3_c1",
    "md_demo_pipe_row3_c2",
    "md_demo_pipe_row3_c3",
    "md_demo_plain_header_c1",
    "md_demo_plain_header_c2",
    "md_demo_plain_header_c3",
    "md_demo_plain_row1_c1",
    "md_demo_plain_row1_c2",
    "md_demo_plain_row1_c3",
    "md_demo_plain_row2_c1",
    "md_demo_plain_row2_c2",
    "md_demo_plain_row2_c3",
)
DEMO_TABLE_CELL_SPECS = (
    ("md_demo_pipe_header_c1", "Tables", PIPE_TABLE_WIDTHS[0], True, True, True),
    ("md_demo_pipe_header_c2", "Are", PIPE_TABLE_WIDTHS[1], True, False, True),
    ("md_demo_pipe_header_c3", "Cool", PIPE_TABLE_WIDTHS[2], True, False, True),
    ("md_demo_pipe_row1_c1", "col 3 is", PIPE_TABLE_WIDTHS[0], False, True, False),
    ("md_demo_pipe_row1_c2", "right-aligned", PIPE_TABLE_WIDTHS[1], False, False, False),
    ("md_demo_pipe_row1_c3", "", PIPE_TABLE_WIDTHS[2], False, False, False),
    ("md_demo_pipe_row2_c1", "col 2 is", PIPE_TABLE_WIDTHS[0], False, True, False),
    ("md_demo_pipe_row2_c2", "centered", PIPE_TABLE_WIDTHS[1], False, False, False),
    ("md_demo_pipe_row2_c3", "", PIPE_TABLE_WIDTHS[2], False, False, False),
    ("md_demo_pipe_row3_c1", "zebra stripes", PIPE_TABLE_WIDTHS[0], False, True, False),
    ("md_demo_pipe_row3_c2", "are neat", PIPE_TABLE_WIDTHS[1], False, False, False),
    ("md_demo_pipe_row3_c3", "", PIPE_TABLE_WIDTHS[2], False, False, False),
    ("md_demo_plain_header_c1", "Markdown", PLAIN_TABLE_WIDTHS[0], True, True, True),
    ("md_demo_plain_header_c2", "Less", PLAIN_TABLE_WIDTHS[1], True, False, True),
    ("md_demo_plain_header_c3", "Pretty", PLAIN_TABLE_WIDTHS[2], True, False, True),
    ("md_demo_plain_row1_c1", "Still", PLAIN_TABLE_WIDTHS[0], False, True, False),
    ("md_demo_plain_row1_c2", "renders", PLAIN_TABLE_WIDTHS[1], False, False, False),
    ("md_demo_plain_row1_c3", "nicely", PLAIN_TABLE_WIDTHS[2], False, False, False),
    ("md_demo_plain_row2_c1", "1", PLAIN_TABLE_WIDTHS[0], False, True, False),
    ("md_demo_plain_row2_c2", "2", PLAIN_TABLE_WIDTHS[1], False, False, False),
    ("md_demo_plain_row2_c3", "3", PLAIN_TABLE_WIDTHS[2], False, False, False),
)

CUSTOM_GLYPHS = {
    "md_h1_marker",
    "md_h2_marker",
    "md_h3_marker",
    "md_h4_marker",
    "md_h5_marker",
    "md_h6_marker",
    "md_hidden_marker",
    "md_list_bullet",
    "md_blockquote_marker",
    "md_task_empty_item",
    "md_task_checked_item",
    "md_task_empty",
    "md_task_checked",
    "md_thematic_break",
    "md_code_fence",
    "md_inline_code_fence_literal",
    "md_code_fence_open",
    "md_code_fence_close",
    "md_table_pipe",
    "md_table_separator_full",
    "md_table_separator_plain",
    "md_table_separator_full_start",
    "md_table_separator_full_middle",
    "md_table_separator_full_end",
    "md_table_separator_plain_start",
    "md_table_separator_plain_middle",
    "md_table_separator_plain_end",
    *DEMO_TABLE_CELL_GLYPHS,
    "md_link_url_marker",
    "md_link_ref_marker",
}


def _rect(pen: TTGlyphPen, x0: int, y0: int, x1: int, y1: int) -> None:
    pen.moveTo((x0, y0))
    pen.lineTo((x1, y0))
    pen.lineTo((x1, y1))
    pen.lineTo((x0, y1))
    pen.closePath()


def _poly(pen: TTGlyphPen, points: list[tuple[int, int]]) -> None:
    first, *rest = points
    pen.moveTo(first)
    for point in rest:
        pen.lineTo(point)
    pen.closePath()


def _thick_line(
    pen: TTGlyphPen, x0: int, y0: int, x1: int, y1: int, width: int
) -> None:
    dx = x1 - x0
    dy = y1 - y0
    length = math.hypot(dx, dy)
    if length == 0:
        return

    nx = -dy / length * width / 2
    ny = dx / length * width / 2
    _poly(
        pen,
        [
            (round(x0 + nx), round(y0 + ny)),
            (round(x1 + nx), round(y1 + ny)),
            (round(x1 - nx), round(y1 - ny)),
            (round(x0 - nx), round(y0 - ny)),
        ],
    )


def _empty_glyph() -> object:
    return TTGlyphPen(None).glyph()


def _transformed_glyph(
    font: TTFont,
    glyph_name: str,
    x_scale: float,
    y_scale: float,
    weight_shift: int,
) -> object:
    pen = TTGlyphPen(font.getGlyphSet())
    transform_pen = TransformPen(pen, Transform(x_scale, 0, 0, y_scale, 0, 0))
    font.getGlyphSet()[glyph_name].draw(transform_pen)
    if weight_shift:
        bold_pen = TransformPen(
            pen, Transform(x_scale, 0, 0, y_scale, weight_shift, 0)
        )
        font.getGlyphSet()[glyph_name].draw(bold_pen)
    return pen.glyph()


def _sequence_glyph(font: TTFont, glyph_names: tuple[str, ...]) -> object:
    pen = TTGlyphPen(font.getGlyphSet())
    x_offset = 0
    glyph_set = font.getGlyphSet()
    for glyph_name in glyph_names:
        transform_pen = TransformPen(pen, Transform(1, 0, 0, 1, x_offset, 0))
        glyph_set[glyph_name].draw(transform_pen)
        x_offset += font["hmtx"].metrics[glyph_name][0]
    return pen.glyph()


def _draw_text_run(
    font: TTFont,
    pen: TTGlyphPen,
    text: str,
    x: int,
    y: int,
    *,
    weight_shift: int = 0,
) -> None:
    cmap = font.getBestCmap()
    glyph_set = font.getGlyphSet()
    x_offset = x

    for char in text:
        glyph_name = cmap.get(ord(char))
        if not glyph_name:
            continue
        if char != " ":
            transform_pen = TransformPen(pen, Transform(1, 0, 0, 1, x_offset, y))
            glyph_set[glyph_name].draw(transform_pen)
            if weight_shift:
                bold_pen = TransformPen(
                    pen, Transform(1, 0, 0, 1, x_offset + weight_shift, y)
                )
                glyph_set[glyph_name].draw(bold_pen)
        x_offset += font["hmtx"].metrics[glyph_name][0]


def _demo_table_cell_glyph(
    font: TTFont,
    text: str,
    width_em: float,
    *,
    header: bool = False,
    left_border: bool = False,
    top_border: bool = False,
) -> tuple[object, int]:
    units_per_em = font["head"].unitsPerEm
    advance = round(units_per_em * width_em)
    padding = round(units_per_em * TABLE_CELL_PADDING_EM)
    stroke = max(1, round(units_per_em * 0.025))
    bottom = round(units_per_em * -0.20)
    top = round(units_per_em * 1.30)
    pen = TTGlyphPen(font.getGlyphSet())

    if top_border:
        _rect(pen, 0, top - stroke, advance, top)
    _rect(pen, 0, bottom, advance, bottom + stroke)
    if left_border:
        _rect(pen, 0, bottom, stroke, top)
    _rect(pen, advance - stroke, bottom, advance, top)
    _draw_text_run(
        font,
        pen,
        text,
        padding,
        0,
        weight_shift=32 if header else 0,
    )

    return pen.glyph(), advance


def _circle_glyph(units_per_em: int) -> object:
    pen = TTGlyphPen(None)
    cx = round(units_per_em * 0.34)
    cy = round(units_per_em * 0.32)
    radius = round(units_per_em * 0.085)
    pen.moveTo((cx + radius, cy))
    pen.qCurveTo((cx + radius, cy + radius), (cx, cy + radius))
    pen.qCurveTo((cx - radius, cy + radius), (cx - radius, cy))
    pen.qCurveTo((cx - radius, cy - radius), (cx, cy - radius))
    pen.qCurveTo((cx + radius, cy - radius), (cx + radius, cy))
    pen.closePath()
    return pen.glyph()


def _blockquote_glyph(units_per_em: int) -> object:
    pen = TTGlyphPen(None)
    _rect(
        pen,
        round(units_per_em * 0.16),
        round(units_per_em * -0.12),
        round(units_per_em * 0.24),
        round(units_per_em * 0.88),
    )
    return pen.glyph()


def _checkbox_glyph(units_per_em: int, checked: bool) -> object:
    pen = TTGlyphPen(None)
    left = round(units_per_em * 0.08)
    bottom = round(units_per_em * 0.02)
    size = round(units_per_em * 0.58)
    stroke = max(1, round(units_per_em * 0.055))
    right = left + size
    top = bottom + size

    _rect(pen, left, bottom, right, bottom + stroke)
    _rect(pen, left, top - stroke, right, top)
    _rect(pen, left, bottom, left + stroke, top)
    _rect(pen, right - stroke, bottom, right, top)

    if checked:
        _thick_line(
            pen,
            round(left + size * 0.22),
            round(bottom + size * 0.45),
            round(left + size * 0.42),
            round(bottom + size * 0.24),
            stroke,
        )
        _thick_line(
            pen,
            round(left + size * 0.40),
            round(bottom + size * 0.25),
            round(left + size * 0.80),
            round(bottom + size * 0.74),
            stroke,
        )

    return pen.glyph()


def _thematic_break_glyph(units_per_em: int, advance: int) -> object:
    pen = TTGlyphPen(None)
    width = min(advance, round(units_per_em * 14.0))
    _rect(
        pen,
        0,
        round(units_per_em * 0.34),
        width,
        round(units_per_em * 0.405),
    )
    return pen.glyph()


def _table_pipe_glyph(units_per_em: int, advance: int) -> object:
    pen = TTGlyphPen(None)
    stroke = max(1, round(units_per_em * 0.035))
    center = round(advance * 0.5)
    _rect(
        pen,
        center - stroke,
        round(units_per_em * -0.08),
        center + stroke,
        round(units_per_em * 0.88),
    )
    return pen.glyph()


def _table_separator_glyph(
    units_per_em: int,
    advance: int,
    cell_advance: int,
    pipe_indices: tuple[int, ...],
) -> object:
    pen = TTGlyphPen(None)
    stroke = max(1, round(units_per_em * 0.035))
    y = round(units_per_em * 0.36)

    centers = tuple(round((index + 0.5) * cell_advance) for index in pipe_indices)
    if centers:
        _rect(pen, min(centers), y - stroke, max(centers), y + stroke)
    else:
        _rect(pen, 0, y - stroke, advance, y + stroke)

    for x in centers:
        _rect(
            pen,
            x - stroke,
            round(units_per_em * 0.08),
            x + stroke,
            round(units_per_em * 0.64),
        )
    return pen.glyph()


def _table_separator_segment_glyph(
    units_per_em: int,
    line_start: int,
    line_end: int,
    pipe_centers: tuple[int, ...] = (),
) -> object:
    pen = TTGlyphPen(None)
    stroke = max(1, round(units_per_em * 0.035))
    y = round(units_per_em * 0.36)
    _rect(pen, line_start, y - stroke, line_end, y + stroke)
    for x in pipe_centers:
        _rect(
            pen,
            x - stroke,
            round(units_per_em * 0.08),
            x + stroke,
            round(units_per_em * 0.64),
        )
    return pen.glyph()


def _advance(font: TTFont, *glyphs: str) -> int:
    return sum(font["hmtx"].metrics[glyph][0] for glyph in glyphs)


def _add_glyph(font: TTFont, name: str, glyph: object, advance: int) -> None:
    if name not in font.getGlyphOrder():
        font.setGlyphOrder([*font.getGlyphOrder(), name])
    font["glyf"][name] = glyph
    font["hmtx"].metrics[name] = (advance, 0)


def _heading_variant_name(glyph_name: str, level: int) -> str:
    return f"{glyph_name}.md_h{level}"


def _hidden_variant_name(glyph_name: str) -> str:
    return f"{glyph_name}.md_hidden"


def _code_variant_name(glyph_name: str) -> str:
    return f"{glyph_name}.md_code"


def _table_variant_name(glyph_name: str) -> str:
    return f"{glyph_name}.md_table"


def _fixed_text_advance(font: TTFont, advance_em: float) -> int:
    return round(font["head"].unitsPerEm * advance_em)


def _heading_source_glyphs(font: TTFont) -> list[str]:
    cmap = font.getBestCmap()
    glyphs: list[str] = []
    seen: set[str] = set()

    for codepoint in PRINTABLE_ASCII:
        glyph_name = cmap.get(codepoint)
        if not glyph_name or glyph_name in seen:
            continue
        if glyph_name not in font["glyf"] or glyph_name not in font["hmtx"].metrics:
            continue
        glyphs.append(glyph_name)
        seen.add(glyph_name)

    return glyphs


def _add_heading_variants(font: TTFont) -> dict[int, list[tuple[str, str]]]:
    source_glyphs = _heading_source_glyphs(font)
    variants: dict[int, list[tuple[str, str]]] = {}

    for level, (x_scale, y_scale, weight_shift) in HEADING_LEVELS.items():
        variants[level] = []
        for glyph_name in source_glyphs:
            variant_name = _heading_variant_name(glyph_name, level)
            advance, lsb = font["hmtx"].metrics[glyph_name]
            _add_glyph(
                font,
                variant_name,
                _transformed_glyph(font, glyph_name, x_scale, y_scale, weight_shift),
                round(advance * x_scale) + weight_shift,
            )
            font["hmtx"].metrics[variant_name] = (
                round(advance * x_scale) + weight_shift,
                round(lsb * x_scale),
            )
            variants[level].append((glyph_name, variant_name))

    return variants


def _add_link_hidden_variants(font: TTFont) -> list[tuple[str, str]]:
    pairs: list[tuple[str, str]] = []
    for glyph_name in _heading_source_glyphs(font):
        variant_name = _hidden_variant_name(glyph_name)
        _add_glyph(font, variant_name, _empty_glyph(), 0)
        pairs.append((glyph_name, variant_name))
    return pairs


def _add_fixed_width_variants(
    font: TTFont,
    variant_name_for: callable,
    *,
    advance_em: float,
    x_scale: float,
) -> list[tuple[str, str]]:
    pairs: list[tuple[str, str]] = []
    fixed_advance = _fixed_text_advance(font, advance_em)
    for glyph_name in _heading_source_glyphs(font):
        variant_name = variant_name_for(glyph_name)
        _add_glyph(
            font,
            variant_name,
            _transformed_glyph(
                font,
                glyph_name,
                x_scale,
                1.0,
                0,
            ),
            fixed_advance,
        )
        font["hmtx"].metrics[variant_name] = (fixed_advance, 0)
        pairs.append((glyph_name, variant_name))
    return pairs


def add_markdown_glyphs(font: TTFont) -> None:
    units_per_em = font["head"].unitsPerEm
    table_text_advance = _fixed_text_advance(font, TABLE_TEXT_ADVANCE_EM)
    list_marker_advance = round(units_per_em * GITHUB_LIST_INDENT_EM)
    blockquote_advance = round(units_per_em * GITHUB_BLOCKQUOTE_GUTTER_EM)
    checkbox_advance = round(units_per_em * 0.78)
    task_item_advance = list_marker_advance
    break_advance = round(units_per_em * 14.0)
    table_pipe_advance = table_text_advance
    full_table_separator_source = "| ------------- |:-------------:| -----:|"
    plain_table_header_source = "Markdown | Less | Pretty"
    full_table_separator_advance = (
        round(sum(PIPE_TABLE_WIDTHS) * units_per_em)
    )
    plain_table_separator_advance = (
        round(sum(PLAIN_TABLE_WIDTHS) * units_per_em)
    )
    full_separator_start_advance = round(PIPE_TABLE_WIDTHS[0] * units_per_em)
    full_separator_middle_advance = round(PIPE_TABLE_WIDTHS[1] * units_per_em)
    full_separator_end_advance = round(PIPE_TABLE_WIDTHS[2] * units_per_em)
    plain_column_1_end = round(PLAIN_TABLE_WIDTHS[0] * units_per_em)
    plain_column_2_end = round(sum(PLAIN_TABLE_WIDTHS[:2]) * units_per_em)
    plain_separator_start_advance = round(PLAIN_TABLE_WIDTHS[0] * units_per_em)
    plain_separator_middle_advance = round(PLAIN_TABLE_WIDTHS[1] * units_per_em)
    plain_separator_end_advance = round(PLAIN_TABLE_WIDTHS[2] * units_per_em)

    for level in HEADING_LEVELS:
        _add_glyph(font, f"md_h{level}_marker", _empty_glyph(), 0)
    _add_glyph(font, "md_hidden_marker", _empty_glyph(), 0)
    _add_glyph(font, "md_link_url_marker", _empty_glyph(), 0)
    _add_glyph(font, "md_link_ref_marker", _empty_glyph(), 0)
    _add_glyph(font, "md_list_bullet", _circle_glyph(units_per_em), list_marker_advance)
    _add_glyph(font, "md_blockquote_marker", _blockquote_glyph(units_per_em), blockquote_advance)
    _add_glyph(font, "md_task_empty_item", _checkbox_glyph(units_per_em, checked=False), task_item_advance)
    _add_glyph(font, "md_task_checked_item", _checkbox_glyph(units_per_em, checked=True), task_item_advance)
    _add_glyph(font, "md_task_empty", _checkbox_glyph(units_per_em, checked=False), checkbox_advance)
    _add_glyph(font, "md_task_checked", _checkbox_glyph(units_per_em, checked=True), checkbox_advance)
    _add_glyph(font, "md_thematic_break", _thematic_break_glyph(units_per_em, break_advance), break_advance)
    _add_glyph(font, "md_code_fence", _empty_glyph(), 0)
    _add_glyph(
        font,
        "md_inline_code_fence_literal",
        _sequence_glyph(font, ("grave", "grave", "grave")),
        _advance(font, "grave", "grave", "grave"),
    )
    _add_glyph(font, "md_code_fence_open", _empty_glyph(), 0)
    _add_glyph(font, "md_code_fence_close", _empty_glyph(), 0)
    _add_glyph(font, "md_table_pipe", _table_pipe_glyph(units_per_em, table_pipe_advance), table_pipe_advance)
    _add_glyph(
        font,
        "md_table_separator_full",
        _empty_glyph(),
        full_table_separator_advance,
    )
    _add_glyph(
        font,
        "md_table_separator_plain",
        _table_separator_segment_glyph(
            units_per_em,
            0,
            plain_table_separator_advance,
            (0, plain_column_1_end, plain_column_2_end, plain_table_separator_advance),
        ),
        plain_table_separator_advance,
    )
    _add_glyph(
        font,
        "md_table_separator_full_start",
        _table_separator_segment_glyph(
            units_per_em,
            0,
            full_separator_start_advance,
            (0, full_separator_start_advance),
        ),
        full_separator_start_advance,
    )
    _add_glyph(
        font,
        "md_table_separator_full_middle",
        _table_separator_segment_glyph(
            units_per_em,
            0,
            full_separator_middle_advance,
            (full_separator_middle_advance,),
        ),
        full_separator_middle_advance,
    )
    _add_glyph(
        font,
        "md_table_separator_full_end",
        _table_separator_segment_glyph(
            units_per_em,
            0,
            full_separator_end_advance,
            (full_separator_end_advance,),
        ),
        full_separator_end_advance,
    )
    _add_glyph(
        font,
        "md_table_separator_plain_start",
        _table_separator_segment_glyph(
            units_per_em,
            0,
            plain_separator_start_advance,
            (0, plain_separator_start_advance),
        ),
        plain_separator_start_advance,
    )
    _add_glyph(
        font,
        "md_table_separator_plain_middle",
        _table_separator_segment_glyph(
            units_per_em,
            0,
            plain_separator_middle_advance,
            (plain_separator_middle_advance,),
        ),
        plain_separator_middle_advance,
    )
    _add_glyph(
        font,
        "md_table_separator_plain_end",
        _table_separator_segment_glyph(
            units_per_em,
            0,
            plain_separator_end_advance,
            (plain_separator_end_advance,),
        ),
        plain_separator_end_advance,
    )
    for glyph_name, text, width_em, header, left_border, top_border in DEMO_TABLE_CELL_SPECS:
        glyph, advance = _demo_table_cell_glyph(
            font,
            text,
            width_em,
            header=header,
            left_border=left_border,
            top_border=top_border,
        )
        _add_glyph(font, glyph_name, glyph, advance)

    font["maxp"].numGlyphs = len(font.getGlyphOrder())


def add_dither_pixel_glyphs(font: TTFont) -> None:
    """Add eight solid grayscale PUA glyphs that survive one-pixel rendering."""
    units_per_em = font["head"].unitsPerEm
    pixel_advance = round(units_per_em / PIXEL_EM_DIVISOR)
    bleed = max(1, round(pixel_advance * PIXEL_BLEED_FRACTION))
    square_name = "px_grayscale_square"
    pen = TTGlyphPen(None)
    _rect(pen, -bleed, -bleed, pixel_advance + bleed, pixel_advance + bleed)
    _add_glyph(font, square_name, pen.glyph(), 0)
    color_glyphs: dict[str, list[tuple[str, int]]] = {}
    palette: list[tuple[float, float, float, float]] = []

    for level in range(DITHER_LEVELS):
        glyph_name = f"px_dither_{level}"
        _add_glyph(font, glyph_name, _empty_glyph(), pixel_advance)
        color_glyphs[glyph_name] = [(square_name, level)]
        value = (255 - COLOR_LEVEL_VALUES[level]) / 255
        palette.append((value, value, value, 1.0))
        for cmap_table in font["cmap"].tables:
            if cmap_table.isUnicode() and cmap_table.format != 14:
                cmap_table.cmap[DITHER_PIXEL_BASE + level] = glyph_name

    font["COLR"] = buildCOLR(
        color_glyphs,
        version=0,
        glyphMap=font.getReverseGlyphMap(),
    )
    font["CPAL"] = buildCPAL([palette], nameTable=font["name"])
    font["maxp"].numGlyphs = len(font.getGlyphOrder())


def add_color_pixel_glyphs(font: TTFont) -> None:
    """Add 512 precomposed RGB glyphs: eight levels for each channel."""
    units_per_em = font["head"].unitsPerEm
    pixel_advance = round(units_per_em / PIXEL_EM_DIVISOR)
    bleed = max(1, round(pixel_advance * PIXEL_BLEED_FRACTION))
    square_name = "px_color_square"
    pen = TTGlyphPen(None)
    _rect(pen, -bleed, -bleed, pixel_advance + bleed, pixel_advance + bleed)
    _add_glyph(font, square_name, pen.glyph(), 0)
    color_glyphs: dict[str, list[tuple[str, int]]] = {}
    palette: list[tuple[float, float, float, float]] = []

    for red_level, red in enumerate(COLOR_LEVEL_VALUES):
        for green_level, green in enumerate(COLOR_LEVEL_VALUES):
            for blue_level, blue in enumerate(COLOR_LEVEL_VALUES):
                color_index = red_level * 64 + green_level * 8 + blue_level
                glyph_name = f"px_color_{red_level}{green_level}{blue_level}"
                _add_glyph(font, glyph_name, _empty_glyph(), pixel_advance)
                color_glyphs[glyph_name] = [(square_name, color_index)]
                palette.append((red / 255, green / 255, blue / 255, 1.0))
                for cmap_table in font["cmap"].tables:
                    if cmap_table.isUnicode() and cmap_table.format != 14:
                        cmap_table.cmap[COLOR_PIXEL_BASE + color_index] = glyph_name

    font["COLR"] = buildCOLR(
        color_glyphs,
        version=0,
        glyphMap=font.getReverseGlyphMap(),
    )
    font["CPAL"] = buildCPAL([palette], nameTable=font["name"])
    font["maxp"].numGlyphs = len(font.getGlyphOrder())


def contextual_feature_text(
    variants: dict[int, list[tuple[str, str]]],
    hidden_pairs: list[tuple[str, str]],
    code_pairs: list[tuple[str, str]],
    table_pairs: list[tuple[str, str]],
) -> str:
    lines = [
        "",
        "# Generated by src/sojournal_font/build.py.",
        "# Contextual heading styling and Markdown link hiding.",
        "",
    ]

    url_pairs = [(source, hidden) for source, hidden in hidden_pairs if source != "parenright"]
    ref_pairs = [(source, hidden) for source, hidden in hidden_pairs if source != "bracketright"]

    lines.append("@md_link_url_source = [" + " ".join(source for source, _hidden in url_pairs) + "];")
    lines.append("@md_link_url_hidden = [" + " ".join(hidden for _source, hidden in url_pairs) + "];")
    lines.append("@md_link_ref_source = [" + " ".join(source for source, _hidden in ref_pairs) + "];")
    lines.append("@md_link_ref_hidden = [" + " ".join(hidden for _source, hidden in ref_pairs) + "];")
    lines.append("@md_link_hidden = [" + " ".join(hidden for _source, hidden in hidden_pairs) + "];")
    lines.append("@md_code_source = [" + " ".join(source for source, _variant in code_pairs) + "];")
    lines.append("@md_code_text = [" + " ".join(variant for _source, variant in code_pairs) + "];")
    lines.append("@md_table_source = [" + " ".join(source for source, _variant in table_pairs) + "];")
    lines.append("@md_table_text = [" + " ".join(variant for _source, variant in table_pairs) + "];")
    lines.append("")
    lines.append("lookup md_link_url_hide_sub {")
    lines.append("  sub @md_link_url_source by @md_link_url_hidden;")
    lines.append("} md_link_url_hide_sub;")
    lines.append("")
    lines.append("lookup md_link_ref_hide_sub {")
    lines.append("  sub @md_link_ref_source by @md_link_ref_hidden;")
    lines.append("} md_link_ref_hide_sub;")
    lines.append("")
    lines.append("lookup md_link_url_end_sub {")
    lines.append("  sub parenright by md_hidden_marker;")
    lines.append("} md_link_url_end_sub;")
    lines.append("")
    lines.append("lookup md_link_ref_end_sub {")
    lines.append("  sub bracketright by md_hidden_marker;")
    lines.append("} md_link_ref_end_sub;")
    lines.append("")
    lines.append("lookup md_code_sub {")
    lines.append("  sub @md_code_source by @md_code_text;")
    lines.append("} md_code_sub;")
    lines.append("")
    lines.append("lookup md_code_close_sub {")
    lines.append("  sub grave grave grave by md_code_fence_close;")
    lines.append("  sub asciitilde asciitilde asciitilde by md_code_fence_close;")
    lines.append("} md_code_close_sub;")
    lines.append("")
    lines.append("lookup md_table_sub {")
    lines.append("  sub @md_table_source by @md_table_text;")
    lines.append("} md_table_sub;")
    lines.append("")

    for level, pairs in variants.items():
        source_class = " ".join(source for source, _variant in pairs)
        variant_class = " ".join(variant for _source, variant in pairs)
        lines.append(f"@md_h{level}_source = [{source_class}];")
        lines.append(f"@md_h{level}_text = [{variant_class}];")
        lines.append("")

    for level in variants:
        lines.append(f"lookup md_h{level}_sub {{")
        lines.append(f"  sub @md_h{level}_source by @md_h{level}_text;")
        lines.append(f"}} md_h{level}_sub;")
        lines.append("")

    lines.append("feature calt {")
    lines.append("  lookup md_link_url_context {")
    for depth in range(LINK_CONTEXT_DEPTH):
        prefix = " ".join(["@md_link_hidden"] * depth)
        context = "md_link_url_marker"
        if prefix:
            context = f"{context} {prefix}"
        lines.append(
            f"    sub {context} @md_link_url_source' lookup md_link_url_hide_sub;"
        )
        lines.append(
            f"    sub {context} parenright' lookup md_link_url_end_sub;"
        )
    lines.append("  } md_link_url_context;")
    lines.append("")

    lines.append("  lookup md_link_ref_context {")
    for depth in range(LINK_CONTEXT_DEPTH):
        prefix = " ".join(["@md_link_hidden"] * depth)
        context = "md_link_ref_marker"
        if prefix:
            context = f"{context} {prefix}"
        lines.append(
            f"    sub {context} @md_link_ref_source' lookup md_link_ref_hide_sub;"
        )
        lines.append(
            f"    sub {context} bracketright' lookup md_link_ref_end_sub;"
        )
    lines.append("  } md_link_ref_context;")
    lines.append("")

    lines.append("  lookup md_code_close_context {")
    for depth in range(CODE_CONTEXT_DEPTH):
        prefix = " ".join(["@md_code_text"] * depth)
        context = "md_code_fence_open"
        if prefix:
            context = f"{context} {prefix}"
        lines.append(
            f"    sub {context} grave' lookup md_code_close_sub grave grave;"
        )
        lines.append(
            f"    sub {context} asciitilde' lookup md_code_close_sub asciitilde asciitilde;"
        )
    lines.append("  } md_code_close_context;")
    lines.append("")

    lines.append("  lookup md_code_context {")
    for depth in range(CODE_CONTEXT_DEPTH):
        prefix = " ".join(["@md_code_text"] * depth)
        context = "md_code_fence_open"
        if prefix:
            context = f"{context} {prefix}"
        lines.append(f"    sub {context} @md_code_source' lookup md_code_sub;")
    lines.append("  } md_code_context;")
    lines.append("")

    lines.append("  lookup md_table_before_pipe_context {")
    for depth in range(TABLE_CONTEXT_DEPTH):
        suffix = " ".join(["@md_table_source"] * depth)
        lookahead = "md_table_pipe"
        if suffix:
            lookahead = f"{suffix} {lookahead}"
        lines.append(
            f"    sub @md_table_source' lookup md_table_sub {lookahead};"
        )
    lines.append("  } md_table_before_pipe_context;")
    lines.append("")

    lines.append("  lookup md_table_after_pipe_context {")
    for depth in range(TABLE_CONTEXT_DEPTH):
        prefix = " ".join(["@md_table_text"] * depth)
        context = "md_table_pipe"
        if prefix:
            context = f"{context} {prefix}"
        lines.append(f"    sub {context} @md_table_source' lookup md_table_sub;")
    lines.append("  } md_table_after_pipe_context;")
    lines.append("")

    for level in variants:
        lines.append(f"  lookup md_h{level}_context {{")
        for depth in range(HEADING_CONTEXT_DEPTH):
            prefix = " ".join([f"@md_h{level}_text"] * depth)
            context = f"md_h{level}_marker"
            if prefix:
                context = f"{context} {prefix}"
            lines.append(
                f"    sub {context} @md_h{level}_source' lookup md_h{level}_sub;"
            )
        lines.append(f"  }} md_h{level}_context;")
    lines.append("} calt;")
    lines.append("")

    return "\n".join(lines)


def write_generated_features(
    source_feature_path: Path,
    output_feature_path: Path,
    variants: dict[int, list[tuple[str, str]]],
    hidden_pairs: list[tuple[str, str]],
    code_pairs: list[tuple[str, str]],
    table_pairs: list[tuple[str, str]],
) -> Path:
    output_feature_path.parent.mkdir(parents=True, exist_ok=True)
    output_feature_path.write_text(
        source_feature_path.read_text(encoding="utf-8")
        + contextual_feature_text(variants, hidden_pairs, code_pairs, table_pairs),
        encoding="utf-8",
    )
    return output_feature_path


def rename_font(
    font: TTFont,
    *,
    family: str = FAMILY_NAME,
    style: str = STYLE_NAME,
    version: str = VERSION,
) -> None:
    full_name = f"{family} {style}"
    postscript_name = full_name.replace(" ", "")
    name_values = {
        1: family,
        2: style,
        3: f"{version};{postscript_name}",
        4: full_name,
        5: f"Version {version}",
        6: postscript_name,
        16: family,
        17: style,
    }

    name_table = font["name"]
    name_table.names = [
        record for record in name_table.names if record.nameID not in name_values
    ]
    for name_id, value in name_values.items():
        name_table.setName(value, name_id, 3, 1, 0x409)
        name_table.setName(value, name_id, 1, 0, 0)

    font["head"].fontRevision = float(version.rsplit(".", maxsplit=1)[0])
    if "OS/2" in font:
        font["OS/2"].achVendID = "SOJR"


def update_vertical_metrics(font: TTFont) -> None:
    units_per_em = font["head"].unitsPerEm
    heading_ascent = round(units_per_em * max(
        y_scale for _x_scale, y_scale, _weight_shift in HEADING_LEVELS.values()
    ))
    body_line = round(units_per_em * GITHUB_MARKDOWN_LINE_HEIGHT)
    heading_line = round(heading_ascent * GITHUB_HEADING_LINE_HEIGHT)
    ascent = max(font["hhea"].ascent, heading_ascent)
    descent = abs(font["hhea"].descent)
    line_gap = max(0, max(body_line, heading_line) - ascent - descent)

    font["hhea"].ascent = ascent
    font["hhea"].descent = -descent
    font["hhea"].lineGap = line_gap

    if "OS/2" in font:
        os2 = font["OS/2"]
        os2.sTypoAscender = ascent
        os2.sTypoDescender = -descent
        os2.sTypoLineGap = line_gap
        os2.usWinAscent = max(os2.usWinAscent, ascent)
        os2.usWinDescent = max(os2.usWinDescent, descent)
        if os2.version >= 4:
            os2.fsSelection |= 1 << 7


def build_font(
    input_path: Path = DEFAULT_INPUT,
    feature_path: Path = DEFAULT_FEATURES,
    output_path: Path = DEFAULT_OUTPUT,
    *,
    family: str = FAMILY_NAME,
    style: str = STYLE_NAME,
    version: str = VERSION,
    pixel_family: str = "grayscale",
    markdown_features: bool = True,
) -> Path:
    font = TTFont(input_path)
    if markdown_features:
        add_markdown_glyphs(font)
    if pixel_family == "grayscale":
        add_dither_pixel_glyphs(font)
    elif pixel_family == "color":
        add_color_pixel_glyphs(font)
    else:
        raise ValueError(f"Unsupported pixel family: {pixel_family}")
    if markdown_features:
        heading_variants = _add_heading_variants(font)
        hidden_pairs = _add_link_hidden_variants(font)
        code_pairs = _add_fixed_width_variants(
            font,
            _code_variant_name,
            advance_em=CODE_TEXT_ADVANCE_EM,
            x_scale=CODE_TEXT_X_SCALE,
        )
        table_pairs = _add_fixed_width_variants(
            font,
            _table_variant_name,
            advance_em=TABLE_TEXT_ADVANCE_EM,
            x_scale=TABLE_TEXT_X_SCALE,
        )
        generated_feature_path = write_generated_features(
            feature_path,
            DEFAULT_GENERATED_FEATURES,
            heading_variants,
            hidden_pairs,
            code_pairs,
            table_pairs,
        )
        addOpenTypeFeatures(font, generated_feature_path)
    rename_font(font, family=family, style=style, version=version)
    update_vertical_metrics(font)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    font.save(output_path)
    return output_path


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build Sojournal Sans from Liberation Sans.")
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--features", type=Path, default=DEFAULT_FEATURES)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--family", default=FAMILY_NAME)
    parser.add_argument("--style", default=STYLE_NAME)
    parser.add_argument("--version", default=VERSION)
    return parser.parse_args()


def main() -> None:
    args = _parse_args()
    output_path = build_font(
        input_path=args.input,
        feature_path=args.features,
        output_path=args.output,
        family=args.family,
        style=args.style,
        version=args.version,
    )
    print(f"Wrote {output_path}")
    grayscale_path = build_font(
        input_path=args.input,
        feature_path=args.features,
        output_path=DEFAULT_GRAYSCALE_OUTPUT,
        family="Sojournal Grayscale",
        style=args.style,
        version=args.version,
        pixel_family="grayscale",
        markdown_features=False,
    )
    print(f"Wrote {grayscale_path}")
    color_path = build_font(
        input_path=args.input,
        feature_path=args.features,
        output_path=DEFAULT_COLOR_OUTPUT,
        family="Sojournal Color",
        style=args.style,
        version=args.version,
        pixel_family="color",
        markdown_features=False,
    )
    print(f"Wrote {color_path}")


if __name__ == "__main__":
    main()
