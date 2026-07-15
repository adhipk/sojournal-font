# Style Target

Sojournal's visual target is GitHub-rendered Markdown as represented by
`github-markdown-css` v5.9.0.

Reference: https://github.com/sindresorhus/github-markdown-css

## Typography Targets

- Body text: sans-serif stack, 16px, 1.5 line height.
- Headings: semibold, tighter 1.25 line height, with `h1` at 2em and `h2` at
  1.5em. `h1` and `h2` also have a subtle bottom border.
- Paragraphs: no top margin and a small bottom margin.
- Lists: nested content starts with a left indent of about 2em.
- Blockquotes: muted text with a left border and horizontal padding.
- Inline code: monospace, smaller text, muted background, and rounded corners.
- Code blocks: monospace, padded, muted background, and 1.45 line height.
- Tables: collapsed borders, cell padding, and alternating row background.

## Font-Only Mapping

OpenType substitutions can approximate marker removal and simple replacement:

- `# ` through `###### ` become an invisible heading marker.
- Heading lines use generated contextual alternates that scale printable ASCII
  glyphs after the marker. The scale follows `github-markdown-css`: `h1` is
  `2em`, `h2` is `1.5em`, `h3` is `1.25em`, `h4` is `1em`, `h5` is `.875em`,
  and `h6` is `.85em`. The current context depth is 96 glyphs.
- `- `, `* `, and `+ ` become a bullet marker.
- `> ` becomes a left quote bar marker.
- `[ ]`, `[x]`, and `[X]` become task boxes.
- `---`, `***`, and `___` become a short thematic rule glyph.
- Triple backticks and triple tildes become a code-fence marker.
- `**` and `__` become invisible markers.
- GFM table separator rows in the demo fixture become table separator rule
  glyphs, and `|` becomes a stronger table divider glyph.

## Hard Limits

A font cannot parse Markdown like a renderer. This build can make heading glyphs
larger through contextual substitutions, but it cannot apply GitHub's colors,
add CSS margins between shaped lines, compute real table cell layout, hide
arbitrary link URLs, or make the text inside `**strong**` semibold. Those need
an editor integration, a shaping-aware Markdown mode, or real Markdown-to-HTML
rendering.
