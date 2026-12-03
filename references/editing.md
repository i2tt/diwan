# Existing decks and templates

Use this when the user hands you a .pptx. Work on a copy and keep the original.

## Read first
- Render it: `python scripts/qa.py deck.pptx out_dir`, then look at every PNG.
- List layouts, placeholders, shape names, text and notes with python-pptx before changing anything.

## Edit
- Keep the theme, masters and layouts. Add slides from the template's own layouts and fill their placeholders.
- Change text at run level so formatting survives. Setting `text_frame.text` throws it away.
- A user's brand colors and fonts win over the palettes in SKILL.md.
- Replace a picture by adding the new one at the same position and size with `fx.picture()`, keeping its place in the z-order.
- Check a slide for existing transitions and timing before calling `fx.morph()` or `fx.animate()`. Both add elements and do not replace old ones.

## Do not
- Do not turn text, charts or tables into pictures.
- Do not delete notes, hidden slides or animations the user did not ask about.
- Do not report an edit as done until the new render has been compared with the old one.
