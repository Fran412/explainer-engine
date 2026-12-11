"""Catalog sheets for the stage library (what the AI director can use)."""
import io

from . import stage as S

# (kind, props, scale, dy)   dy: where the origin sits inside its cell (ground-standing things use a big dy)
P = lambda **k: k


def people():
    it = []
    outs = [("suit", "navy", "short", "briefcase", "stand"), ("coat", "white", "short", "clipboard", "stand"), ("scrubs", "teal", "bun", "none", "stand"),
            ("hoodie", "purple", "afro", "laptop", "hold"), ("dress", "pink", "long", "bag", "stand"), ("casual", "orange", "cap", "phone", "hold"),
            ("suit", "slate", "bowler", "papers", "point"), ("casual", "blue", "hijab", "none", "cheer"), ("hoodie", "teal", "short", "none", "shock"),
            ("coat", "white", "long", "none", "think"), ("casual", "green", "bun", "megaphone", "point"), ("suit", "navy", "afro", "phone", "stand")]
    skins = ["light", "tan", "brown", "dark", "deep"]
    for i, (o, c, h, a, ps) in enumerate(outs):
        it.append(("person", P(outfit=o, color=c, hair=h, accessory=a, pose=ps, skin=skins[i % 5]), 1.0, 56, f"{o} / {ps}"))
    it.append(("crowd", P(n=5, bounce=True), 0.8, 56, "crowd"))
    return it


def places():
    t = ["office", "tower", "bank", "shop", "house", "factory", "hospital", "warehouse", "school"]
    sc = {"office": 0.62, "tower": 0.46, "bank": 0.62, "shop": 0.72, "house": 0.8, "factory": 0.55, "hospital": 0.62, "warehouse": 0.55, "school": 0.62}
    it = [("building", P(type=n, sign={"shop": "BAKERY", "bank": "FIRST BANK", "warehouse": "STORAGE", "office": "ACME"}.get(n, ""), accent="blue" if n != "hospital" else "red"), sc[n], 150, n) for n in t]
    it.append(("skyline", P(h=200), 0.22, 56, "skyline"))
    it.append(("tree", P(), 1.0, 56, "tree")); it.append(("cloud", P(), 1.0, 130, "cloud"))
    it.append(("road", P(speed=1.0), 0.4, 56, "road")); it.append(("water", P(), 0.5, 56, "water"))
    return it


def vehicles():
    return [("car", P(color="#c9d0e4"), 0.62, 56, "car"), ("car", P(color="red"), 0.62, 56, "car red"), ("f1", P(color="#d62828"), 0.95, 56, "f1"),
            ("truck", P(text="DELIVERY"), 0.72, 56, "truck"), ("bus", P(text="CITY BUS"), 0.62, 56, "bus"), ("van", P(text="EXPRESS"), 0.9, 56, "van"),
            ("plane", P(), 0.7, 130, "plane"), ("ship", P(), 0.6, 56, "ship"), ("rocket", P(), 0.8, 130, "rocket"), ("car_vintage", P(), 0.95, 56, "vintage")]


def objects():
    return [("document", P(title="REPORT", seal="red"), 1.0, 130, "document"), ("docstack", P(n=8), 1.0, 56, "docstack"), ("stamp", P(text="TOP SECRET"), 0.9, 130, "stamp"),
            ("money", P(type="bill"), 1.0, 130, "bill"), ("money", P(type="coin"), 1.0, 130, "coin"), ("money", P(type="coinstack"), 1.0, 56, "coins"),
            ("money", P(type="bag"), 1.0, 56, "bag"), ("money", P(type="safe"), 0.9, 56, "safe"), ("money", P(type="card"), 0.9, 130, "card"),
            ("phone", P(ring=1.0), 0.9, 130, "phone"), ("laptop", P(screen="code"), 0.9, 56, "laptop"), ("server", P(n=4), 0.9, 56, "server"),
            ("tv", P(), 0.9, 56, "tv"), ("table", P(), 0.7, 56, "table")]


def icons():
    names = ["check", "cross", "warning", "lock", "unlock", "shield", "search", "key", "gear", "bulb", "bell", "heart", "star", "bolt", "flag", "pin", "cloud", "mail",
             "chat", "fire", "clock", "globe", "eye", "user", "up", "down", "dollar", "naira", "wifi", "play", "code", "database", "chip", "bank", "bug", "question"]
    cols = ["blue", "green", "red", "gold", "teal", "purple", "orange", "pink"]
    return [("icon", P(name=n, color=cols[i % 8]), 0.8, 130, n) for i, n in enumerate(names)]


def data():
    return [("chart", P(type="bars", data=[3, 5, 4, 8, 6, 9], p=1.0), 0.45, 130, "bars"), ("chart", P(type="line", data=[2, 3, 2.5, 5, 6, 9], p=1.0), 0.45, 130, "line"),
            ("chart", P(type="pie", data=[40, 25, 20, 15]), 0.6, 130, "pie"), ("chart", P(type="donut", data=[60, 25, 15]), 0.6, 130, "donut"),
            ("gauge", P(value=0.72, label="RISK"), 0.9, 110, "gauge"), ("bar", P(value=0.64, label="SALES"), 0.5, 130, "bar"),
            ("counter", P(value=24629754, fmt="money", label="FINE"), 0.5, 130, "counter"), ("timeline", P(w=760), 0.28, 130, "timeline"),
            ("arrow", P(dx=180, dy=0, bend=0.2), 0.5, 130, "arrow"), ("flow", P(dx=260, item="coin"), 0.5, 130, "flow"),
            ("burst", P(p=0.4), 0.8, 130, "burst"), ("ripple", P(), 0.7, 130, "ripple")]


def ui():
    ln_ = ["def greet(name):", "    msg = \"Hello\" + name", "    return msg  # done"]
    return [("window", P(w=300, h=200, title="Dashboard", sidebar=80, items=["Home", "Reports", "Team"], active=1), 0.75, 130, "window"),
            ("browser", P(w=340, h=200, url="tool.example.com", tab="Tool"), 0.75, 130, "browser"),
            ("cursor", P(click=0.4), 2.0, 110, "cursor"), ("button", P(text="Run workflow", hl=1.0), 1.2, 130, "button"),
            ("toggle", P(on=1.0, label="Auto-save"), 1.2, 130, "toggle"), ("input", P(text="Summarise this page", w=300), 0.95, 130, "input"),
            ("dropdown", P(open=1.0, sel=1, options=["GPT", "Claude", "Gemini"], w=220), 0.95, 150, "dropdown"),
            ("panel", P(title="Usage", w=240, h=140, hl=1.0), 0.95, 130, "panel"), ("tile", P(letter="N", color="purple", label="Notes", r=36), 1.0, 130, "tile"),
            ("badge", P(text="NEW"), 1.6, 130, "badge"), ("kbd", P(keys="Ctrl K"), 1.3, 130, "kbd"),
            ("code", P(lines=ln_, w=340), 0.9, 130, "code"), ("terminal", P(lines=["$ npm install", "added 42 packages"], w=320), 0.9, 130, "terminal"),
            ("filetree", P(items=["src/", "  app.js", "  utils.js", "README.md"], hl=1), 0.95, 130, "filetree"),
            ("table", P(w=360), 0.85, 130, "table"), ("toast", P(text="Deployed successfully"), 1.1, 130, "toast"),
            ("chat", P(messages=[["user", "Write a summary"], ["bot", "Here is a short summary..."]], w=300), 0.9, 120, "chat"),
            ("node", P(label="Send email", icon="mail", status="running"), 1.1, 130, "node"), ("node", P(label="Save to sheet", icon="database", status="done", color="teal"), 1.1, 130, "node"),
            ("loader", P(), 1.8, 130, "loader"), ("pricing", P(name="PRO", price="$12", hl=True), 0.8, 130, "pricing"), ("tabs", P(items=["Overview", "Usage", "Billing"]), 1.2, 130, "tabs")]


def mech():
    toaster = ("<rect x='-70' y='-30' width='140' height='80' rx='14' fill='#c0c7d9' stroke='#ffffff' stroke-width='3'/><rect x='-45' y='-44' width='34' height='20' rx='4' fill='#3a4570'/>"
               "<rect x='11' y='-44' width='34' height='20' rx='4' fill='#3a4570'/><circle cx='55' cy='20' r='7' fill='#ff7a1a'/>")
    return [("pot", P(water=0.6, boil=1.0, rice=0.5), 0.95, 56, "pot (boiling)"), ("flame", P(), 1.0, 56, "flame"), ("steam", P(), 1.0, 56, "steam"),
            ("droplet", P(), 1.2, 110, "droplet"), ("thermometer", P(value=0.7, label="TEMP"), 0.85, 120, "thermometer"), ("magnet", P(strength=1.0), 1.0, 110, "magnet"),
            ("spring", P(compress=0.3), 1.0, 110, "spring"), ("lever", P(on=0.5, label="SWITCH"), 1.0, 110, "lever"), ("gears", P(), 1.2, 110, "gears"),
            ("svg", P(svg=toaster), 0.9, 110, "svg (custom)")]


SHEETS = {"mech": mech, "ui": ui, "people": people, "places": places, "vehicles": vehicles, "objects": objects, "icons": icons, "data": data}


def sheet_png(name, t=0.6, cols=4, cw=330, ch=260):
    from .render import png_size
    items = SHEETS[name]()
    rows = (len(items) + cols - 1) // cols
    Wd, Hd = cols * cw, rows * ch
    ctx = S.Ctx(t)
    body = ""
    for i, (kind, props, sc, dy, label) in enumerate(items):
        x, y = (i % cols) * cw + cw / 2, (i // cols) * ch + ch - dy
        ctx.id = f"c{i}"
        p = dict(props)
        p["_x"] = x
        body += f'<g transform="translate({x},{y}) scale({sc})">{S.KINDS[kind](ctx, p)}</g>'
        body += S.T(x, (i // cols) * ch + ch - 16, label, 16, "#8d97b8", "middle", 2)
    svg = (f'<svg width="{Wd}" height="{Hd}" viewBox="0 0 {Wd} {Hd}" xmlns="http://www.w3.org/2000/svg"><defs>{"".join(ctx.defs)}</defs>'
           f'<rect width="{Wd}" height="{Hd}" fill="#080b16"/>{body}</svg>')
    return png_size(svg, Wd, Hd)
