# Diwan

Diwan is an agent skill that builds and reviews PowerPoint decks in Arabic or English, from the storyline to the last visual check

The output is a normal editable .pptx with real text, native charts, high resolution pictures, Morph transitions and animation

## Before and after

Before

> A slide titled "Q3 Sales" with seven bullets, a rainbow chart, a stretched photo, no source, and every line spinning in on its own click

After

> A title that states what happened in Q3, one chart with one highlighted bar, the source under it, and a 0.7 second Morph into the next slide

The title and the numbers come from your material. The skill does not invent them.

## What it does

- Story: SCQA, ghost deck, action titles, executive summary, decision page, framework slides and a review checklist
- Layouts: cover, section, cards, stats, timeline, split picture, quote, chart and closing, built from one JSON file
- Pictures: searches for high resolution photos with no key needed, crops without stretching, and draws its own backgrounds offline
- Motion: Morph, rise, fade, wipe and zoom entrances 0.1 seconds apart, and a slow zoom on full screen backgrounds
- Charts: native and editable, one highlighted bar, no clutter
- Sources: prints the source of numbers and the credit of pictures on the slide
- Writing: the full Qalam rules for titles, labels and notes
- Arabic: right to left layout, mirrored positions and Arabic fonts
- Checks: renders every slide and tests words, font size, bounds, overlap, whitespace and Morph pairing

## Install with a prompt

Copy one of these and send it to your AI agent. The agent needs to be able to run commands on your computer.

English

```text
Install the Diwan skill from https://github.com/i2tt/diwan
1. Find your skills folder and clone the repository into a folder named diwan inside it. If that folder already exists, ask me before changing it.
2. Install the Python packages in requirements.txt.
3. Check for LibreOffice, Poppler, and the IBM Plex Sans Arabic and Inter fonts. Show me what is missing and ask before installing it.
4. Build examples/showcase.json with scripts/build.py, run scripts/qa.py on the result, and look at the rendered slides.
5. Tell me what worked, what failed, and whether I need to restart you before the skill appears.
```

العربية

```text
ثبّت مهارة Diwan من https://github.com/i2tt/diwan
١. اعثر على مجلد المهارات عندك، واستنسخ المستودع داخله في مجلد باسم diwan. إذا كان المجلد موجوداً فاسألني قبل تغييره.
٢. ثبّت حزم Python المذكورة في requirements.txt.
٣. تحقق من وجود LibreOffice وPoppler وخطي IBM Plex Sans Arabic وInter. اعرض لي الناقص واسألني قبل تثبيته.
٤. ابنِ examples/showcase.json بالسكربت scripts/build.py، وشغّل scripts/qa.py على الناتج، وراجع صور الشرائح.
٥. أخبرني بما نجح وما فشل، وهل أحتاج إلى إعادة تشغيلك حتى تظهر المهارة.
```

## Manual installation

On Windows PowerShell, from your agent's skills folder

    git clone https://github.com/i2tt/diwan.git

Python packages

    pip install -r diwan/requirements.txt

The visual check needs LibreOffice and Poppler. On Windows

    winget install TheDocumentFoundation.LibreOffice

    winget install oschwartz10612.Poppler

Install the IBM Plex Sans Arabic and Inter fonts from Google Fonts, then sign out and back in. Decks do not embed them, so the presenting computer needs them too.

## Usage

- A new deck: write "use diwan to make an 8 slide deck about our results" and attach the material
- Story only: write "use diwan to draft the ghost deck"
- One chart: write "use diwan to fix this chart"
- Review: write "review this deck with diwan"
- Arabic: write the request in Arabic and the deck comes out right to left

Without an agent

    python scripts/build.py examples/showcase.json deck.pptx

    python scripts/qa.py deck.pptx qa

## Pictures

Search works with no key and uses Wikimedia Commons, limited to public domain, CC0 and CC BY images. Wikimedia limits how fast it can be asked, and its results can miss the subject, so look at each picture.

Optional keys, set as environment variables

- PEXELS_API_KEY or UNSPLASH_ACCESS_KEY for better stock photos
- GEMINI_API_KEY to generate images, billed to your key

scripts/image_mcp.py offers the same search and generation as an MCP server. Add it to your agent's MCP settings with python as the command and the file path as the argument.

Keep keys out of the repository.

## Method

1. Story: audience, decision and action titles
2. Words
3. Design: palette, layouts and pictures
4. Charts
5. Build the file
6. Motion
7. Run the checks, render, and look at every slide before delivery

## Limits

- The render shows the still layout. Morph and animations need PowerPoint to be seen, and they have not yet been verified there
- Morph needs a PowerPoint version that supports it. Others show a fade
- The checks do not measure contrast, so the rendered slides still have to be read
- The Pexels, Unsplash and Gemini paths have not been tested with real keys

## Repository layout

- SKILL.md is the skill itself
- references holds the story, chart, writing, Arabic and editing guides
- scripts holds the builder, helpers, picture search, checks and image server
- examples holds a nine slide Arabic showcase
- licenses holds the licenses of the included work

## Source and license

Diwan is released under the MIT License

- The story and chart guides are adapted from work by Oria, MIT License. They were merged into two files with headings shifted down a level
- The writing guide is [Qalam](https://github.com/i2tt/qalam), built on Humanizer by Siqi Chen, MIT License
- The original copyright notices are kept in LICENSE and the licenses folder
