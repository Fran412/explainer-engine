"""Hand-written stage spec: the first 21 seconds of the Aston Martin story (reference look test).
This is exactly the kind of JSON the AI director will emit later."""
import math
from .stage import GROUND, hill_y, sample

G, R, BLUE = "#27d17f", "#ff4b4b", "#3d7bff"


def pop(t, a=0.7, d=0.22):
    return [[t, a], [t + d, 1.0, "back"]]


def on(t_in, t_out=None, fade_in=0.15, fade_out=0.3, start=0.0):
    k = [[t_in, 0], [t_in + fade_in, 1.0]]
    if t_out is not None:
        k += [[t_out, 1.0], [t_out + fade_out, 0]]
    return k


def hill_track(xkeys, t0, t1, step=0.08):
    ts = [t0 + i * step for i in range(int((t1 - t0) / step) + 1)]
    xs = [sample(xkeys, t) for t in ts]
    ys = [hill_y(x) for x in xs]
    rots = [math.degrees(math.atan2(hill_y(x + 6) - hill_y(x - 6), 12)) for x in xs]
    lin = lambda vals: [[t, v, "linear"] for t, v in zip(ts, vals)]
    return lin(xs), lin(ys), lin(rots)


def aston():
    cap = lambda t0, t1, text, hl=(): {"t0": t0, "t1": t1, "text": text, "hl": list(hl)}
    captions = [cap(0.0, 1.0, "THIS CAR COMPANY"), cap(1.0, 2.5, "DIED SEVEN TIMES.", ["DIED", "SEVEN", "TIMES"]),
                cap(2.5, 3.3, "JAMES BOND COULDN'T"), cap(3.3, 4.2, "SAVE IT"), cap(4.2, 5.0, "BUT HE MADE"),
                cap(5.0, 6.6, "IT IMMORTAL.", ["IMMORTAL"]), cap(6.6, 7.5, "IT STARTED IN"), cap(7.5, 8.3, "1913,", ["1913"]),
                cap(8.3, 9.2, "IN A TINY"), cap(9.2, 10.0, "LONDON WORKSHOP.", ["LONDON"]), cap(10.0, 10.8, "TWO MEN:"),
                cap(10.8, 11.7, "LIONEL MARTIN AND", ["LIONEL", "MARTIN"]), cap(11.7, 13.3, "ROBERT BAMFORD.", ["ROBERT", "BAMFORD"]),
                cap(13.3, 14.2, "MARTIN LOVED RACING", ["RACING"]), cap(14.2, 15.0, "UP A HILL"), cap(15.0, 15.8, "CALLED ASTON HILL.", ["ASTON", "HILL"]),
                cap(15.8, 16.7, "SO THEY NAMED"), cap(16.7, 17.5, "THEIR CAR AFTER"), cap(17.5, 18.3, "IT."),
                cap(18.3, 21.0, "ASTON MARTIN.", ["ASTON", "MARTIN"])]

    hx, hy, hr = hill_track([[13.0, -140], [14.9, 440, "linear"], [15.8, 520, "out"]], 13.0, 15.8)
    # leave the hill and settle on flat ground
    hx += [[16.9, 512, "inout"]]
    hy += [[16.9, GROUND, "inout"]]
    hr += [[16.9, 0, "inout"]]
    sy = hill_y(860)

    A = []
    add = A.append
    add({"id": "halo_blue", "kind": "halo", "props": {"x": 512, "y": 372, "r": 330, "color": "#2c4bff", "op": 0.6, "z": -5},
         "keys": {"a": [[0, 0], [0.6, 1], [5.0, 1], [5.8, 0.15], [6.5, 0], [17.0, 0], [18.0, 0.9]]}})
    add({"id": "halo_gold", "kind": "halo", "props": {"x": 512, "y": 372, "r": 300, "color": "#ffb84a", "op": 0.5, "z": -4, "ph": 1.5},
         "keys": {"a": [[5.0, 0], [5.9, 1], [6.3, 1], [6.9, 0]]}})
    add({"id": "ecg", "kind": "ecg", "props": {"x": 0, "y": 246, "x0": 40, "x1": 984, "scroll": 0.5, "z": 1},
         "keys": {"head": [[0, 0.03], [0.9, 0.2, "out"], [1.0, 0.2], [2.5, 1.0, "linear"]],
                  "amp": [[0, 1.0], [1.0, 1.0], [1.8, 0.7, "linear"], [2.5, 0.04, "inout"], [5.0, 0.04], [5.6, 1.15, "out"]],
                  "color": [[0, G], [1.0, R], [5.0, G]], "a": [[0, 1], [6.3, 1], [6.8, 0]]}})
    add({"id": "car", "kind": "car_coupe", "props": {"s": 1.85, "z": 2},
         "keys": {"x": [[0, 512], [6.4, 512], [7.0, 840, "in"]], "y": [[0, GROUND + 10], [0.45, GROUND, "out"]],
                  "a": [[0, 0], [0.4, 1], [6.7, 1], [7.1, 0]], "cracks": [[3.4, 0], [4.1, 1, "out"], [5.2, 1], [6.0, 0]],
                  "glow": [[5.0, 0], [5.8, 1, "out"]]}})
    add({"id": "deaths", "kind": "deaths", "props": {"x": 512, "y": 150, "n": 7, "z": 3},
         "keys": {"shown": [[1.1, 0], [2.3, 7, "linear"]], "a": [[1.0, 0], [1.15, 1], [2.4, 1], [2.7, 0]]}})
    add({"id": "flash", "kind": "flash", "props": {"z": 20},
         "keys": {"a": [[2.2, 0], [2.26, 0.5, "out"], [2.75, 0, "out"]]}})
    add({"id": "clapper", "kind": "clapper", "props": {"x": 226, "y": 262, "rot": -6, "s": 1.25, "z": 3},
         "keys": {"a": [[2.7, 0], [2.78, 1], [4.7, 1], [5.1, 0]], "open": [[2.7, 1.0], [3.0, 0.0, "snap"]]}})
    add({"id": "xmark", "kind": "xmark", "props": {"x": 226, "y": 262, "s": 1.3, "z": 4},
         "keys": {"p": [[3.5, 0], [3.85, 1, "out"]], "a": [[3.5, 0], [3.51, 1], [4.7, 1], [5.1, 0]]}})
    add({"id": "chip_jb", "kind": "chip", "props": {"x": 512, "y": 150, "text": "JAMES BOND", "color": "blue", "size": 21, "z": 3},
         "keys": {"a": on(2.75, 3.35, 0.12, 0.1), "s": pop(2.75)}})
    add({"id": "chip_cs", "kind": "chip", "props": {"x": 512, "y": 150, "text": "COULDN'T SAVE IT", "color": "red", "size": 21, "z": 3},
         "keys": {"a": on(3.45, 4.8, 0.1, 0.25), "s": pop(3.45)}})
    add({"id": "chip_imm", "kind": "chip", "props": {"x": 512, "y": 150, "text": "IMMORTAL", "color": "gold", "size": 21, "z": 3},
         "keys": {"a": on(5.1, 6.3, 0.12, 0.25), "s": pop(5.1)}})
    for i, (sx, sy_, ph) in enumerate([(350, 335, 0), (672, 345, 2), (440, 282, 4), (604, 292, 1)]):
        add({"id": f"sp{i}", "kind": "sparkle", "props": {"x": sx, "y": sy_, "size": 24 - 2 * i, "ph": ph, "z": 4},
             "keys": {"a": on(5.4 + i * 0.12, 6.3, 0.25, 0.3)}})
    # ---- 1913, the workshop
    add({"id": "workshop", "kind": "workshop", "props": {"x": 512, "s": 1.12, "z": 1},
         "keys": {"a": on(6.7, 13.0, 0.5, 0.45), "y": [[6.7, GROUND + 24], [7.2, GROUND, "out"], [13.0, GROUND], [13.45, GROUND + 24, "in"]],
                  "glow": [[6.7, 0.15], [9.0, 0.15], [9.7, 1.0, "out"]]}})
    add({"id": "lamp", "kind": "lamp", "props": {"x": 905, "y": GROUND, "s": 1.12, "z": 1}, "keys": {"a": on(6.9, 13.0, 0.5, 0.45)}})
    add({"id": "year", "kind": "number", "props": {"x": 512, "y": 132, "size": 62, "color": "blue", "z": 3},
         "keys": {"value": [[7.2, 1880], [8.2, 1913, "out"]], "a": on(7.2, 13.0, 0.2, 0.4)}})
    add({"id": "chip_london", "kind": "chip", "props": {"x": 512, "y": 176, "text": "LONDON", "color": "gray", "size": 16, "z": 3},
         "keys": {"a": on(9.2, 13.0, 0.2, 0.4), "s": pop(9.2)}})
    add({"id": "lionel", "kind": "person", "props": {"y": GROUND, "s": 1.3, "coat": "#2b5cff", "hat": "cap", "z": 2},
         "keys": {"x": [[10.0, -90], [11.4, 258, "out"]], "a": on(10.0, 13.0, 0.05, 0.4)}})
    add({"id": "bamford", "kind": "person", "props": {"y": GROUND, "s": 1.3, "coat": "#7a5538", "hat": "bowler", "flip": -1, "z": 2},
         "keys": {"x": [[10.9, 1120], [12.2, 766, "out"]], "a": on(10.9, 13.0, 0.05, 0.4)}})
    add({"id": "chip_lionel", "kind": "chip", "props": {"text": "LIONEL MARTIN", "color": "blue", "size": 17, "z": 4},
         "attach": {"to": "lionel", "dx": 0, "dy": -200}, "keys": {"a": on(11.1, 13.0, 0.15, 0.4), "s": pop(11.1)}})
    add({"id": "chip_robert", "kind": "chip", "props": {"text": "ROBERT BAMFORD", "color": "blue", "size": 17, "z": 4},
         "attach": {"to": "bamford", "dx": 0, "dy": -200}, "keys": {"a": on(12.1, 13.0, 0.15, 0.4), "s": pop(12.1)}})
    # ---- the hill
    add({"id": "hill", "kind": "hill", "props": {"x": 0, "z": 0},
         "keys": {"a": [[13.0, 0], [13.7, 1], [15.9, 1], [16.7, 0]], "y": [[13.0, 70], [13.7, 0, "out"], [15.9, 0], [16.7, 90, "in"]]}})
    add({"id": "sign", "kind": "signboard", "props": {"x": 860, "y": sy, "text": "ASTON HILL", "z": 1},
         "keys": {"a": [[15.0, 0], [15.05, 1], [15.9, 1], [16.5, 0]], "s": [[15.0, 0.5], [15.45, 1.0, "back"]]}})
    add({"id": "vcar", "kind": "car_vintage", "props": {"s": 1.2, "z": 3},
         "keys": {"x": hx, "y": hy, "rot": hr, "a": [[12.9, 0], [13.0, 1]]}})
    add({"id": "chip_martin", "kind": "chip", "props": {"text": "MARTIN", "color": "blue", "size": 17, "z": 4},
         "attach": {"to": "vcar", "dx": 0, "dy": -170}, "keys": {"a": on(13.9, 15.7, 0.2, 0.25), "s": pop(13.9)}})
    # ---- the name
    add({"id": "chip_aston", "kind": "chip", "props": {"text": "ASTON", "color": "cream", "size": 20, "z": 5},
         "keys": {"x": [[16.0, 250], [17.5, 446, "inout"]], "y": [[16.0, 262], [17.5, 262]], "a": on(16.0, 17.55, 0.2, 0.2),
                  "s": [[16.0, 0.8], [16.3, 1.0, "back"], [17.5, 1.0], [17.75, 0.7, "in"]]}})
    add({"id": "chip_mart", "kind": "chip", "props": {"text": "MARTIN", "color": "blue", "size": 20, "z": 5},
         "keys": {"x": [[16.5, 780], [17.5, 590, "inout"]], "y": [[16.5, 262], [17.5, 262]], "a": on(16.5, 17.55, 0.2, 0.2),
                  "s": [[16.5, 0.8], [16.8, 1.0, "back"], [17.5, 1.0], [17.75, 0.7, "in"]]}})
    add({"id": "title", "kind": "title", "props": {"x": 512, "y": 214, "text": "ASTON MARTIN", "size": 64, "z": 5},
         "keys": {"ls": [[17.9, 28], [19.2, 11, "out"]], "a": on(17.9, None, 0.2), "ul": [[18.7, 0], [19.4, 1.0, "out"]],
                  "s": [[17.85, 0.92], [18.4, 1.0, "out"]]}})
    add({"id": "sub", "kind": "text", "props": {"x": 512, "y": 262, "text": "NAMED AFTER A HILL", "size": 15, "ls": 5, "z": 5},
         "keys": {"a": on(19.2, None, 0.3)}})
    return {"duration": 21.0, "captions": captions, "actors": A}
