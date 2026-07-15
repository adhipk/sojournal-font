# Sojournal Sans

An experimental font that uses OpenType substitutions to make raw Markdown look
closer to rendered GitHub Markdown while still remaining plain text.

The base font is Liberation Sans Regular. The visual target is
`github-markdown-css`, pinned in `docs/reference/github-markdown.css`.

## Setup

```sh
UV_CACHE_DIR=.uv-cache uv sync
UV_CACHE_DIR=.uv-cache uv run sojournal-build
UV_CACHE_DIR=.uv-cache uv run pytest
```

The generated font is written to `dist/SojournalSans-Regular.ttf`.

Open `docs/preview.html` after building to compare raw Markdown rendered with
Sojournal Sans against the GitHub Markdown CSS target.

Open `docs/font-rendering.html` to see only raw Markdown rendered through
OpenType font features. It does not convert the Markdown to HTML.

Open `docs/base64-image.html` to paste a Base64 image and render its decoded
luminance through eight solid grayscale glyphs, or color through
512 precomposed RGB glyphs. Both modes preserve one source pixel per glyph.
Pixel glyphs are 1/16 em square, so they render as one CSS pixel when the same
font is used for 16px Markdown text.

## Sources

See `docs/sources.md` for upstream source URLs, checksums, and licenses.

## Notes

This is a font experiment, not a Markdown parser. Ligatures can hide or replace
fixed marker sequences, and contextual substitutions can approximate headings
for short ASCII lines, but they cannot reproduce CSS layout, colors, arbitrary
Markdown nesting, or semantic HTML by themselves.
