"""Usage: python qa.py deck.pptx out_dir  -> rule checks, then PDF and one PNG per slide."""
import pathlib
import shutil
import subprocess
import sys

from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.oxml.ns import qn

MAX_WORDS = 35
MIN_EMPTY = 0.30
MIN_PT = 12


def find_tool(name, *patterns):
    hit = shutil.which(name)
    if hit:
        return hit
    for root, pattern in patterns:
        found = sorted(pathlib.Path(root).glob(pattern))
        if found:
            return str(found[-1])
    sys.exit(f"{name} not found")


def check(path):
    prs = Presentation(path)
    W, H = prs.slide_width, prs.slide_height
    problems = []
    if abs(W / H - 16 / 9) > 0.01:
        problems.append("slide size is not 16:9")
    previous = set()
    for n, slide in enumerate(prs.slides, 1):
        words = 0
        boxes = []
        used = Image.new("1", (320, 180))
        draw = ImageDraw.Draw(used)
        for shp in slide.shapes:
            if shp.has_text_frame:
                if shp.name != "Source":
                    words += len(shp.text_frame.text.split())
                sizes = [r.font.size.pt for p in shp.text_frame.paragraphs for r in p.runs if r.font.size]
                if sizes and min(sizes) < MIN_PT:
                    problems.append(f"slide {n}: '{shp.name}' has text under {MIN_PT} pt")
                left, top, right, bottom = shp.left, shp.top, shp.left + shp.width, shp.top + shp.height
                for other, a, b, c, d in boxes:
                    if min(right, c) - max(left, a) > 45720 and min(bottom, d) - max(top, b) > 45720:
                        problems.append(f"slide {n}: text boxes '{other}' and '{shp.name}' overlap")
                if shp.text_frame.text.strip():
                    boxes.append((shp.name, left, top, right, bottom))
            if shp.has_table:
                words += sum(len(c.text.split()) for c in shp.table.iter_cells())
            x, y, w, h = shp.left, shp.top, shp.width, shp.height
            if x < 0 or y < 0 or x + w > W + 1000 or y + h > H + 1000:
                problems.append(f"slide {n}: '{shp.name}' goes off the slide")
            # full-bleed backgrounds and scrims do not count against whitespace
            if w * h < 0.9 * W * H:
                draw.rectangle([x / W * 320, y / H * 180, (x + w) / W * 320, (y + h) / H * 180], fill=1)
        if words > MAX_WORDS:
            problems.append(f"slide {n}: {words} words (max {MAX_WORDS})")
        animated = {int(e.get("spid")) for e in slide._element.iter(qn("p:spTgt"))}
        for shp in slide.shapes:
            if shp.name.startswith("!!") and shp.shape_id in animated:
                problems.append(f"slide {n}: '{shp.name}' is a Morph element and also has an entrance")
        names = {s.name for s in slide.shapes if s.name.startswith("!!")}
        if n > 1 and names and not names & previous:
            problems.append(f"slide {n}: no '!!' element pairs with the slide before")
        previous = names
        empty = used.histogram()[0] / (320 * 180)
        if empty < MIN_EMPTY:
            problems.append(f"slide {n}: only {empty:.0%} empty space")
    return problems


def render(path, out):
    out.mkdir(parents=True, exist_ok=True)
    soffice = find_tool("soffice", (r"C:\Program Files", "LibreOffice/program/soffice.exe"))
    packages = pathlib.Path.home() / "AppData/Local/Microsoft/WinGet/Packages"
    pdftoppm = find_tool("pdftoppm", (packages, "oschwartz10612.Poppler*/**/pdftoppm.exe"))
    subprocess.run([soffice, "--headless", "--convert-to", "pdf", "--outdir", str(out), str(path)],
                   check=True, capture_output=True, timeout=180)
    for old in out.glob("slide-*.png"):
        old.unlink()
    subprocess.run([pdftoppm, "-png", "-r", "96", str(out / (path.stem + ".pdf")), str(out / "slide")],
                   check=True, timeout=180)
    return sorted(out.glob("slide-*.png"))


if __name__ == "__main__":
    deck, out = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
    problems = check(deck)
    pngs = render(deck, out)
    print("\n".join(problems) or "rule checks passed")
    print("review each image:", *pngs, sep="\n")
    sys.exit(1 if problems else 0)
