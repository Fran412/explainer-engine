"""A Tool Theory style scene as a PLAN: how an AI automation tool works."""
BEATS = [
    (1, "You open the tool and type what you want."),
    (2, "Press run, and it builds the whole workflow for you."),
    (3, "Each step runs in order and finishes in seconds."),
]


def plan():
    cast = [
        {"id": "halo", "kind": "halo", "x": 0.5, "y": 0.55, "z": -5, "props": {"color": "#5b3df5", "r": 340, "op": 0.45}},
        {"id": "win", "kind": "browser", "x": 0.5, "y": 0.58, "z": 1, "props": {"w": 640, "h": 340, "url": "automate.example.com", "tab": "Automate"}},
        {"id": "inp", "kind": "input", "x": 0.5, "y": 0.52, "z": 2, "props": {"w": 440, "label": "WHAT DO YOU WANT?", "text": "Email me a summary of new leads", "p": 0, "placeholder": "Describe it..."}},
        {"id": "btn", "kind": "button", "x": 0.5, "y": 0.69, "z": 2, "props": {"text": "Run", "color": "purple", "hl": 0, "press": 0}},
        {"id": "cur", "kind": "cursor", "x": 0.2, "y": 0.8, "z": 9, "props": {"click": 1.0}},
        {"id": "n1", "kind": "node", "x": 0.24, "y": 0.58, "z": 2, "props": {"label": "New lead", "icon": "user", "color": "orange", "status": "idle"}},
        {"id": "n2", "kind": "node", "x": 0.5, "y": 0.58, "z": 2, "props": {"label": "Summarise", "icon": "bulb", "color": "purple", "status": "idle"}},
        {"id": "n3", "kind": "node", "x": 0.76, "y": 0.58, "z": 2, "props": {"label": "Send email", "icon": "mail", "color": "teal", "status": "idle"}},
        {"id": "a1", "kind": "arrow", "x": 0.355, "y": 0.58, "z": 2, "props": {"dx": 62, "dy": 0, "color": "#7d86a3", "p": 0}},
        {"id": "a2", "kind": "arrow", "x": 0.615, "y": 0.58, "z": 2, "props": {"dx": 62, "dy": 0, "color": "#7d86a3", "p": 0}},
        {"id": "toast", "kind": "toast", "x": 0.5, "y": 0.84, "z": 5, "props": {"text": "Workflow complete", "p": 0}},
    ]
    B = [
        {"n": 1, "hl": ["TYPE"], "actions": [
            {"do": "enter", "who": "halo", "from": "fade", "at": "start", "dur": 0.8},
            {"do": "enter", "who": "win", "from": "pop", "at": "start", "dur": 0.6},
            {"do": "enter", "who": "inp", "from": "fade", "at": "start", "after": 0.4, "dur": 0.3},
            {"do": "enter", "who": "cur", "from": "fade", "at": "open", "dur": 0.2},
            {"do": "move", "who": "cur", "x": 0.58, "y": 0.55, "at": "open", "dur": 0.9},
            {"do": "set", "who": "inp", "prop": "p", "value": 1.0, "at": "type", "dur": 1.5, "ease": "linear"}]},
        {"n": 2, "hl": ["RUN", "WORKFLOW"], "actions": [
            {"do": "enter", "who": "btn", "from": "pop", "at": "start", "dur": 0.4},
            {"do": "move", "who": "cur", "x": 0.52, "y": 0.72, "at": "Press", "dur": 0.7},
            {"do": "set", "who": "btn", "prop": "hl", "value": 1.0, "at": "Press", "after": 0.5, "dur": 0.3},
            {"do": "set", "who": "cur", "prop": "click", "value": 0.0, "at": "run"}, {"do": "set", "who": "cur", "prop": "click", "value": 1.0, "at": "run", "dur": 0.35},
            {"do": "set", "who": "btn", "prop": "press", "value": 1.0, "at": "run", "dur": 0.1}, {"do": "set", "who": "btn", "prop": "press", "value": 0.0, "at": "run", "after": 0.12, "dur": 0.15},
            {"do": "exit", "who": "inp", "to": "fade", "at": "builds", "dur": 0.3}, {"do": "exit", "who": "btn", "to": "fade", "at": "builds", "dur": 0.3},
            {"do": "exit", "who": "cur", "to": "fade", "at": "builds", "dur": 0.3},
            {"do": "enter", "who": "n1", "from": "pop", "at": "whole", "dur": 0.4}, {"do": "enter", "who": "n2", "from": "pop", "at": "whole", "after": 0.25, "dur": 0.4},
            {"do": "enter", "who": "n3", "from": "pop", "at": "workflow", "after": 0.2, "dur": 0.4},
            {"do": "enter", "who": "a1", "from": "fade", "at": "whole", "after": 0.3, "dur": 0.1}, {"do": "set", "who": "a1", "prop": "p", "value": 1.0, "at": "whole", "after": 0.3, "dur": 0.4},
            {"do": "enter", "who": "a2", "from": "fade", "at": "workflow", "dur": 0.1}, {"do": "set", "who": "a2", "prop": "p", "value": 1.0, "at": "workflow", "dur": 0.4}]},
        {"n": 3, "hl": ["ORDER", "SECONDS"], "actions": [
            {"do": "set", "who": "n1", "prop": "status", "value": "running", "at": "start"}, {"do": "set", "who": "n1", "prop": "status", "value": "done", "at": "Each", "after": 1.0},
            {"do": "set", "who": "n2", "prop": "status", "value": "running", "at": "Each", "after": 1.0}, {"do": "set", "who": "n2", "prop": "status", "value": "done", "at": "order", "after": 0.2},
            {"do": "set", "who": "n3", "prop": "status", "value": "running", "at": "order", "after": 0.2}, {"do": "set", "who": "n3", "prop": "status", "value": "done", "at": "seconds"},
            {"do": "enter", "who": "toast", "from": "fade", "at": "seconds", "dur": 0.1}, {"do": "set", "who": "toast", "prop": "p", "value": 1.0, "at": "seconds", "dur": 0.4, "ease": "out"}]},
    ]
    return {"world": {"ground": False}, "cast": cast, "beats": B}
