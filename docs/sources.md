# Source Inputs

## Liberation Sans

The initial source font is `LiberationSans-Regular.ttf` from Liberation Fonts
2.1.5:

- Release: https://github.com/liberationfonts/liberation-fonts/releases/tag/2.1.5
- Vendored file: `fonts/vendor/liberation-fonts-2.1.5/LiberationSans-Regular.ttf`
- SHA-256: `76d04c18ea243f426b7de1f3ad208e927008f961dc5945e5aad352d0dfde8ee8`

The release archive used during import was:

- URL: https://github.com/liberationfonts/liberation-fonts/files/7261482/liberation-fonts-ttf-2.1.5.tar.gz
- SHA-256: `7191c669bf38899f73a2094ed00f7b800553364f90e2637010a69c0e268f25d0`

The upstream license and README are kept next to the vendored font.

## GitHub Markdown CSS

The visual reference is `github-markdown-css` v5.9.0:

- Release: https://github.com/sindresorhus/github-markdown-css/releases/tag/v5.9.0
- Reference CSS: `docs/reference/github-markdown.css`
- License: `docs/reference/github-markdown-css.LICENSE`

This CSS is a visual target for Markdown rendering. The font build does not
embed the CSS; it uses the CSS to define what the font should approximate.

## GitHub Markdown CSS Demo Markdown

The full raw Markdown demo used by `docs/font-rendering.html` is vendored from
`tylerlong/github-markdown-css-demo`:

- Repository: https://github.com/tylerlong/github-markdown-css-demo
- Source file: https://raw.githubusercontent.com/tylerlong/github-markdown-css-demo/master/README.md
- Vendored file: `docs/reference/github-markdown-css-demo.md`
- License: `docs/reference/github-markdown-css-demo.LICENSE`

This is the Markdown source behind the long demo content published at
https://sindresorhus.com/github-markdown-css/.
