"""The Aston Martin story as a PLAN in the director's action language (what the AI should produce)."""
from . import stage as S

BEATS = [
    (1, "This car company died seven times."),
    (2, "James Bond couldn't save it, but he made it immortal."),
    (3, "It started in 1913, in a tiny London workshop."),
    (4, "Two men: Lionel Martin and Robert Bamford."),
    (5, "Martin loved racing up a hill called Aston Hill."),
    (6, "So they named their car after it: Aston Martin."),
]

SIGN_Y = S.hill_y(860)


def plan():
    cast = [
        {"id": "halo", "kind": "halo", "x": 0.5, "y": 0.64, "z": -5, "props": {"color": "#2c4bff", "r": 330, "op": 0.6}},
        {"id": "gold", "kind": "halo", "x": 0.5, "y": 0.64, "z": -4, "props": {"color": "#ffb84a", "r": 300, "op": 0.5, "ph": 1.5}},
        {"id": "ecg", "kind": "ecg", "x": 0, "y": 0.43, "z": 1, "props": {"x0": 40, "x1": 984, "head": 0.03, "amp": 1.0, "color": "#27d17f", "scroll": 0.5}},
        {"id": "car", "kind": "car", "x": 0.5, "y": "ground", "s": 1.85, "z": 2, "props": {"color": "#e6eaf4"}},
        {"id": "deaths", "kind": "deaths", "x": 0.5, "y": 0.26, "z": 3, "props": {"n": 7, "shown": 0}},
        {"id": "clap", "kind": "clapper", "x": 0.22, "y": 0.46, "s": 1.25, "rot": -6, "z": 3, "props": {"text": "JAMES BOND", "open": 1.0}},
        {"id": "xm", "kind": "xmark", "x": 0.22, "y": 0.46, "s": 1.3, "z": 4, "props": {"p": 0}},
        {"id": "sp1", "kind": "sparkle", "x": 0.34, "y": 0.58, "z": 4, "props": {"size": 24}},
        {"id": "sp2", "kind": "sparkle", "x": 0.66, "y": 0.6, "z": 4, "props": {"size": 22, "ph": 2}},
        {"id": "sp3", "kind": "sparkle", "x": 0.43, "y": 0.49, "z": 4, "props": {"size": 20, "ph": 4}},
        {"id": "shop", "kind": "workshop", "x": 0.5, "y": "ground", "s": 1.12, "z": 1, "props": {"glow": 0.15}},
        {"id": "lamp", "kind": "lamp", "x": 0.885, "y": "ground", "s": 1.12, "z": 1},
        {"id": "year", "kind": "number", "x": 0.5, "y": 0.23, "z": 3, "props": {"size": 62, "color": "blue", "value": 1880}},
        {"id": "lionel", "kind": "person", "x": 0.25, "y": "ground", "s": 1.3, "z": 2, "props": {"coat": "#2b5cff", "hair": "cap"}},
        {"id": "bamford", "kind": "person", "x": 0.75, "y": "ground", "s": 1.3, "z": 2, "flip": -1, "props": {"coat": "#7a5538", "hair": "bowler"}},
        {"id": "hill", "kind": "hill", "x": 0, "y": 0, "z": 0},
        {"id": "sign", "kind": "signboard", "x": 860, "y": SIGN_Y, "z": 1, "props": {"text": "ASTON HILL"}},
        {"id": "vcar", "kind": "car_vintage", "x": -140, "y": S.hill_y(-140), "s": 1.2, "z": 3},
        {"id": "ca", "kind": "chip", "x": 0.24, "y": 0.46, "z": 6, "props": {"text": "ASTON", "color": "cream", "size": 20}},
        {"id": "cm", "kind": "chip", "x": 0.76, "y": 0.46, "z": 6, "props": {"text": "MARTIN", "color": "blue", "size": 20}},
        {"id": "title", "kind": "title", "x": 0.5, "y": 0.37, "z": 5, "props": {"text": "ASTON MARTIN", "size": 64, "ls": 28, "ul": 0}},
        {"id": "sub", "kind": "text", "x": 0.5, "y": 0.455, "z": 5, "props": {"text": "NAMED AFTER A HILL", "size": 15, "ls": 5}},
    ]
    B = []
    B.append({"n": 1, "hl": ["DIED", "SEVEN", "TIMES"], "actions": [
        {"do": "enter", "who": "halo", "from": "fade", "at": "start", "dur": 0.6},
        {"do": "enter", "who": "car", "from": "fade", "at": "start", "dur": 0.4},
        {"do": "enter", "who": "ecg", "from": "fade", "at": "start"},
        {"do": "set", "who": "ecg", "prop": "head", "value": 0.2, "at": "start", "dur": 0.9},
        {"do": "set", "who": "ecg", "prop": "color", "value": "#ff4b4b", "at": "died"},
        {"do": "set", "who": "ecg", "prop": "head", "value": 1.0, "at": "died", "dur": 1.3, "ease": "linear"},
        {"do": "set", "who": "ecg", "prop": "amp", "value": 0.04, "at": "died", "dur": 1.3},
        {"do": "enter", "who": "deaths", "from": "fade", "at": "died"},
        {"do": "set", "who": "deaths", "prop": "shown", "value": 7, "at": "died", "dur": 1.2, "ease": "linear"},
        {"do": "flash", "at": "end", "after": -0.7, "strength": 0.45}]})
    B.append({"n": 2, "hl": ["IMMORTAL"], "actions": [
        {"do": "hide", "who": "deaths", "at": "start"},
        {"do": "enter", "who": "clap", "from": "pop", "at": "James", "dur": 0.3},
        {"do": "set", "who": "clap", "prop": "open", "value": 0.0, "at": "James", "after": 0.1, "dur": 0.3, "ease": "snap"},
        {"do": "chip", "text": "JAMES BOND", "color": "blue", "x": 0.5, "y": 0.27, "at": "James", "until": "save"},
        {"do": "chip", "text": "COULDN'T SAVE IT", "color": "red", "x": 0.5, "y": 0.27, "at": "save", "until": "but"},
        {"do": "enter", "who": "xm", "from": "fade", "at": "save", "dur": 0.1},
        {"do": "set", "who": "xm", "prop": "p", "value": 1.0, "at": "save", "dur": 0.35, "ease": "out"},
        {"do": "set", "who": "car", "prop": "cracks", "value": 1.0, "at": "save", "dur": 0.7},
        {"do": "hide", "who": "clap", "at": "but", "dur": 0.3}, {"do": "hide", "who": "xm", "at": "but", "dur": 0.3},
        {"do": "chip", "text": "IMMORTAL", "color": "gold", "x": 0.5, "y": 0.27, "at": "immortal"},
        {"do": "set", "who": "car", "prop": "cracks", "value": 0.0, "at": "immortal", "dur": 0.8},
        {"do": "set", "who": "car", "prop": "glow", "value": 1.0, "at": "immortal", "dur": 0.8},
        {"do": "enter", "who": "gold", "from": "fade", "at": "immortal", "dur": 0.8},
        {"do": "set", "who": "ecg", "prop": "color", "value": "#27d17f", "at": "immortal"},
        {"do": "set", "who": "ecg", "prop": "amp", "value": 1.15, "at": "immortal", "dur": 0.6},
        {"do": "enter", "who": "sp1", "from": "fade", "at": "immortal", "after": 0.3},
        {"do": "enter", "who": "sp2", "from": "fade", "at": "immortal", "after": 0.45},
        {"do": "enter", "who": "sp3", "from": "fade", "at": "immortal", "after": 0.6}]})
    B.append({"n": 3, "hl": ["1913", "LONDON"], "actions": [
        {"do": "exit", "who": "car", "to": "right", "at": "start", "dur": 0.7},
        {"do": "exit", "who": "ecg", "to": "fade", "at": "start", "dur": 0.4},
        {"do": "exit", "who": "gold", "to": "fade", "at": "start", "dur": 0.5}, {"do": "exit", "who": "halo", "to": "fade", "at": "start", "dur": 0.5},
        {"do": "exit", "who": "sp1", "to": "fade", "at": "start", "dur": 0.3}, {"do": "exit", "who": "sp2", "to": "fade", "at": "start", "dur": 0.3},
        {"do": "exit", "who": "sp3", "to": "fade", "at": "start", "dur": 0.3},
        {"do": "enter", "who": "shop", "from": "rise", "at": "started", "dur": 0.6},
        {"do": "enter", "who": "lamp", "from": "fade", "at": "started", "dur": 0.6},
        {"do": "enter", "who": "year", "from": "fade", "at": "1913", "dur": 0.2},
        {"do": "count", "who": "year", "from": 1880, "to": 1913, "at": "1913", "dur": 0.9},
        {"do": "chip", "text": "LONDON", "color": "gray", "x": 0.5, "y": 0.31, "size": 16, "at": "London", "until": "end"},
        {"do": "set", "who": "shop", "prop": "glow", "value": 1.0, "at": "workshop", "dur": 0.7}]})
    B.append({"n": 4, "hl": ["LIONEL", "MARTIN", "ROBERT", "BAMFORD"], "actions": [
        {"do": "enter", "who": "lionel", "from": "left", "at": "Two", "dur": 1.5},
        {"do": "chip", "text": "LIONEL MARTIN", "color": "blue", "attach": {"to": "lionel", "dy": -200}, "size": 17, "at": "Lionel", "until": "end"},
        {"do": "enter", "who": "bamford", "from": "right", "at": "and", "dur": 1.4},
        {"do": "chip", "text": "ROBERT BAMFORD", "color": "blue", "attach": {"to": "bamford", "dy": -200}, "size": 17, "at": "Robert", "until": "end"}]})
    B.append({"n": 5, "hl": ["RACING", "ASTON", "HILL"], "actions": [
        {"do": "exit", "who": "shop", "to": "fade", "at": "start", "dur": 0.5}, {"do": "exit", "who": "lamp", "to": "fade", "at": "start", "dur": 0.5},
        {"do": "exit", "who": "year", "to": "fade", "at": "start", "dur": 0.4},
        {"do": "exit", "who": "lionel", "to": "fade", "at": "start", "dur": 0.4}, {"do": "exit", "who": "bamford", "to": "fade", "at": "start", "dur": 0.4},
        {"do": "enter", "who": "hill", "from": "rise", "at": "start", "after": 0.2, "dur": 0.7},
        {"do": "enter", "who": "vcar", "from": "fade", "at": "Martin", "dur": 0.1},
        {"do": "move", "who": "vcar", "along": "hill", "x": 440, "at": "Martin", "dur": 2.6, "ease": "out"},
        {"do": "chip", "text": "MARTIN", "color": "blue", "attach": {"to": "vcar", "dy": -170}, "size": 17, "at": "loved", "until": "end"},
        {"do": "enter", "who": "sign", "from": "pop", "at": {"word": "aston", "nth": 1}, "dur": 0.4}]})
    B.append({"n": 6, "hl": ["ASTON", "MARTIN"], "actions": [
        {"do": "exit", "who": "hill", "to": "down", "at": "start", "dur": 0.7}, {"do": "exit", "who": "sign", "to": "fade", "at": "start", "dur": 0.4},
        {"do": "move", "who": "vcar", "x": 0.5, "y": "ground", "rot": 0, "at": "start", "dur": 1.0},
        {"do": "enter", "who": "halo", "from": "fade", "at": "named", "dur": 0.9},
        {"do": "enter", "who": "ca", "from": "fade", "at": "named", "dur": 0.2}, {"do": "enter", "who": "cm", "from": "fade", "at": "their", "dur": 0.2},
        {"do": "move", "who": "ca", "x": 0.435, "at": "car", "dur": 0.9}, {"do": "move", "who": "cm", "x": 0.575, "at": "car", "dur": 0.9},
        {"do": "exit", "who": "ca", "to": "fade", "at": "after", "dur": 0.2}, {"do": "exit", "who": "cm", "to": "fade", "at": "after", "dur": 0.2},
        {"do": "enter", "who": "title", "from": "fade", "at": "Aston", "dur": 0.2},
        {"do": "set", "who": "title", "prop": "ls", "value": 11, "at": "Aston", "dur": 1.2, "ease": "out"},
        {"do": "set", "who": "title", "prop": "ul", "value": 1.0, "at": "Aston", "after": 0.8, "dur": 0.7, "ease": "out"},
        {"do": "enter", "who": "sub", "from": "fade", "at": "Martin", "after": 0.6, "dur": 0.3}]})
    return {"cast": cast, "beats": B}
