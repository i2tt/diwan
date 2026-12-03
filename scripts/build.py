"""Build a whole deck from a JSON file: python build.py spec.json deck.pptx

Spec: {"palette": "Midnight Gold" or {bg, surface, text, muted, accent}, "rtl": true, "slides": [...]}
Each slide has "layout" and its fields. "notes" and "source" are optional everywhere;
"source" is printed small at the foot of the slide, as is the credit of a searched image.

  cover    title, subtitle, kicker, image
  section  number, title, image
  cards    title, items [{title, text}]           2 to 4
  stats    title, items [{value, label}]          2 to 4
  timeline title, items [{label, text}]           3 to 5
  split    title, text, image
  quote    text, by
  chart    title, categories, values, highlight, format
  closing  title, subtitle, image

"image" is a file path, "art:mesh" / "art:rings" / "art:waves", or "search:<english query>".
Layouts are written left to right and mirrored when rtl is true.
"""
import json
import pathlib
import sys

from pptx.enum.shapes import MSO_SHAPE

import art
import images
import pptx_fx as fx

PALETTES = {
    "Midnight Gold": dict(bg="0B1020", surface="151C31", text="F5F1E8", muted="A9ADBC", accent="C9A45C"),
    "Ivory Emerald": dict(bg="F6F2EA", surface="FFFFFF", text="14231E", muted="5E6B65", accent="0F6B4F"),
    "Obsidian Copper": dict(bg="111111", surface="1D1B1A", text="F3EEE9", muted="ABA29A", accent="C07A4A"),
    "Pearl Navy": dict(bg="F4F5F7", surface="FFFFFF", text="101B33", muted="5A6478", accent="1F4E9C"),
}


class Page:
    def __init__(self, deck, data):
        self.c, self.rtl, self.data = deck["colors"], deck["rtl"], data
        self.base = deck["base"]
        self.s = fx.slide(deck["prs"], self.c["bg"])
        self.index = len(deck["prs"].slides)
        self.credit = self.link = ""
        self.backdrop = None

    def number(self, n):
        digits = f"{n:02d}"
        return digits.translate(str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")) if self.rtl else digits

    def x(self, left, width):
        return fx.W - left - width if self.rtl else left

    def text(self, content, left, top, width, height, size, color="text", **kw):
        return fx.text(self.s, content, self.x(left, width), top, width, height, size,
                       self.c[color], rtl=self.rtl, **kw)

    def box(self, left, top, width, height, color, kind=MSO_SHAPE.RECTANGLE):
        return fx.box(self.s, self.x(left, width), top, width, height, self.c[color], kind)

    def accent(self, left, top, width=1.0, height=0.07):
        # the same "!!" name on every slide lets Morph carry the bar to its next position
        bar = self.box(left, top, width, height, "accent")
        bar.name = "!!accent"

    def image(self, left, top, width, height, default="art:mesh"):
        source = self.data.get("image", default)
        if source.startswith("search:"):
            found = images.search(source[7:], 1)
            if found:
                source, self.credit, self.link = found[0]["path"], found[0]["credit"], found[0]["url"]
            else:
                print(f"slide {self.index}: no image for '{source[7:]}', drew a background", file=sys.stderr)
                source = "art:mesh"
        if source.startswith("art:"):
            source = art.background(source[4:], self.c["bg"], self.c["surface"], self.c["accent"], self.index)
        else:
            source = self.base / source
        return fx.picture(self.s, source, self.x(left, width), top, width, height)

    def full_bleed(self, default):
        self.backdrop = self.image(0, 0, fx.W, fx.H, default)
        # dense on the reading side, open on the other
        fx.gradient(self.s, 0, 0, fx.W, fx.H, self.c["bg"],
                    *((0.2, 0.94) if self.rtl else (0.94, 0.2)))

    def heading(self):
        self.accent(0.8, 0.7, 1.4)
        return self.text(self.data["title"], 0.8, 0.95, 11.7, 1.1, 36, bold=True)

    def finish(self, groups):
        word, picture = ("المصدر", "الصورة") if self.rtl else ("Source", "Image")
        line = "   |   ".join(f"{label}: {value}" for label, value in
                             ((word, self.data.get("source")), (picture, self.credit)) if value)
        if line:
            # split keeps its picture on one side, so the line stays under the text
            width = 5.8 if self.data["layout"] == "split" else 11.733
            footer = self.text(line, 0.8, 6.85, width, 0.4, 12, "muted")
            footer.name = "Source"
        note = "\n".join(filter(None, [self.data.get("notes"), self.data.get("source"), self.link]))
        if note:
            fx.notes(self.s, note)
        (fx.fade if self.index == 1 else fx.morph)(self.s)
        fx.animate(self.s, groups, rtl=self.rtl, ken_burns=self.backdrop)


def cover(p):
    d = p.data
    p.full_bleed("art:rings")
    p.accent(0.8, 2.0)
    groups = []
    if d.get("kicker"):
        groups.append(p.text(d["kicker"], 0.8, 2.2, 8, 0.5, 16, "accent", bold=True))
    groups.append(("wipe", p.text(d["title"], 0.8, 2.75, 9.5, 2.0, 52, bold=True)))
    if d.get("subtitle"):
        groups.append(p.text(d["subtitle"], 0.8, 4.9, 8.5, 0.8, 20, "muted"))
    p.finish(groups)


def section(p):
    p.full_bleed("art:waves")
    number = p.text(p.data.get("number", ""), 0.8, 1.5, 5, 1.8, 96, "accent", bold=True)
    p.accent(0.8, 3.55, 2.4)
    title = p.text(p.data["title"], 0.8, 3.85, 10, 1.4, 44, bold=True)
    p.finish([("zoom", number), title])


def cards(p):
    items = p.data["items"][:4]
    groups = [p.heading()]
    gap, total = 0.35, 11.733
    width = (total - gap * (len(items) - 1)) / len(items)
    for i, item in enumerate(items):
        left = 0.8 + i * (width + gap)
        groups.append([
            p.box(left, 2.6, width, 3.5, "surface", MSO_SHAPE.ROUNDED_RECTANGLE),
            p.text(p.number(i + 1), left + 0.25, 2.9, width - 0.5, 0.7, 28, "accent", bold=True),
            p.text(item["title"], left + 0.25, 3.8, width - 0.5, 0.8, 22, bold=True),
            p.text(item.get("text", ""), left + 0.25, 4.65, width - 0.5, 1.2, 16, "muted"),
        ])
    p.finish(groups)


def stats(p):
    items = p.data["items"][:4]
    groups = [p.heading()]
    width = 11.733 / len(items)
    for i, item in enumerate(items):
        left = 0.8 + i * width
        value = p.text(item["value"], left, 2.9, width - 0.3, 1.5, 66 if len(items) < 4 else 54,
                       "accent", bold=True)
        label = p.text(item["label"], left, 4.55, width - 0.4, 1.0, 18, "muted")
        groups.append(("zoom", [value, label]))
    p.finish(groups)


def timeline(p):
    items = p.data["items"][:5]
    groups = [p.heading(), ("wipe", p.box(0.8, 3.68, 11.733, 0.03, "muted"))]
    width = 11.733 / len(items)
    for i, item in enumerate(items):
        left = 0.8 + i * width
        groups.append([
            p.box(left, 3.55, 0.28, 0.28, "accent", MSO_SHAPE.OVAL),
            p.text(item["label"], left, 4.15, width - 0.3, 0.6, 22, bold=True),
            p.text(item.get("text", ""), left, 4.85, width - 0.3, 1.2, 15, "muted"),
        ])
    p.finish(groups)


def split(p):
    picture = p.image(7.2, 0, fx.W - 7.2, fx.H, "art:waves")
    p.accent(0.8, 2.0)
    title = p.text(p.data["title"], 0.8, 2.25, 5.6, 1.9, 36, bold=True)
    body = p.text(p.data.get("text", ""), 0.8, 4.35, 5.4, 1.8, 18, "muted")
    p.finish([("fade", picture), title, body])


def quote(p):
    p.accent(5.92, 1.45, 1.5)
    words = p.text(p.data["text"], 1.7, 2.0, 9.933, 2.9, 34, align="center", anchor="middle")
    by = p.text(p.data.get("by", ""), 1.7, 5.25, 9.933, 0.6, 16, "accent", align="center")
    p.finish([("fade", words), by])


def chart(p):
    d = p.data
    title = p.heading()
    graph = fx.bar_chart(p.s, 0.8, 2.4, 11.733, 4.1, d["categories"], d["values"], d.get("highlight", 0),
                         p.c["text"], p.c["muted"], p.c["accent"], p.rtl, d.get("format", "#,##0"))
    p.finish([title, ("fade", graph)])


def closing(p):
    p.full_bleed("art:rings")
    title = p.text(p.data["title"], 1.7, 2.2, 9.933, 1.8, 52, bold=True, align="center", anchor="bottom")
    p.accent(5.92, 4.3, 1.5)
    sub = p.text(p.data.get("subtitle", ""), 1.7, 4.65, 9.933, 0.8, 20, "muted", align="center")
    p.finish([("zoom", title), sub])


LAYOUTS = {f.__name__: f for f in (cover, section, cards, stats, timeline, split, quote, chart, closing)}


def build(spec, out, base=pathlib.Path(".")):
    palette = spec.get("palette", "Midnight Gold")
    deck = {"prs": fx.new_deck(), "rtl": spec.get("rtl", False), "base": base,
            "colors": PALETTES[palette] if isinstance(palette, str) else palette}
    for data in spec["slides"]:
        LAYOUTS[data["layout"]](Page(deck, data))
    deck["prs"].save(out)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    source = pathlib.Path(sys.argv[1]).resolve()
    build(json.loads(source.read_text(encoding="utf-8-sig")), sys.argv[2], source.parent)
