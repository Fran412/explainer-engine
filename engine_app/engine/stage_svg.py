"""Custom drawings: the AI (or you) can draw an object the library does not have, as a small piece of SVG.

The markup is NEVER trusted. It is parsed, only a short list of drawing elements and attributes is kept, every value is
checked, ids are rewritten, and the size is capped. Anything else (scripts, links, styles, images, filters, external data) is dropped.

Draw inside a 200 x 200 box centred on 0,0 (x and y from -100 to 100), no background. Use single quotes for attributes.
"""
import hashlib
import re
import xml.etree.ElementTree as ET

from . import stage as S
from .stage import f, esc

ELEMENTS = {"g", "path", "circle", "ellipse", "rect", "line", "polyline", "polygon", "text", "tspan", "linearGradient", "radialGradient", "stop", "defs"}
NUM = re.compile(r"^-?(?:\d+\.?\d*|\.\d+)(?:[eE]-?\d+)?%?$")
PATHD = re.compile(r"^[MmLlHhVvCcSsQqTtAaZz0-9eE.,\s+\-]{1,3000}$")
POINTS = re.compile(r"^[0-9eE.,\s+\-]{1,1500}$")
HEXC = re.compile(r"^#[0-9a-fA-F]{3,8}$")
WORD = re.compile(r"^[A-Za-z]{3,20}$")
ID = re.compile(r"^[A-Za-z0-9_\-]{1,20}$")
URLREF = re.compile(r"^url\(#([A-Za-z0-9_\-]{1,20})\)$")
TRANSFORM = re.compile(r"^(?:\s*(?:translate|rotate|scale|skewX|skewY|matrix)\(\s*[-0-9.eE,\s]+\)\s*){1,6}$")
NUMERIC_ATTRS = {"cx", "cy", "r", "rx", "ry", "x", "y", "x1", "y1", "x2", "y2", "width", "height", "stroke-width", "opacity", "fill-opacity",
                 "stroke-opacity", "font-size", "offset", "stop-opacity", "dx", "dy"}
COLOR_ATTRS = {"fill", "stroke", "stop-color"}
ENUM_ATTRS = {"stroke-linecap": {"round", "butt", "square"}, "stroke-linejoin": {"round", "miter", "bevel"}, "text-anchor": {"start", "middle", "end"},
              "font-weight": {"bold", "normal", "700", "400", "600", "800"}, "gradientUnits": {"userSpaceOnUse", "objectBoundingBox"},
              "fill-rule": {"evenodd", "nonzero"}}
MAX_CHARS, MAX_NODES = 12000, 260


def _local(tag):
    return tag.split("}", 1)[-1]


def _color_ok(v, uid):
    if v == "none" or HEXC.match(v) or WORD.match(v):
        return v
    m = URLREF.match(v)
    return f"url(#{uid}_{m.group(1)})" if m else None


def sanitize(markup, uid="d"):
    """Return safe SVG markup (a string) or '' if nothing usable is left. Never raises."""
    try:
        if not isinstance(markup, str) or not markup.strip() or len(markup) > MAX_CHARS or "<!" in markup or "<?" in markup:
            return ""
        root = ET.fromstring("<g>" + markup + "</g>")
        n = [0]

        def walk(el):
            n[0] += 1
            tag = _local(el.tag)
            if n[0] > MAX_NODES or tag not in ELEMENTS:
                return ""
            attrs = ""
            for k, v in el.attrib.items():
                k, v = _local(k), str(v).strip()
                if k in NUMERIC_ATTRS and NUM.match(v):
                    attrs += f' {k}="{esc(v)}"'
                elif k == "d" and tag == "path" and PATHD.match(v):
                    attrs += f' d="{esc(v)}"'
                elif k == "points" and tag in ("polyline", "polygon") and POINTS.match(v):
                    attrs += f' points="{esc(v)}"'
                elif k in COLOR_ATTRS and _color_ok(v, uid):
                    attrs += f' {k}="{esc(_color_ok(v, uid))}"'
                elif k in ENUM_ATTRS and v in ENUM_ATTRS[k]:
                    attrs += f' {k}="{esc(v)}"'
                elif k in ("transform",) and tag in ("g", "path", "circle", "ellipse", "rect", "line", "polyline", "polygon", "text") and TRANSFORM.match(v):
                    attrs += f' transform="{esc(v)}"'
                elif k == "id" and ID.match(v):
                    attrs += f' id="{uid}_{esc(v)}"'
            inner = ""
            if tag in ("text", "tspan"):
                inner = esc((el.text or "")[:40])
            for ch in el:
                inner += walk(ch)
            if tag in ("text", "tspan") and not inner.strip():
                return ""
            if tag in ("circle", "ellipse", "rect", "path", "line", "polyline", "polygon", "stop") or inner:
                return f"<{tag}{attrs}>{inner}</{tag}>"
            return f"<{tag}{attrs}/>" if tag in ("g", "defs") else ""

        out = "".join(walk(ch) for ch in root)
        return out if out.strip() else ""
    except Exception:  # noqa
        return ""


_CACHE = {}


def k_svg(c, p):
    raw = p.get("svg", "")
    key = hashlib.md5((c.id + str(raw)).encode("utf-8", "ignore")).hexdigest()
    if key not in _CACHE:
        if len(_CACHE) > 200:
            _CACHE.clear()
        _CACHE[key] = sanitize(raw, "u" + key[:6])
    body = _CACHE[key]
    if not body:
        return ""
    sc = float(p.get("size", 1.0) or 1.0)
    return f'<g transform="scale({f(sc)})">{body}</g>'


def register():
    S.KINDS["svg"] = k_svg


register()
