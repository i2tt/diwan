---
name: diwan
description: Builds, redesigns and reviews PowerPoint decks in Arabic or English, covering storyline, action titles, charts, luxury visual design, high-resolution images, Morph and staggered animation, cited sources, human-sounding text and compulsory visual QA. Use for any task that creates, edits or reviews a .pptx, slide deck or presentation (عرض تقديمي، بوربوينت، شرائح).
---

# Diwan

One workflow for a whole deck. Read each reference when you reach its step, not before. Paths are relative to this folder.

| Step | Do | Read |
|---|---|---|
| 1 Story | Fix audience and decision, write the action titles, agree a ghost outline | `references/story.md` |
| 2 Words | Edit every title, label and note | `references/writing.md` |
| 3 Design | Palette, layouts, images | below, plus `references/arabic.md` for Arabic |
| 4 Charts | Choose, simplify and highlight | `references/charts.md` |
| 5 Build | JSON spec with `scripts/build.py`; custom slides with `scripts/pptx_fx.py` | `references/editing.md` for existing files |
| 6 Motion | Morph and staggered entrance | below |
| 7 QA | Run the checks and look at every slide | below |

A small request (one chart, one title, a review) only needs its own step. Step 7 applies whenever a file is delivered.

## The file you deliver
A normal PowerPoint `.pptx`: editable text boxes, native charts, real shapes. Never slides flattened into pictures, never HTML or PDF in its place. The PDF and PNG files from QA are for checking only.

## Sources
- Every number, quote and claim taken from somewhere carries its source: the `source` field, printed at the foot of the slide.
- Searched images are credited on the slide automatically, and the link goes in the notes. Keep both.
- Never invent a source or a number. If the source is unknown, say so to the user and leave the claim out or mark it as an estimate.

## Build
```
python scripts/build.py spec.json deck.pptx
```
`scripts/build.py` documents the fields. `examples/showcase.json` uses all nine layouts: cover, section, cards, stats, timeline, split, quote, chart, closing. Set `"rtl": true` for Arabic. Vary layouts; do not use one more than twice in a row.

Images in a spec:
- `"search:desert dunes at dawn"` downloads a photo. Write the query in English.
- `"art:mesh"`, `"art:rings"`, `"art:waves"` draw a background offline.
- A file path uses your own image, including one from `python scripts/images.py generate "..."`.

Look at every searched photo before delivery. Search results can be off topic; change the query until the picture fits.

## Design rules
- 16:9, margins 0.6 in or more, at least 30% of each slide empty.
- Max 35 words per slide, title included. Move detail to notes or an appendix.
- One message per slide. Cards, big numbers and timelines instead of bullet walls.
- IBM Plex Sans Arabic for Arabic, Inter for English. Nothing under 12 pt.
- Text contrast 4.5:1 or better. Accent under 10% of the slide.
- Palettes: Midnight Gold, Ivory Emerald, Obsidian Copper, Pearl Navy, or the user's brand as `{bg, surface, text, muted, accent}`.

## Motion
- Morph between slides, 0.7 s. Shapes that carry across share a name starting with `!!` and get no entrance.
- Entrances 0.45 s, 0.1 s apart, automatic: `rise` (default), `fade`, `wipe` for titles and lines, `zoom` for big numbers.
- Full-bleed backgrounds get one slow 108% zoom.
- A card and its text enter together. Never Bounce, Swivel, Spin, Random Bars or Checkerboard.
- Report the motion with `python scripts/motion_spec.py deck.pptx`.

```python
fx.animate(slide, [title, [card, label], ("zoom", number)], rtl=True, ken_burns=background)
```

## Compulsory QA
1. `python scripts/qa.py deck.pptx out_dir` checks ratio, words, font size, bounds, overlap, whitespace and Morph pairing, then renders PDF and PNG with LibreOffice and Poppler.
2. Read every PNG. Look for clipping, bad wrapping, weak contrast, broken Arabic direction, substituted fonts and photos that miss the point.
3. Fix and run again until clean.
4. The render is static. Never claim animations were seen working unless they were played in PowerPoint.
