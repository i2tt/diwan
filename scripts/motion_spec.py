"""Usage: python motion_spec.py deck.pptx -> Markdown Motion & Transition Spec read from the file."""
import sys

from pptx import Presentation
from pptx.oxml.ns import qn

P14_DUR = "{http://schemas.microsoft.com/office/powerpoint/2010/main}dur"
MORPH = "{http://schemas.microsoft.com/office/powerpoint/2015/09/main}morph"
TRIGGERS = {"afterEffect": "After Previous", "withEffect": "With Previous", "clickEffect": "On Click"}


def seconds(ms):
    return f"{int(ms) / 1000:g}s"


def transition(root):
    for t in root.iter(qn("p:transition")):
        kind = "Morph" if t.find(MORPH) is not None else (
            t[0].tag.split("}")[1].title() if len(t) else "None")
        return f"{kind} {seconds(t.get(P14_DUR))}" if t.get(P14_DUR) else kind
    return "None"


def entrances(slide):
    names = {s.shape_id: s.name for s in slide.shapes}
    for ctn in slide._element.iter(qn("p:cTn")):
        if ctn.get("presetClass") is None:
            continue
        delay = ctn.find(f"{qn('p:stCondLst')}/{qn('p:cond')}")
        target = next(ctn.iter(qn("p:spTgt")), None)
        durations = [int(c.get("dur")) for c in ctn.iter(qn("p:cTn"))
                     if c is not ctn and c.get("dur", "").isdigit()]
        name = names.get(int(target.get("spid")), "?") if target is not None else "?"
        yield (name, TRIGGERS.get(ctn.get("nodeType"), ctn.get("nodeType")),
               seconds(delay.get("delay", 0) if delay is not None else 0),
               seconds(max(durations, default=0)))


def spec(path):
    lines = ["# Motion & Transition Spec"]
    previous = set()
    for n, slide in enumerate(Presentation(path).slides, 1):
        current = {s.name for s in slide.shapes if s.name.startswith("!!")}
        lines += ["", f"## Slide {n}", "", f"Transition: {transition(slide._element)}",
                  f"Morph pairs with previous slide: {', '.join(sorted(current & previous)) or 'none'}"]
        rows = list(entrances(slide))
        if rows:
            lines += ["", "| Element | Trigger | Delay | Duration |", "|---|---|---|---|"]
            lines += [f"| {' | '.join(row)} |" for row in rows]
        previous = current
    return "\n".join(lines)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(spec(sys.argv[1]))
