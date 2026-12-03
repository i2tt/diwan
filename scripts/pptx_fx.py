"""python-pptx helpers: cropped pictures, scrims, RTL text, charts, transitions and animation."""
import io

from PIL import Image, ImageOps
from lxml import etree
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

P = "http://schemas.openxmlformats.org/presentationml/2006/main"
W, H = 13.333, 7.5
SMOOTH = 'decel="100000" fill="hold"'


def rgb(value):
    return RGBColor.from_string(value)


def new_deck():
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(W), Inches(H)
    return prs


def slide(prs, bg):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = rgb(bg)
    return s


def picture(s, path, x, y, w, h, dpi=192):
    """Centre-crop to the box ratio, never stretch, never upscale."""
    img = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    scale = min(dpi, img.width / w, img.height / h)
    img = ImageOps.fit(img, (round(w * scale), round(h * scale)), Image.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=92)
    buf.seek(0)
    return s.shapes.add_picture(buf, Inches(x), Inches(y), Inches(w), Inches(h))


def box(s, x, y, w, h, color, kind=MSO_SHAPE.RECTANGLE):
    shp = s.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    if kind == MSO_SHAPE.ROUNDED_RECTANGLE:
        shp.adjustments[0] = 0.06
    shp.fill.solid()
    shp.fill.fore_color.rgb = rgb(color)
    shp.line.fill.background()
    shp.shadow.inherit = False
    return shp


def _alpha(clr, opacity):
    for old in clr.findall(qn("a:alpha")):
        clr.remove(old)
    etree.SubElement(clr, qn("a:alpha")).set("val", str(int(opacity * 100000)))


def overlay(s, x, y, w, h, color="000000", opacity=0.5):
    shp = box(s, x, y, w, h, color)
    _alpha(shp.fill._xPr.find(qn("a:solidFill"))[0], opacity)
    return shp


def gradient(s, x, y, w, h, color, start=0.95, end=0.2, angle=0):
    """Scrim that fades from `start` opacity to `end`; angle 0 runs left to right."""
    shp = box(s, x, y, w, h, color)
    shp.fill.gradient()
    shp.fill.gradient_angle = angle
    for stop, position, opacity in zip(shp.fill.gradient_stops, (0.0, 1.0), (start, end)):
        stop.position = position
        stop.color.rgb = rgb(color)
        _alpha(stop._gs[0], opacity)
    return shp


def text(s, content, x, y, w, h, size=18, color="FFFFFF", bold=False, rtl=False,
         align=None, font=None, anchor=None):
    font = font or ("IBM Plex Sans Arabic" if rtl else "Inter")
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    if anchor == "bottom":
        tf.vertical_anchor = MSO_ANCHOR.BOTTOM
    elif anchor == "middle":
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    for i, line in enumerate(str(content).split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        if rtl:
            p._p.get_or_add_pPr().set("rtl", "1")
        sides = {"center": PP_ALIGN.CENTER, "end": PP_ALIGN.LEFT if rtl else PP_ALIGN.RIGHT}
        p.alignment = sides.get(align, PP_ALIGN.RIGHT if rtl else PP_ALIGN.LEFT)
        r = p.add_run()
        r.text = line
        f = r.font
        f.size, f.bold, f.name = Pt(size), bold, font
        f.color.rgb = rgb(color)
        rPr = r._r.get_or_add_rPr()
        if rtl:
            rPr.set("lang", "ar-SA")
        rPr.find(qn("a:latin")).addnext(etree.Element(qn("a:cs"), typeface=font))
    return tb


def bar_chart(s, x, y, w, h, categories, values, highlight, color, muted, accent,
              rtl=False, number_format="#,##0"):
    """Native, editable column chart with one highlighted bar and no clutter."""
    data = CategoryChartData()
    data.categories = categories
    data.add_series("", values)
    frame = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(x), Inches(y),
                               Inches(w), Inches(h), data)
    chart = frame.chart
    chart.has_legend = chart.has_title = False
    chart.font.size = Pt(14)
    chart.font.color.rgb = rgb(color)
    chart.font.name = "IBM Plex Sans Arabic" if rtl else "Inter"
    chart.value_axis.visible = False
    chart.value_axis.has_major_gridlines = False
    chart.category_axis.format.line.fill.background()
    chart.category_axis.reverse_order = rtl
    plot = chart.plots[0]
    plot.gap_width = 60
    plot.has_data_labels = True
    plot.data_labels.number_format = number_format
    plot.data_labels.number_format_is_linked = False
    plot.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
    for i, point in enumerate(plot.series[0].points):
        point.format.fill.solid()
        point.format.fill.fore_color.rgb = rgb(accent if i == highlight else muted)
    return frame


def notes(s, content):
    s.notes_slide.notes_text_frame.text = content


def morph(s, ms=700):
    xml = f"""<mc:AlternateContent xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006">
 <mc:Choice xmlns:p159="http://schemas.microsoft.com/office/powerpoint/2015/09/main" Requires="p159">
  <p:transition xmlns:p="{P}" xmlns:p14="http://schemas.microsoft.com/office/powerpoint/2010/main" spd="med" p14:dur="{ms}">
   <p159:morph option="byObject"/>
  </p:transition>
 </mc:Choice>
 <mc:Fallback><p:transition xmlns:p="{P}" spd="med"><p:fade/></p:transition></mc:Fallback>
</mc:AlternateContent>"""
    _insert(s, etree.fromstring(xml))


def fade(s):
    _insert(s, etree.fromstring(f'<p:transition xmlns:p="{P}" spd="med"><p:fade/></p:transition>'))


def _behaviours(effect, tgt, ids, dur, rtl):
    """Return (presetID, presetSubtype, xml) for one entrance effect."""
    show = (f'<p:set><p:cBhvr><p:cTn id="{next(ids)}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>'
            f'{tgt}<p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr>'
            '<p:to><p:strVal val="visible"/></p:to></p:set>')

    def filtered(name):
        return f'<p:animEffect transition="in" filter="{name}"><p:cBhvr><p:cTn id="{next(ids)}" dur="{dur}"/>{tgt}</p:cBhvr></p:animEffect>'

    def moving(attr, start, end):
        return (f'<p:anim calcmode="lin" valueType="num"><p:cBhvr><p:cTn id="{next(ids)}" dur="{dur}" {SMOOTH}/>{tgt}'
                f'<p:attrNameLst><p:attrName>{attr}</p:attrName></p:attrNameLst></p:cBhvr><p:tavLst>'
                f'<p:tav tm="0"><p:val><p:strVal val="{start}"/></p:val></p:tav>'
                f'<p:tav tm="100000"><p:val><p:strVal val="{end}"/></p:val></p:tav></p:tavLst></p:anim>')

    if effect == "fade":
        return 10, 0, show + filtered("fade")
    if effect == "wipe":
        side, subtype = ("right", 2) if rtl else ("left", 8)
        return 22, subtype, show + filtered(f"wipe({side})")
    if effect == "zoom":
        return 53, 16, (show + moving("ppt_w", "#ppt_w*0.85", "#ppt_w")
                        + moving("ppt_h", "#ppt_h*0.85", "#ppt_h") + filtered("fade"))
    if effect == "rise":
        return 42, 0, show + filtered("fade") + moving("ppt_y", "#ppt_y+.04", "#ppt_y")
    raise ValueError(f"unknown effect: {effect}")


def animate(s, groups, step_ms=100, dur_ms=450, effect="rise", rtl=False, ken_burns=None):
    """Staggered entrance, starting automatically.

    groups: shapes or lists of shapes; each entry starts step_ms after the one before.
    An entry may be (effect_name, shape_or_list) to override the default effect.
    ken_burns: a background picture to zoom slowly for the whole time the slide is up.
    """
    ids = iter(range(3, 100000))
    effects, builds = [], []

    def add(shape, preset, subtype, cls, delay, body):
        node = "withEffect" if effects else "afterEffect"
        effects.append(f'<p:par><p:cTn id="{next(ids)}" presetID="{preset}" presetClass="{cls}" '
                       f'presetSubtype="{subtype}" fill="hold" grpId="0" nodeType="{node}">'
                       f'<p:stCondLst><p:cond delay="{delay}"/></p:stCondLst><p:childTnLst>{body}</p:childTnLst></p:cTn></p:par>')
        # bldP is only valid for shapes that carry a text body
        if shape._element.find(qn("p:txBody")) is not None:
            builds.append(f'<p:bldP spid="{shape.shape_id}" grpId="0" animBg="1"/>')

    def target(shape):
        return f'<p:tgtEl><p:spTgt spid="{shape.shape_id}"/></p:tgtEl>'

    if ken_burns is not None:
        body = (f'<p:animScale><p:cBhvr><p:cTn id="{next(ids)}" dur="14000" fill="hold"/>{target(ken_burns)}</p:cBhvr>'
                '<p:by x="108000" y="108000"/></p:animScale>')
        add(ken_burns, 6, 0, "emph", 0, body)
    for i, entry in enumerate(groups):
        name, shapes = entry if isinstance(entry, tuple) else (effect, entry)
        for shape in shapes if isinstance(shapes, list) else [shapes]:
            preset, subtype, body = _behaviours(name, target(shape), ids, dur_ms, rtl)
            add(shape, preset, subtype, "entr", i * step_ms, body)
    if not effects:
        return
    bld = f"<p:bldLst>{''.join(builds)}</p:bldLst>" if builds else ""
    outer, inner = next(ids), next(ids)
    xml = f"""<p:timing xmlns:p="{P}"><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>
<p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>
<p:par><p:cTn id="{outer}" fill="hold"><p:stCondLst><p:cond delay="indefinite"/><p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond></p:stCondLst><p:childTnLst>
<p:par><p:cTn id="{inner}" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>{''.join(effects)}</p:childTnLst></p:cTn></p:par>
</p:childTnLst></p:cTn></p:par>
</p:childTnLst></p:cTn>
<p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>
<p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst>
</p:seq></p:childTnLst></p:cTn></p:par></p:tnLst>{bld}</p:timing>"""
    _insert(s, etree.fromstring(xml))


def _insert(s, el):
    # schema order inside p:sld: cSld, clrMapOvr, transition, timing, extLst
    root = s._element
    before = root.find(qn("p:extLst"))
    if el.tag != qn("p:timing"):
        timing = root.find(qn("p:timing"))
        before = timing if timing is not None else before
    if before is not None:
        before.addprevious(el)
    else:
        root.append(el)
