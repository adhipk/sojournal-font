# Sojournal Pixel Font 0.1.0

Experimental OpenType pixel-image fonts derived from Liberation Sans.

## Included families

- `SojournalGrayscale-Regular.ttf`: eight solid grayscale pixel glyphs.
- `SojournalColor-Regular.ttf`: 512 solid color pixel glyphs (eight levels per
  red, green, and blue channel).

Both fonts retain ordinary Liberation Sans text. Markdown-specific OpenType
features are intentionally excluded from these release families.

## Pixel encoding

At a 16px font size, every encoded pixel glyph has a 1px advance and a 1px
paint area. Other sizes scale proportionally.

Grayscale uses `U+E000` through `U+E007`, from white through black.

Color uses `U+E100` through `U+E2FF`. For quantized channel levels `r`, `g`,
and `b` in the range 0..7, the code point is:

```text
U+E100 + r * 64 + g * 8 + b
```

The bundled HTML demo converts pasted PNG, JPEG, GIF, or WebP data URLs into
this pixel alphabet. Standard compressed-image Base64 is not decoded by the
font itself; OpenType cannot decompress image formats.

## Browser use

```html
<link rel="stylesheet" href="sojournal-pixel.css">
```

```css
.pixel-image {
  font-family: "Sojournal Color";
  font-size: 16px;
  line-height: 1px;
  letter-spacing: 0;
  white-space: pre;
}
```

Serve the directory over localhost before opening `base64-image.html` so the
Clipboard API can write reconstructed PNG images.

## Validation

The release test suite verifies both families across all palette entries,
glyph mappings and metrics, ordinary ASCII compatibility, complete outline
decompilation, FontTools save/reload, HarfBuzz shaping, browser integration
surfaces, and file-size limits.

```sh
UV_CACHE_DIR=.uv-cache uv run pytest
UV_CACHE_DIR=.uv-cache uv run python scripts/benchmark_fonts.py
```

## License

The underlying Liberation Fonts license is included as `LICENSE-Liberation.txt`.
