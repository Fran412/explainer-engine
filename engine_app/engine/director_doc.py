"""What the AI director is told about the drawing library, plus one worked example."""
import json

KIND_DOC = """PEOPLE
- person (ground): outfit suit|coat|scrubs|hoodie|dress|casual; color; hair short|long|bun|afro|cap|bowler|hijab; skin light|tan|brown|dark|deep; pose stand|point|hold|cheer|shock|think; accessory none|briefcase|phone|clipboard|bag|laptop|papers|megaphone. "flip":-1 makes it face left (do that for anyone entering from the right). Walks automatically when moved sideways. Height about 0.2 of the frame at s=1.3.
- crowd (ground): n, color, bounce(true)
PLACES AND SCENERY
- building (ground): type office|tower|bank|shop|house|factory|hospital|warehouse|school; sign (text); accent color; lit 0-1. Use s 0.8-1.2.
- workshop (ground): a small garage/shop with a lit door. props sign (text), glow 0-1 (set glow up to light the door).   - lamp (ground): street lamp with a glow.
- skyline (ground, wide), tree (ground), cloud (float), road (ground, props speed), water (ground), hill (special: a slope on the right; leave x 0, y 0), signboard (ground, props text; for placing on a hill give y in pixels from the hill)
VEHICLES
- car (ground; color), car_vintage (ground; 1910s green racer with a driver), f1 (ground; color), truck/bus/van (ground; text), ship (ground), plane (float), rocket (float). Wheels turn when they move. Use s 1.6-1.9 for the hero car.
OBJECTS
- document (float; title, seal color, lines), docstack (ground; n pages), money (float; type bill|coin|coinstack|bag|safe|card; symbol; safe has open 0-1), phone (float; ring 0-1 shakes it), laptop (ground; screen code|chart|video), server (ground; n), tv (ground), table (ground)
- icon (float): name check|cross|warning|lock|unlock|shield|search|key|gear|bulb|bell|heart|star|bolt|flag|pin|cloud|mail|chat|fire|clock|globe|eye|user|up|down|dollar|naira|wifi|play|code|database|chip|bank|bug|question|exclaim; color; r (radius, default 34; use s to scale)
DATA AND EFFECTS
- counter (float): value, fmt money|int|pct|dec, prefix, suffix, color, size, label. Animate with the count action.   - number (float): value, size, color (big blue year).
- bar (float): value 0-1, label, color.   - gauge (float): value 0-1, label.   - chart (float): type bars|line|pie|donut, data [numbers], p 0-1 (set p from 0 to 1 to draw it), label.
- timeline (float): marks [[0-1,"label"],...], p 0-1 (set p to reveal), w.   - arrow (float): dx, dy, bend, color, p 0-1 (draws on).   - flow (float): dx, dy, item coin|doc|bill|dot, n, speed (items travel along a line).
- burst (float): p 0-1 (impact lines).   - ripple (float).   - stamp: use the stamp action.   - chip: use the chip action (or declare one in cast to animate it).
- halo (float): a soft glow behind the hero: color, r, op.   - sparkle (float): twinkling star.   - title (float): text, size, ls (letter spacing, set it from 28 to 11 to make it settle), ul 0-1 (underline); text (float): text, size, color, ls.
- ecg (special): a heartbeat line across the frame: head 0-1 (how far it has drawn), amp (beat height; 0.04 is a flatline), color, scroll. Place at x 0, y 0.43.   - deaths (float): row of n marks, set "shown" 0..n to stamp them one by one.
- clapper (float): text, open 0-1 (set open from 1 to 0 with ease snap to clap).   - xmark (float): big red X, p 0-1.
MECHANICS AND HOUSEHOLD (use these to explain how things work)
- pot (ground, bottom centre): water 0-1, boil 0-1 (bubbles), lid 0-1 (lifts), rice 0-1, color.   - flame (ground): intensity 0-1.   - steam (bottom centre, rises forever): amount 0-1.   - droplet (float): color.
- thermometer (float): value 0-1 (blue to red), label.   - magnet (float): strength 0-1 (field lines; set it to 0 to switch it off).   - spring (float): compress 0-1, color.   - lever (float): a switch; on 0-1 flips it, label.   - gears (float): speed.
- svg (float): DRAW ANYTHING that is not in this list. props.svg is a string of SVG shapes drawn inside a 200x200 box centred on 0,0 (x and y from -100 to 100), no background, no outer <svg> tag. Allowed: g path circle ellipse rect line polyline polygon text linearGradient radialGradient stop; attributes fill stroke stroke-width opacity transform and the usual geometry. Use single quotes for attributes (it sits inside JSON), plain colours or hex, at most about 40 shapes, and add a thin light outline (stroke='#ffffff' stroke-width='3') so it reads on the dark stage. Scale it with the s field. Example (a toaster): "svg": "<rect x='-70' y='-30' width='140' height='80' rx='14' fill='#c0c7d9' stroke='#ffffff' stroke-width='3'/><rect x='-45' y='-44' width='34' height='20' rx='4' fill='#3a4570'/><rect x='11' y='-44' width='34' height='20' rx='4' fill='#3a4570'/><circle cx='55' cy='20' r='7' fill='#ff7a1a'/>". Draw one object per svg actor, then move or pulse it like any other actor. You can set "size" (a number) to scale it.
SOFTWARE / INTERFACE (sizes w, h are in pixels, e.g. browser w 600 h 360; all float; for explaining tools and apps. Generic UI only, never real brand logos; use tile with a letter for "a tool")
- browser: w,h, url (typed out with p), tab.   - window: w,h, title, sidebar (px width), items [labels], active index.   - panel: w,h, title, hl 0-1 (highlight ring).
- cursor: the mouse pointer. Move it with the move action; click by setting click 0 (instantly) then 1 over 0.3s.
- button: text, color, press 0-1 (squash when clicked: set to 1 then back to 0), hl 0-1 (glow).   - toggle: on 0-1, label.   - input: text, p 0-1 (typing progress), placeholder, label, w, focus.   - dropdown: options [..], sel index, open 0-1.
- code: lines ["..",".."], p 0-1 (typed out with a caret), w, title.   - terminal: lines ["$ cmd","output"], p 0-1 (typed).   - filetree: items ["src/","  app.js"], p 0-1 reveals, hl index.   - table: columns [..], rows [[..]], p 0-1 reveals rows, hl row.
- chat: messages [["user","text"],["bot","text"]], p 0-1 reveals messages.   - toast: text, icon, color, p 0-1 slides in.   - node: a workflow step: label, icon (any icon name), color, status idle|running|done|error (set it to change).   - loader: type spinner|bar, value.
- tile: letter, color, label, r (a generic app icon).   - badge: text, color.   - kbd: keys "Ctrl K".   - tabs: items, active.   - pricing: name, price, per, features [..], hl.
- For tool explainers: put the interface on stage, move the cursor to what you are talking about, click it, type text with p, and let results appear (nodes, toasts, code). Connect steps with arrow or flow actors.
- car props you can animate with set: cracks 0-1 (cracks appear/heal), glow 0-1 (gold aura). Any numeric prop can be tweened with set."""

_EX = {
    "cast": [
        {"id": "halo", "kind": "halo", "x": 0.5, "y": 0.64, "z": -5, "props": {"color": "#2c4bff", "r": 330, "op": 0.6}},
        {"id": "ecg", "kind": "ecg", "x": 0, "y": 0.43, "z": 1, "props": {"x0": 40, "x1": 984, "head": 0.03, "amp": 1.0, "color": "#27d17f", "scroll": 0.5}},
        {"id": "car", "kind": "car", "x": 0.5, "y": "ground", "s": 1.85, "z": 2, "props": {"color": "#e6eaf4"}},
        {"id": "deaths", "kind": "deaths", "x": 0.5, "y": 0.26, "z": 3, "props": {"n": 7, "shown": 0}},
    ],
    "beats": [
        {"n": 1, "hl": ["DIED", "SEVEN", "TIMES"], "actions": [
            {"do": "enter", "who": "halo", "from": "fade", "at": "start", "dur": 0.6},
            {"do": "enter", "who": "car", "from": "fade", "at": "start", "dur": 0.4},
            {"do": "enter", "who": "ecg", "from": "fade", "at": "start"},
            {"do": "set", "who": "ecg", "prop": "head", "value": 0.2, "at": "start", "dur": 0.9},
            {"do": "set", "who": "ecg", "prop": "color", "value": "#ff4b4b", "at": "died"},
            {"do": "set", "who": "ecg", "prop": "head", "value": 1.0, "at": "died", "dur": 1.3, "ease": "linear"},
            {"do": "set", "who": "ecg", "prop": "amp", "value": 0.04, "at": "died", "dur": 1.3},
            {"do": "enter", "who": "deaths", "from": "fade", "at": "died"},
            {"do": "set", "who": "deaths", "prop": "shown", "value": 7, "at": "died", "dur": 1.2, "ease": "linear"},
            {"do": "flash", "at": "times", "strength": 0.45}]},
        {"n": 2, "hl": ["IMMORTAL"], "actions": [
            {"do": "hide", "who": "deaths", "at": "start"},
            {"do": "chip", "text": "JAMES BOND", "color": "blue", "x": 0.5, "y": 0.27, "at": "James", "until": "save"},
            {"do": "chip", "text": "COULDN'T SAVE IT", "color": "red", "x": 0.5, "y": 0.27, "at": "save", "until": "but"},
            {"do": "set", "who": "car", "prop": "cracks", "value": 1.0, "at": "save", "dur": 0.7},
            {"do": "chip", "text": "IMMORTAL", "color": "gold", "x": 0.5, "y": 0.27, "at": "immortal"},
            {"do": "set", "who": "car", "prop": "cracks", "value": 0.0, "at": "immortal", "dur": 0.8},
            {"do": "set", "who": "car", "prop": "glow", "value": 1.0, "at": "immortal", "dur": 0.8},
            {"do": "set", "who": "ecg", "prop": "color", "value": "#27d17f", "at": "immortal"},
            {"do": "set", "who": "ecg", "prop": "amp", "value": 1.15, "at": "immortal", "dur": 0.6}]},
    ]}
EXAMPLE = json.dumps(_EX, separators=(",", ":"))
