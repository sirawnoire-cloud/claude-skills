"""Measures game effects from pictures the game took of itself. Never judges beauty: it draws the sheets for that.

SHOTS.json: {"grounds": ["#3a4032", ...], "shots": [{
  "id": "twin_fang", "group": "thief", "kind": "hit|area|self|plain|foe|other",
  "turn": 90, "ahead": [1, 0],          which way the blow goes on the screen (x right, y down)
  "sheet": "twin_fang@90.png",          beside the json; four bands, one under the other, each `rows` x `cols` square cells, one cell a moment:
                                        the scene | the same without its effects | the struck one alone on #00ff00 | the striker alone on #00ff00
  "cell": 200, "cols": 16, "rows": 3, "times": [0, 33, ...] ms, "contact": 130 or null, "ranged": false }]}
Plain attacks: group "plain.<weapon>". One shot a direction; four directions for a blow."""
import argparse, json, os, re, sys, traceback
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BLOWS = ("hit", "area", "plain", "foe")
WAY = {90: "right", 270: "left", 0: "toward the camera", 180: "away from the camera"}
FAILS = {"nothing", "behind"}
WORDS = {
    "nothing": "nothing to be seen",
    "behind": "the effect is on the wrong side, behind the one who strikes",
    "misses": "the effect does not touch the one who is hit",
    "timing": "the picture is not strongest at the hit",
    "one side": "nearly vanishes when struck in one direction (often the striker's own body covers it)",
    "hides": "the one who is hit cannot be seen",
    "crowded": "many small pieces and no main shape",
    "white": "almost all white: no colour, no volume",
    "ground": "hard to see on this ground",
    "lingers": "stays too long",
    "cut off": "gone from one picture to the next",
    "no reaction": "the one who is hit does not react",
    "flicker": "large fast flashes, more than three a second",
    "alike": "two skills look the same",
    "too loud": "the plain attack is louder than the skills",
}


def cells(im, s, band):
    c, k, r = s["cell"], s["cols"], s["rows"]
    top = band * r * c
    return [im[top + (i // k) * c: top + (i // k + 1) * c, (i % k) * c: (i % k + 1) * c] for i in range(len(s["times"]))]


def solo(x):
    return ~((x[..., 1] > 0.9) & (x[..., 0] < 0.15) & (x[..., 2] < 0.15))


def pieces(m):
    """Sizes of the connected pieces of a mask, largest first."""
    m = m[: m.shape[0] // 2 * 2, : m.shape[1] // 2 * 2]
    m = m[::2, ::2] | m[1::2, ::2] | m[::2, 1::2] | m[1::2, 1::2]
    lab = np.where(m, np.arange(1, m.size + 1).reshape(m.shape), 0)
    while True:
        p = np.pad(lab, 1)
        n = np.max([p[1:-1, 1:-1], p[2:, 1:-1], p[:-2, 1:-1], p[1:-1, 2:], p[1:-1, :-2]], 0) * m
        if (n == lab).all():
            break
        lab = n
    return np.sort(np.unique(lab[m], return_counts=True)[1])[::-1] if m.any() else np.array([0])


def measure(s, folder, grounds):
    path = os.path.join(folder, s["sheet"])
    im = np.asarray(Image.open(path).convert("RGB"), np.float32) / 255
    want = (s["rows"] * s["cell"] * 4, s["cols"] * s["cell"])
    if im.shape[0] < want[0] or im.shape[1] < want[1]:
        raise RuntimeError(f"{s['sheet']} is {im.shape[1]} x {im.shape[0]}, it should be {want[1]} x {want[0]}")
    on, off, hurt, by = (np.stack(cells(im, s, b)) for b in range(4))
    t = np.array(s["times"], float)
    mask = np.abs(on - off).max(3) > 0.07
    H, S = solo(hurt), solo(by)
    body = max(float(np.median(S.sum((1, 2)))), float(np.median(H.sum((1, 2)))), 1)
    area = mask.sum((1, 2)) / body  # 1 = as large as a figure
    c, kind, got = s.get("contact"), s["kind"], []
    add = lambda k, x: got.append((k, x))
    live = area * (t >= 0) if (t >= 0).any() else area  # before 0 he is still casting
    top = float(live.max())
    pk = int(live.argmax())
    m = {"area": top, "peak": float(t[pk]), "mask": mask, "on": on, "pk": pk, "t": t, "c": c, "area_t": area, "who": H | S}
    if top < (0.06 if kind in ("hit", "area", "self") else 0.012):
        add("nothing", f"the most there is to see is {top:.0%} of a figure")
        return m, got
    px = on[pk][mask[pk]]
    m["colour"] = px.mean(0)
    gone = np.abs(on[pk] - off[pk]).sum() / body
    m["loud"] = float(gone)
    if kind in BLOWS and c is not None:
        hit = (t >= c - 25) & (t <= c + 170)
        if hit.any():
            best = float(area[hit].max())
            if best < (0.15 if s.get("ranged") else 0.35) * top:
                add("timing", f"strongest at {t[pk]:.0f} ms, the hit is at {c:.0f} ms")
            near = H[hit].any(0)
            grown = np.zeros_like(near)
            r = max(2, s["cell"] // 40)
            for dy in range(-r, r + 1, r):
                for dx in range(-r, r + 1, r):
                    grown |= np.roll(np.roll(near, dy, 0), dx, 1)
            if near.any() and best >= 0.012 and not (mask[hit] & grown).any():
                add("misses", f"striking {WAY.get(s['turn'], s['turn'])}: nothing of it touches the target at the hit")
        if kind in ("hit", "plain") and not s.get("ranged") and abs(s["ahead"][0]) > 0.5:  # up and down the figures cover each other
            back = share = 0
            for i in np.where((t >= c - 60) & (t <= c + 200))[0]:
                xs, sx = np.where(mask[i])[1], np.where(S[i])[1]
                if len(xs) and len(sx):
                    d = (xs - np.median(sx)) * np.sign(s["ahead"][0])
                    back += (d < -0.06 * s["cell"]).sum()
                    share += len(xs)
            if share and back / share > 0.5:
                add("behind", f"striking {WAY.get(s['turn'], s['turn'])}: {back / share:.0%} of it is behind the striker's back")
        after = (t > c) & (t <= c + 260)
        before = np.where(t <= c)[0]
        if after.any() and len(before) and H[before[-1]].any():
            a = hurt[before[-1]]
            moved = max(float((np.abs(x - a).max(2) > 0.12).sum()) for x in hurt[after]) / max(1, H[before[-1]].sum())
            if moved < 0.04:
                add("no reaction", f"it changes by {moved:.0%} in the quarter second after the hit")
        late = t > c + 900
        if late.any() and kind != "foe" and area[late].min() > max(0.25, 0.3 * top):
            add("lingers", f"0.9 s after the hit there is still {area[late].min() / top:.0%} of it")
    if kind in BLOWS:
        cov = np.array([(mask[i] & H[i]).sum() / max(1, H[i].sum()) for i in range(len(t))])
        run = best = 0.0
        for i in range(1, len(t)):
            run = run + t[i] - t[i - 1] if cov[i] > 0.8 else 0
            best = max(best, run)
        if best > 280:
            add("hides", f"covered for {best:.0f} ms, striking {WAY.get(s['turn'], s['turn'])}")
    p = pieces(mask[pk])
    big = p[p >= 2]
    if len(big) >= 30 and p[0] < 0.22 * p.sum():
        add("crowded", f"{len(big)} pieces at the strongest moment, the largest is {p[0] / p.sum():.0%} of it")
    white = float((px.min(1) > 0.82).mean())
    m["white"] = white
    if white > 0.62:
        add("white", f"{white:.0%} of it is white at the strongest moment")
    for g in grounds:
        seen = float((np.abs(px - g).max(1) > 0.22).mean())
        if seen < 0.4:
            add("ground", f"on #{''.join(f'{round(v * 255):02x}' for v in g)} only {seen:.0%} of it stands out")
    for i in range(1, len(t)):
        if t[i] < max(0, c or 0):
            continue
        if area[i - 1] > max(0.5 * top, 0.35) and area[i] < 0.04 * top:
            add("cut off", f"at {t[i]:.0f} ms from {area[i - 1] / top:.0%} to {area[i] / top:.0%}")
            break
    lum = on @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    flips, last = [], 0
    for i in range(1, len(t)):
        d = lum[i] - lum[i - 1]
        for sign in (1, -1):
            if (sign * d > 0.1).mean() > 0.25 and last != sign:
                flips.append(t[i])
                last = sign
    if any(sum(1 for y in flips if x <= y < x + 1000) > 6 for x in flips):
        add("flicker", "over a quarter of the picture; dangerous for some people")
    return m, got


def sign(m):
    """The shape of the strongest moments on a small field, and its colour."""
    i = m["pk"]
    x = m["mask"][max(0, i - 1): i + 2].any(0)
    ys, xs = np.where(x)
    cy, cx, r = (ys.min() + ys.max()) / 2, (xs.min() + xs.max()) / 2, max(np.ptp(ys), np.ptp(xs), 1) / 2 + 1
    yy, xx = (np.linspace(v - r, v + r, 48).round().astype(int) for v in (cy, cx))
    ok = (yy[:, None] >= 0) & (yy[:, None] < x.shape[0]) & (xx[None] >= 0) & (xx[None] < x.shape[1])
    return x[np.clip(yy, 0, x.shape[0] - 1)][:, np.clip(xx, 0, x.shape[1] - 1)] & ok


def one(job):
    """One effect from all its sides: its faults, what is worth knowing about it, and its strip of pictures."""
    mine, folder, grounds = job
    mine = sorted(mine, key=lambda s: (s["turn"] != 90, s["turn"]))
    got, faults = {}, []
    for s in mine:
        got[s["turn"]], f = measure(s, folder, grounds)
        faults += [x for x in f if s is mine[0] or x[0] in ("nothing", "behind", "misses", "hides", "timing")]
    s0, m0 = mine[0], got[mine[0]["turn"]]
    if len(got) > 1:
        hi, lo = max(got, key=lambda q: got[q]["area"]), min(got, key=lambda q: got[q]["area"])
        if got[lo]["area"] < 0.2 * got[hi]["area"]:
            faults.append(("one side", f"striking {WAY.get(lo, lo)} it is {got[lo]['area'] / got[hi]['area']:.0%} of what it is striking {WAY.get(hi, hi)}"))
    about = {"group": s0["group"], "kind": s0["kind"], "area": round(m0["area"], 2), "loud": round(m0.get("loud", 0), 2), "white": round(m0.get("white", 0), 2), "peak_ms": m0["peak"], "contact_ms": m0["c"],
             "sign": sign(m0) if "colour" in m0 else None, "colour": m0.get("colour")}
    # the strip: eight moments of the first direction, then the strongest one of the others; all cut to what there is to see
    t, live = m0["t"], np.where(m0["area_t"] > 0.02)[0]
    x0, x1 = (live[0], live[-1]) if len(live) else (0, len(t) - 1)
    want = sorted({int(round(v)) for v in np.linspace(x0, min(x1, x0 + 28), 8)} | {m0["pk"]})
    while len(want) > 8:
        gap = [want[j + 1] - want[j - 1] if want[j] != m0["pk"] else 999 for j in range(1, len(want) - 1)]
        del want[1 + int(np.argmin(gap))]
    pics = [(f"{t[j]:.0f} ms", m0, j) for j in want] + [(WAY.get(q, str(q)), got[q], got[q]["pk"]) for q in got if q != s0["turn"]]
    use = np.any([m["mask"][j] | m["who"][j] for _, m, j in pics], 0)
    n = use.shape[0]
    far = max(abs(v - n / 2) for ax in (0, 1) for v in np.where(use.any(ax))[0][[0, -1]]) if use.any() else n / 2
    e = int(min(n / 2, max(far + 4, n * 0.2)))
    cut = slice(n // 2 - e, n // 2 + e)
    return faults, about, [(note, np.asarray(Image.fromarray((m["on"][j][cut, cut] * 255).round().astype(np.uint8)).resize((n, n), Image.LANCZOS))) for note, m, j in pics]


def main():
    ap = argparse.ArgumentParser(prog="fx.sh")
    ap.add_argument("shots")
    ap.add_argument("--out", default="")
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    folder = os.path.dirname(os.path.abspath(a.shots))
    out = os.path.abspath(a.out or os.path.join(folder, "check"))
    os.makedirs(out, exist_ok=True)
    data = json.load(open(a.shots))
    grounds = [np.array([int(g.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32) for g in data.get("grounds", ["#3a4032", "#8fa862"])]
    shots = [s for s in data["shots"] if re.search(a.only or ".", s["id"])]
    if not shots:
        raise RuntimeError("no shots to look at")
    faults, info, strips = {}, {}, {}

    def fault(k, i, text):
        L = faults.setdefault(k, [])
        if (i, text) not in L:
            L.append((i, text))

    ids = list(dict.fromkeys(s["id"] for s in shots))
    work = [([s for s in shots if s["id"] == i], folder, grounds) for i in ids]
    if len(work) > 4:
        with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
            done = list(pool.map(one, work))
    else:
        done = [one(w) for w in work]
    for i, (f, about, cs) in zip(ids, done):
        for k, x in f:
            fault(k, i, x)
        info[i] = about
        strips.setdefault(about["group"], []).append((i, cs))

    # beside each other
    skills = [i for i, v in info.items() if v["kind"] in ("hit", "area", "self") and v["sign"] is not None]
    for n, x in enumerate(skills):
        for y in skills[n + 1:]:
            p, q = info[x]["sign"], info[y]["sign"]
            same = (p & q).sum() / max(1, (p | q).sum())
            if same > 0.62 and np.abs(info[x]["colour"] - info[y]["colour"]).max() < 0.13:
                fault("alike", x, f"and {y}: shape {same:.0%} the same, same colour")
    blows = [v["loud"] for v in info.values() if v["kind"] in ("hit", "area")]
    if len(blows) >= 3:
        for i, v in info.items():
            if v["kind"] == "plain" and v["loud"] > np.median(blows):
                fault("too loud", i, f"{v['loud'] / np.median(blows):.1f} times the middle one of the skills")

    font = ImageFont.load_default(size=15)
    files = []
    bad = {i: [k for k in faults if any(x[0] == i for x in faults[k])] for i in info}
    for old in os.listdir(out):
        if old.startswith("fx-") and old.endswith(".png"):
            os.remove(os.path.join(out, old))
    for g, rows in strips.items():
        for part in range(0, len(rows), 8):  # no sheet so tall that it is shrunk when somebody opens it
            some = rows[part:part + 8]
            c = some[0][1][0][1].shape[0]
            im = Image.new("RGB", (max(len(r[1]) for r in some) * (c + 4), len(some) * (c + 28)), (24, 24, 24))
            d = ImageDraw.Draw(im)
            for y, (i, cs) in enumerate(some):
                top = y * (c + 28)
                d.text((6, top + 5), f"{part + y + 1}. {i}" + (f"   ->  {', '.join(bad[i])}" if bad[i] else ""), (255, 170, 90) if bad[i] else (230, 230, 230), font=font)
                for x, (note, p) in enumerate(cs):
                    im.paste(Image.fromarray(p), (x * (c + 4), top + 26))
                    d.text((x * (c + 4) + 5, top + 28), note, (255, 255, 255), font=font)
            name = f"fx-{re.sub(r'[^A-Za-z0-9_-]+', '_', g)}{f'-{part // 8 + 1}' if len(rows) > 8 else ''}.png"
            im.save(os.path.join(out, name))
            files.append(name)

    json.dump({"effects": {i: {k: v for k, v in x.items() if k not in ("sign", "colour")} | {"faults": bad[i]} for i, x in info.items()}, "faults": {k: [f"{i}: {x}" for i, x in v] for k, v in faults.items()}, "sheets": files},
              open(os.path.join(out, "report.json"), "w"), indent=1, default=float)
    print(f"\nCHECKED {len(info)} effects in {len(shots)} shots; {sum(1 for v in bad.values() if not v)} without a remark")
    for k in sorted(WORDS, key=lambda k: (k not in FAILS)):
        L = faults.get(k)
        if L:
            ids = list(dict.fromkeys(i for i, _ in L))
            print(f"{'FAIL' if k in FAILS else 'WARN'}  {k}: {WORDS[k]}, {len(ids)}: " + "; ".join(f"{i} ({x})" for i, x in L[:6]) + (f"; and {len(L) - 6} more in report.json" if len(L) > 6 else ""))
    print("ok    " + (", ".join(k for k in WORDS if k not in faults) or "-"))
    print("LOOK AT (beauty is not measured; ask of each row: can its name be guessed?):")
    for f in files:
        print("  " + os.path.join(out, f))
    return 1 if any(k in FAILS for k in faults) else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit:
        raise
    except Exception as e:
        traceback.print_exc()
        print(f"CHECK COULD NOT RUN: {e}")
        sys.exit(2)
