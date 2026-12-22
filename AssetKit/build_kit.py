"""Eskinita asset kit, step 2: the shanties, built from scratch as low-poly geometry on one shared atlas.

    pip install bpy numpy pillow      (or run inside Blender 4.2+)
    python build_atlas.py [--plain | --realvision]
    python build_kit.py OUT_DIR [--plain | --realvision]

The houses of the ESKHalo set, and every other one in the clusters, come from varied.py.
Each asset is a folder with three meshes (LOD0, LOD1, LOD2) named the way CS2's importer reads them (Name_WxD_LODn.fbx)
and the shared textures. Fronts face -Y in Blender, which is the front of the lot in the game. Same seed, same asset.
"""
import json, math, os, random, shutil, sys
import bpy
from varied import varied

HERE = os.path.dirname(os.path.abspath(__file__))
LOCAL = "--realvision" in sys.argv
ATLAS = f"{HERE}/atlas_local" if LOCAL else f"{HERE}/atlas"
A = json.load(open(f"{ATLAS}/atlas.json"))
LOT, FLOOR = 8.0, 2.35

# name: (lot width, lot depth in 8 m cells, most floors, stores on the front, seed)
HOMES = {
    "ESKKubo01": (1, 1, 1, 0, 11), "ESKBarong01": (1, 1, 2, 0, 21), "ESKBarong02": (1, 1, 2, 0, 27), "ESKPatong01": (1, 1, 3, 0, 31), "ESKPatong02": (1, 1, 3, 0, 38),
    "ESKTindahan01": (1, 1, 2, 1, 41), "ESKTindahan02": (1, 1, 3, 1, 46), "ESKHilera01": (2, 1, 2, 0, 51), "ESKHilera02": (2, 1, 3, 0, 57), "ESKHilera03": (2, 1, 3, 2, 63),
    "ESKLooban01": (1, 2, 2, 0, 71), "ESKLooban02": (1, 2, 3, 0, 75), "ESKLooban03": (1, 3, 3, 0, 79), "ESKKumpol01": (2, 2, 3, 0, 81), "ESKKumpol02": (2, 2, 4, 1, 87),
    "ESKPurok01": (2, 3, 3, 1, 91), "ESKPurok02": (2, 3, 3, 0, 97), "ESKPurok03": (3, 3, 3, 1, 103), "ESKPurok04": (3, 3, 3, 0, 109), "ESKPurok05": (4, 3, 3, 1, 113), "ESKPurok06": (4, 3, 3, 0, 127),
}
# Small houses, laid out by hand to stay very light. Lot in cells, then dwellings (x, y, width, depth, floors, seed[, "store"]) in metres
# from the lot's centre (the front is -y), then extras.
SMALL = {
    # One floor
    "ESKKubo02": (1, 1, [(0, .35, 7.0, 6.6, 1, 301)], [("porch", -2.6, 2.6, -2.95, .95)]),
    "ESKKubo03": (1, 1, [(-1.3, 0, 4.8, 7.4, 1, 306), (2.5, 1.2, 2.5, 4.8, 1, 307)], [("fence", 1.2, 3.8, -3.7), ("bike", 2.4, -2.5, 1.9)]),
    "ESKKubo04": (1, 1, [(0, .5, 6.4, 5.8, 1, 313)], [("stilts", 1.0), ("steps", -.45, .45, -2.4, 1.0)]),
    "ESKKubo05": (1, 1, [(0, -1.7, 7.3, 3.9, 1, 319), (-.6, 2.1, 5.8, 3.4, 1, 322)], []),
    "ESKKubo06": (1, 1, [(1.2, .1, 5.0, 7.2, 1, 327), (-2.55, 1.9, 2.3, 3.6, 1, 331)], [("porch", -3.7, -1.4, .1, 1.7), ("bike", -2.6, -2.3, 1.2)]),
    "ESKKubo07": (1, 1, [(0, .1, 7.4, 7.0, 1, 338)], []),
    "ESKTindahan03": (1, 1, [(0, .1, 6.6, 7.0, 1, 343, "store")], []),
    "ESKHilera04": (2, 1, [(-5.3, 0, 5.0, 7.3, 1, 351), (0, .1, 5.4, 7.1, 1, 356), (5.4, 0, 5.0, 7.3, 1, 359)], []),
    "ESKLooban04": (1, 2, [(0, -4.9, 7.2, 5.6, 1, 363), (-.6, .4, 6.0, 4.6, 1, 368), (.3, 5.3, 7.0, 4.8, 1, 371)], []),
    "ESKBakuran01": (1, 1, [(.4, 1.1, 6.6, 5.4, 1, 375)], [("wall", -3.9, 1.7, -3.75, 1.9), ("bike", -1.6, -2.6, .25)]),
    # Two floors
    "ESKBakuran02": (1, 1, [(0, 1.3, 7.2, 5.0, 2, 379)], [("wall", -1.6, 3.9, -3.75, 1.9), ("bike", 1.4, -2.5, 2.9)]),
    "ESKBarong03": (1, 1, [(.55, .1, 6.2, 7.1, 2, 401)], [("stairs", -2.75, -2.9, 1.4)]),
    "ESKBarong04": (1, 1, [(0, 1.7, 7.2, 4.2, 2, 407)], [("deck", -3.6, 3.6, -3.7, -.35)]),
    "ESKBarong05": (1, 1, [(-1.9, 0, 3.6, 7.2, 2, 411), (1.95, .1, 3.7, 7.1, 2, 417)], []),
    "ESKBarong06": (1, 1, [(0, .4, 7.0, 6.4, 2, 421)], [("porch", -3.2, 3.2, -2.8, 1.0)]),
    "ESKBarong07": (1, 1, [(-1.2, .1, 5.0, 7.2, 2, 427), (2.6, 1.0, 2.4, 5.2, 1, 431)], []),
    "ESKBarong08": (1, 1, [(0, .1, 7.3, 7.0, 2, 437)], []),
    "ESKTindahan04": (1, 1, [(0, .15, 6.8, 6.9, 2, 443, "store")], []),
    "ESKHilera05": (2, 1, [(-5.3, .1, 5.0, 7.0, 2, 451), (.1, .1, 5.4, 7.1, 2, 455), (5.4, .2, 4.9, 6.9, 2, 459)], []),
    "ESKHilera06": (2, 1, [(-4.6, .1, 6.4, 7.1, 2, 463), (1.0, .3, 4.4, 6.8, 1, 467), (5.6, .1, 4.5, 7.1, 2, 471)], []),
    "ESKLooban05": (1, 2, [(0, -4.7, 7.1, 6.0, 2, 475), (.4, .8, 6.2, 4.6, 1, 479), (-.2, 5.5, 7.0, 4.5, 2, 483)], []),
}
# Infill shacks: metres, floors, seed
INFILL = {"ESKSiksik01": (3.2, 4.0, 1, 201), "ESKSiksik02": (4.2, 5.0, 2, 205), "ESKSiksik03": (3.0, 6.0, 1, 209), "ESKSiksik04": (2.4, 2.8, 1, 213), "ESKSiksik05": (5.0, 6.0, 2, 218)}

HEIGHTS = [1, 2, 2, 2, 3, 3, 3, 4, 4]   # floors, in the mix of a cluster

ROOFS = ["iron_grey"] * 5 + ["iron_old"] * 5 + ["iron_rust"] * 3 + ["iron_red"] * 4 + ["iron_maroon"] * 2 + ["iron_teal"] * 2 + ["iron_blue", "iron_cream", "iron_cream"]
WALLS = {"iron": ["iron_grey", "iron_old", "iron_rust", "iron_teal", "iron_blue"], "wood": ["ply1", "ply2", "ply3", "planks"], "solid": ["block", "concrete"]}
WINDOWS = ["win1", "win2", "win3", "win4", "win5", "win6", "win7", "winac"]
DOORS = ["door1", "door2", "door3", "door4"]
ADS = ["ad_wide1", "ad_wide2", "ad_wide3", "ad_wide4", "ad_wide5", "ad_wide6"]


class Mesh:
    def __init__(self): self.v, self.f, self.uv = [], [], []

    def quad(self, a, b, c, d, uv):
        """Counter-clockwise from outside: bottom left, bottom right, top right, top left."""
        i = len(self.v); self.v += [a, b, c, d]; self.f.append((i, i + 1, i + 2, i + 3)); self.uv += uv

    def tri(self, a, b, c, uv):
        i = len(self.v); self.v += [a, b, c]; self.f.append((i, i + 1, i + 2)); self.uv += uv

    @property
    def tris(self): return sum(len(f) - 2 for f in self.f)


def rect(name, w=None, h=None, r=None):
    """UVs of a w x h metre cut of a material (all of it when no size is given)."""
    a = A[name]
    if w is None: u0, v0, u1, v1 = a["u0"], a["v0"], a["u1"], a["v1"]
    else:
        fw, fh = min(1, w / a["w"]), min(1, h / a["h"])
        ou, ov = r.random() * (1 - fw), r.random() * (1 - fh)
        du, dv = a["u1"] - a["u0"], a["v1"] - a["v0"]
        u0, v0 = a["u0"] + ou * du, a["v0"] + ov * dv
        u1, v1 = u0 + fw * du, v0 + fh * dv
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


class Side:
    """One wall of a shack: a plane with metres along it (x) and up (z)."""
    def __init__(self, o, u, length): self.o, self.u, self.len = o, u, length; self.n = (u[1], -u[0])

    def at(self, x, z, out=0.0): return (self.o[0] + self.u[0] * x + self.n[0] * out, self.o[1] + self.u[1] * x + self.n[1] * out, z)

    def panel(self, m, x0, x1, z0, z1, uv, out=0.0, lean=0.0):
        m.quad(self.at(x0, z0, out), self.at(x1, z0, out), self.at(x1, z1, out + lean), self.at(x0, z1, out + lean), uv)


def box(m, side, x0, x1, z0, z1, depth, uv_front, trim, r):
    """A shallow box on a wall: aircon, balcony front."""
    side.panel(m, x0, x1, z0, z1, uv_front, depth)
    t = rect(trim, depth, .3, r)
    m.quad(side.at(x0, z0, 0), side.at(x0, z0, depth), side.at(x0, z1, depth), side.at(x0, z1, 0), t)
    m.quad(side.at(x1, z0, depth), side.at(x1, z0, 0), side.at(x1, z1, 0), side.at(x1, z1, depth), t)
    m.quad(side.at(x0, z1, depth), side.at(x1, z1, depth), side.at(x1, z1, 0), side.at(x0, z1, 0), t)


def cylinder(m, c, radius, z0, z1, mat, r, n=8, top=True):
    uv = rect(mat)
    p = [(c[0] + radius * math.cos(2 * math.pi * k / n), c[1] + radius * math.sin(2 * math.pi * k / n)) for k in range(n)]
    for k in range(n):
        a, b = p[k], p[(k + 1) % n]
        m.quad((*a, z0), (*b, z0), (*b, z1), (*a, z1), uv)
    if top:
        for k in range(1, n - 1): m.tri((*p[0], z1), (*p[k], z1), (*p[k + 1], z1), uv[:3])


def shack(m, lod, cx, cy, w, d, angle, floors, r, front=True, store=False, lane=False, clutter=1.0):
    """One dwelling. The random stream does not depend on the LOD, so all three look like the same house."""
    seeds = [r.random() for _ in range(8)]
    roof_mat = ROOFS[int(seeds[0] * len(ROOFS))]; gable = seeds[1] < .38 and min(w, d) > 2.6
    solid = seeds[2] < (.6 if floors > 1 else .25)
    rng = random.Random(seeds[3]); extra = random.Random(seeds[4])
    ca, sa = math.cos(angle), math.sin(angle)
    pt = lambda x, y: (cx + x * ca - y * sa, cy + x * sa + y * ca)
    jut = 0.0
    for fl in range(floors):
        z0, z1 = fl * FLOOR, (fl + 1) * FLOOR
        if fl: jut = min(.35, jut + rng.uniform(.08, .28))
        hw, y0, y1 = w / 2, -d / 2 - (jut if front else 0), d / 2
        c = [pt(-hw, y0), pt(hw, y0), pt(hw, y1), pt(-hw, y1)]
        main = rng.choice(WALLS["solid"] if solid and fl == 0 else WALLS[rng.choice(["iron", "wood", "wood"])])
        for k in range(4):
            a, b = c[k], c[(k + 1) % 4]
            length = math.dist(a, b); s = Side(a, ((b[0] - a[0]) / length, (b[1] - a[1]) / length), length)
            roll = [rng.random() for _ in range(6)]; mats = [rng.choice(WALLS[rng.choice(["iron", "iron", "wood"])]) for _ in range(4)]
            if lod == 2:
                if fl == 0 or k == 0: s.panel(m, 0, length, z0 if fl else -.5, z1 if k == 0 or floors == 1 else floors * FLOOR, rect(main))
            else:
                # Patchwork: a run of sheets, most of the wall's own material.
                n = max(1, round(length / (1.7 if lod == 0 else 3.4))); x = 0.0
                for q in range(n):
                    x2 = length if q == n - 1 else x + length / n * (1 + (roll[q % 6] - .5) * .5)
                    x2 = min(x2, length)
                    mat = main if solid and fl == 0 or roll[(q + 2) % 6] < .55 else mats[q % 4]
                    s.panel(m, x, x2, z0 if fl else -.5, z1, rect(mat, x2 - x, z1 - z0, extra), 0)
                    x = x2
                if lod == 0 and k and roll[5] < .5 * clutter:   # a loose sheet over the rest
                    pw, ph = 1.1 + roll[0], .9 + roll[1] * .7
                    if pw < length - .3:
                        px, pz = roll[2] * (length - pw), z0 + .1 + roll[3] * (FLOOR - ph - .2)
                        s.panel(m, px, px + pw, pz, pz + ph, rect(mats[3], pw, ph, extra), .03, .005)
                # Openings
                here = []
                def put(name, x, z, out=.05, scale=1.0):
                    aw, ah = A[name]["w"] * scale, A[name]["h"] * scale
                    x = max(.12, min(length - aw - .12, x))
                    if aw > length - .2 or any(x < q2 and q1 < x + aw for q1, q2 in here): return False
                    s.panel(m, x, x + aw, z, z + ah, rect(name), out); here.append((x - .1, x + aw + .1)); return True
                facing = k == 0
                if facing and fl == 0 and store:
                    put("store1" if roll[0] < .5 else "store2", (length - 2.7) * .5, z0 + .02)
                    put(DOORS[int(roll[1] * 4)], length - 1.2, z0)
                    if lod == 0: s.panel(m, .06, .61, z0 + 1.0, z0 + 1.55, rect("qr"), .12)
                elif facing and fl == 0:
                    put(DOORS[int(roll[1] * 4)], roll[0] * length, z0)
                    put(WINDOWS[int(roll[2] * 7)], (roll[0] * length + length * .5) % length, z0 + .85)
                elif facing or roll[4] < (.62 if lod == 0 else .5):
                    put(WINDOWS[int(roll[0] * 8)], roll[1] * length, z0 + .8)
                    if facing and roll[3] < .22: put("laundry", roll[2] * length, z0 + .75)
                    elif length > 3.6: put(WINDOWS[int(roll[2] * 8)], roll[3] * length, z0 + .85)
                if facing and fl and lane and roll[5] > .7 and length > 2.7:   # plants on a ledge
                    bw = min(2.4, length - .3)
                    bx = .15 + (length - .3 - bw) * roll[1]
                    if lod == 0: box(m, s, bx, bx + bw, z0 + .05, z0 + .95, .45, rect("plants"), "wood", extra)
                    else: s.panel(m, bx, bx + bw, z0 + .05, z0 + .95, rect("plants"), .45)
                if facing and floors == 1 and store:   # one floor: the board stands on the edge of the roof
                    sg = ["sign_store1", "sign_store2", "sign_store3"][int(roll[4] * 3)]; k2 = min(1.35, (length - .3) / A[sg]["w"])
                    s.panel(m, .15, .15 + A[sg]["w"] * k2, z1 + .3, z1 + .3 + A[sg]["h"] * k2, rect(sg), 1.1)
                if facing and fl == 1 and store:
                    sg = ["sign_store1", "sign_store2", "sign_store3"][int(roll[4] * 3)]; k2 = min(1.35, (length - .3) / A[sg]["w"])
                    s.panel(m, .15, .15 + A[sg]["w"] * k2, z0 + .02, z0 + .02 + A[sg]["h"] * k2, rect(sg), .5)
                # Ad boards: beside and over the stores, and here and there along a lane.
                if store and facing and fl == 1 and floors > 1 or lane and k in (1, 3) and fl == floors - 1 and roll[3] < .4:
                    ad = ADS[int(roll[2] * 6)]; k2 = min(1.25, (length - .3) / A[ad]["w"])
                    ox = (length - A[ad]["w"] * k2) / 2
                    s.panel(m, ox, ox + A[ad]["w"] * k2, z0 + .62, z0 + .62 + A[ad]["h"] * k2, rect(ad), .08)
                if fl == 0 and not store and k != 0 and length > 3.4 and roll[4] < .3 and solid:   # a tagged wall
                    gw = min(3.6, length - .2); s.panel(m, .1, .1 + gw, z0 + .15, z0 + .15 + gw * .495, rect("graffiti"), .025)
                if store and fl == 0 and k in (1, 3) and length > 1.6:
                    ad = ["ad_load", "ad_cash", "ad_tall", "sign_parking", "sign_utang"][int(roll[1] * 5)]
                    s.panel(m, .2, .2 + A[ad]["w"], z0 + 1.0, z0 + 1.0 + A[ad]["h"], rect(ad), .08)
            # Awning between floors
            if lod < 2 and k == 0 and (fl < floors - 1 or store) and (roll[1] < .8 or store):
                depth, mat = .55 + .5 * roll[2], rng.choice(["iron_grey", "iron_rust", "iron_old", "iron_red"])
                p0, p1 = s.at(-.1, z1 - .02, depth), s.at(length + .1, z1 - .02, depth)
                q0, q1 = s.at(-.1, z1 + .28, 0), s.at(length + .1, z1 + .28, 0)
                m.quad(p0, p1, q1, q0, rect(mat, length, depth, extra))
                if lod == 0: m.quad(*[(p[0], p[1], p[2] - .03) for p in (q0, q1, p1, p0)], rect("wood"))
    # Roof
    h, over = floors * FLOOR, .22 + .25 * seeds[5]
    x0, x1, y0, y1 = -w / 2 - over, w / 2 + over, -d / 2 - jut - over, d / 2 + over
    rise = (.25 + .3 * seeds[6]) * (min(w, d) / 4)
    P = lambda x, y, z: (*pt(x, y), z)
    def sheet(a, b, c, e, wid, dep):
        if lod == 0 and wid > 2.2:   # two runs of sheets, one of them often newer
            mid = lambda p, q: tuple((p[i] + q[i]) / 2 for i in range(3)); other = roof_mat if extra.random() < .6 else extra.choice(ROOFS)
            m.quad(a, mid(a, b), mid(e, c), e, rect(roof_mat, wid / 2, dep, extra)); m.quad(mid(a, b), b, c, mid(e, c), rect(other, wid / 2, dep, extra))
        else: m.quad(a, b, c, e, rect(roof_mat, wid, dep, random.Random(seeds[7])))
    eps = .02
    if gable:
        if w >= d: ridge = (P(x0, 0, h + rise), P(x1, 0, h + rise)); lo = [P(x0, y0, h - .06), P(x1, y0, h - .06), P(x1, y1, h - .06), P(x0, y1, h - .06)]; sheet(lo[0], lo[1], ridge[1], ridge[0], w, d / 2); sheet(lo[2], lo[3], ridge[0], ridge[1], w, d / 2); ends = [((w / 2, -d / 2 - jut), (w / 2, d / 2), (w / 2, 0)), ((-w / 2, d / 2), (-w / 2, -d / 2 - jut), (-w / 2, 0))]
        else: ridge = (P(0, y0, h + rise), P(0, y1, h + rise)); lo = [P(x0, y0, h - .06), P(x1, y0, h - .06), P(x1, y1, h - .06), P(x0, y1, h - .06)]; sheet(lo[1], lo[2], ridge[1], ridge[0], d, w / 2); sheet(lo[3], lo[0], ridge[0], ridge[1], d, w / 2); ends = [((-w / 2, -d / 2 - jut), (w / 2, -d / 2 - jut), (0, -d / 2 - jut)), ((w / 2, d / 2), (-w / 2, d / 2), (0, d / 2))]
        if lod < 2:
            for a, b, c in ends: m.tri(P(*a, h), P(*b, h), P(*c, h + rise * .93), rect("iron_old", 1.5, .8, extra)[:3])
        if lod == 0: m.quad(*[(p[0], p[1], p[2] - .02) for p in (lo[3], lo[2], lo[1], lo[0])], rect("dark"))
        top = lambda x, y: h + rise * max(0, 1 - (abs(y) / (d / 2) if w >= d else abs(x) / (w / 2)))
    else:
        hi = h + rise * 1.2   # a lean-to: high at the front
        a, b, c, e = P(x0, y0, hi), P(x1, y0, hi), P(x1, y1, h), P(x0, y1, h)
        sheet(a, b, c, e, w, d)
        if lod < 2:
            fr = [P(-w / 2, -d / 2 - jut, h), P(w / 2, -d / 2 - jut, h), P(w / 2, -d / 2 - jut, hi - .04), P(-w / 2, -d / 2 - jut, hi - .04)]
            m.quad(*fr, rect("iron_old", w, .4, extra))
            m.tri(P(w / 2, -d / 2 - jut, h), P(w / 2, d / 2, h), P(w / 2, -d / 2 - jut, hi - .04), rect("ply3", 1.5, .4, extra)[:3])
            m.tri(P(-w / 2, d / 2, h), P(-w / 2, -d / 2 - jut, h), P(-w / 2, -d / 2 - jut, hi - .04), rect("ply3", 1.5, .4, extra)[:3])
        if lod == 0:
            m.quad(*[(p[0], p[1], p[2] - .05) for p in (e, c, b, a)], rect("dark"))
            t = .05; m.quad(P(x0, y0, hi - t), P(x1, y0, hi - t), b, a, rect("edge"))
        top = lambda x, y: hi + (h - hi) * (y - y0) / (y1 - y0)
    if lod == 0 and clutter > .5:   # weights on the roof, a water drum
        for _ in range(extra.choice([0, 0, 0, 1, 2, 3])):
            tx, ty = extra.uniform(-w * .38, w * .38), extra.uniform(-d * .38, d * .38); q = pt(tx, ty); z = top(tx, ty)
            cylinder(m, q, .3, z - .08, z + .14, "tyre", extra, 6)
        if extra.random() < .08: q = pt(0, d * .2); z = top(0, d * .2); cylinder(m, q, .3, z - .1, z + .85, "drum", extra, 8)


def packed(W, D, r):
    """Clusters: uneven rows of houses about 5 m wide, wall to wall. Walls stand inside each other and the outer houses a little over
    the lot's sides, so clusters side by side have no seam."""
    over, back, out = .6, .2, []
    rows = max(3, round(D / 5.1)); cuts = [-D / 2 + D * k / rows + (r.uniform(-.45, .45) if 0 < k < rows else 0) for k in range(rows + 1)]
    for a, b in zip(cuts, cuts[1:]):
        n = max(3, round(W / (r.uniform(4.1, 4.8) if W > 30 else r.uniform(4.7, 5.6)))); xs = [-W / 2 + W * k / n + (r.uniform(-.6, .6) if 0 < k < n else 0) for k in range(n + 1)]
        xs[0] -= over; xs[-1] += over
        for x0, x1 in zip(xs, xs[1:]):
            lane = a < -D / 2 + .1; j0, j1 = (0 if lane else r.uniform(-.35, .15)), r.uniform(-.1, .4)
            out.append((x0 - .12, a + j0 if not lane else a, x1 + .12, b + j1 if b < D / 2 - .1 else b + back))
    return out


def split(x0, y0, x1, y1, r, passages, out, depth=0):
    """Cuts a lot into uneven plots; big ones get a passage along the first cuts."""
    w, d = x1 - x0, y1 - y0
    if max(w, d) <= r.uniform(4.6, 6.8) and w * d <= 30 or max(w, d) < 5.2: out.append((x0, y0, x1, y1)); return
    gap = r.uniform(.85, 1.25) if passages and depth < 2 else 0
    f = r.uniform(.38, .62)
    if w > d: c = x0 + w * f; split(x0, y0, c - gap / 2, y1, r, passages, out, depth + 1); split(c + gap / 2, y0, x1, y1, r, passages, out, depth + 1)
    else: c = y0 + d * f; split(x0, y0, x1, c - gap / 2, r, passages, out, depth + 1); split(x0, c + gap / 2, x1, y1, r, passages, out, depth + 1)


def slab(m, w, d, lod):
    z, b = .05, -.6
    c = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
    m.quad(*[(*p, z) for p in c], rect("ground"))
    for k in range(4):
        a, e = c[k], c[(k + 1) % 4]; m.quad((*a, b), (*e, b), (*e, z), (*a, z), rect("slab"))


def home(name, lod):
    cw, cd, most, stores, seed = HOMES[name]; r = random.Random(seed); m = Mesh()
    W, D = cw * LOT, cd * LOT
    slab(m, W - .1, D - .1, lod)
    plots = []
    if min(cw, cd) > 1: plots = packed(W, D, r)
    else: split(-W / 2, -D / 2, W / 2, D / 2, r, cw * cd > 2, plots)
    front = sorted([p for p in plots if p[1] < -D / 2 + .1], key=lambda p: -(p[2] - p[0]))
    shops = {id(p) for p in front[:stores] if p[2] - p[0] > 2.9}
    for p in plots:
        w, d = p[2] - p[0], p[3] - p[1]; lane = p[1] < -D / 2 + .1; store = id(p) in shops
        inner = .5 if min(cw, cd) > 1 else 1 if cw * cd > 1 else .4
        a = math.radians(r.uniform(-7, 7) * inner)
        # Fill the plot, spill a little over it: roofs meet and overlap, as they do.
        spill = 1.0 if lane else r.uniform(.96, 1.03)
        fl = max(1, min(most, most - (0 if r.random() < .45 else 1) - (1 if r.random() < .3 else 0))) if most > 1 else 1
        if store: fl = max(2, fl)
        turn = 0
        if not lane and r.random() < .5: turn = r.choice([math.pi / 2, -math.pi / 2, math.pi])
        if abs(abs(turn) - math.pi / 2) < .1: w, d = d, w
        cx, cy = (p[0] + p[2]) / 2, (p[1] + p[3]) / 2
        mix = random.Random(f"{seed}:{p[0]:.3f}:{p[1]:.3f}")   # not from r: the plots stay as they were
        if min(cw, cd) > 1 and mix.random() < .62:
            fl = max(2, mix.choice(HEIGHTS)) if store else mix.choice(HEIGHTS)
            shack(Mesh(), lod, cx, cy, w * spill, d * spill, a + turn, 1, r, True, store, lane)
            varied(sys.modules[__name__], m, lod, cx, cy, min(6.2, w * spill), d * spill, a + turn, fl, mix.random(), None, lane, store)
        else: shack(m, lod, cx, cy, w * spill, d * spill, a + turn, fl, r, True, store, lane, 1.0 if cw * cd <= 4 else .5)
    if lod == 0 and __name__ == "__main__": print(name, len(plots), "houses")
    street(m, lod, W, D, random.Random(seed + 5000))
    return m


def street(m, lod, W, D, r, wires=True):
    """The lane in front of a lot: cables strung over it, sacks, crates and pots against the wall. Close view only."""
    if lod: return
    y = -D / 2 + .15
    if wires and r.random() < .62:
        uv = rect("dark"); x = r.uniform(-W * .4, W * .4)
        for _ in range(r.choice([2, 3, 3, 4])):   # a tangle: different heights, slants and sags
            x0, x1 = x + r.uniform(-.5, .5), x + r.uniform(-3, 3); z0, z1 = r.uniform(2.9, 4.0), r.uniform(3.0, 4.2); far = y - r.uniform(4.6, 5.4); sag = r.uniform(.15, .5); t = .035
            a, b, c = (x0, y, z0), ((x0 + x1) / 2, (y + far) / 2, (z0 + z1) / 2 - sag), (x1, far, z1)
            for p, q in ((a, b), (b, c)):
                up = lambda s, d=0: (s[0] + d, s[1], s[2] + t)
                m.quad(p, q, up(q), up(p), uv); m.quad((q[0] + .01, q[1], q[2]), (p[0] + .01, p[1], p[2]), up(p, .01), up(q, .01), uv)
    for _ in range(max(1, round(W / 8 * r.choice([0, 1, 1, 2])))):
        x = r.uniform(-W / 2 + .5, W / 2 - .5); kind = r.random()
        def lump(cx, w, d, h, mat, z=0.):   # an open-backed block against the wall, narrower at the top
            y0, i = y, .82; f = rect(mat, w, h, r)
            p = [(cx - w / 2, y0 - d, z), (cx + w / 2, y0 - d, z), (cx + w / 2 * i, y0 - d * i, z + h), (cx - w / 2 * i, y0 - d * i, z + h), (cx - w / 2, y0, z), (cx + w / 2, y0, z), (cx + w / 2 * i, y0, z + h), (cx - w / 2 * i, y0, z + h)]
            m.quad(p[0], p[1], p[2], p[3], f); m.quad(p[1], p[5], p[6], p[2], f); m.quad(p[4], p[0], p[3], p[7], f); m.quad(p[3], p[2], p[6], p[7], f)
        if kind < .45:
            for k in range(r.choice([2, 3])): lump(x + k * .42, .5, .38, r.uniform(.35, .55), r.choice(["iron_cream", "tarp", "concrete"]))
        elif kind < .75: lump(x, .5, .36, .4, "ply2"); lump(x + .06, .44, .32, .34, "ply3", .4)
        else: cylinder(m, (x, y - .22), .2, 0, .62, "drum", r, 6)


def motorbike(m, x, y, a, r):
    """About as little as still reads as a parked motorbike."""
    ca, sa = math.cos(a), math.sin(a); P = lambda l, s, z: (x + l * ca - s * sa, y + l * sa + s * ca, z)
    dark, body = rect("tyre"), rect(r.choice(["iron_red", "iron_blue", "iron_maroon"]), .5, .3, r)
    for l in (-.62, .62):   # wheels: a flat hexagon seen from both sides
        c = [(l + .3 * math.cos(k * math.pi / 3), .3 + .3 * math.sin(k * math.pi / 3)) for k in range(6)]
        for s, order in ((-.05, 1), (.05, -1)):
            q = [P(u, s, z) for u, z in c][::order]
            for k in range(1, 5): m.tri(q[0], q[k], q[k + 1], dark[:3])
    for lo, hi, z0, z1, w, uv in ((-.55, .2, .62, .8, .13, dark), (-.35, .42, .32, .64, .1, body)):   # seat, engine and tank
        p = [P(lo, -w, z0), P(hi, -w, z0), P(hi, -w, z1), P(lo, -w, z1), P(lo, w, z0), P(hi, w, z0), P(hi, w, z1), P(lo, w, z1)]
        for f in ((0, 1, 2, 3), (5, 4, 7, 6), (3, 2, 6, 7), (4, 0, 3, 7), (1, 5, 6, 2)): m.quad(*[p[k] for k in f], uv)
    m.quad(P(.5, -.3, .95), P(.5, .3, .95), P(.5, .3, 1.02), P(.5, -.3, 1.02), dark); m.quad(P(.49, .3, .95), P(.49, -.3, .95), P(.49, -.3, 1.02), P(.49, .3, 1.02), dark)
    m.quad(P(.62, -.03, .3), P(.42, -.03, .98), P(.36, -.03, .98), P(.54, -.03, .3), dark); m.quad(P(.54, .03, .3), P(.36, .03, .98), P(.42, .03, .98), P(.62, .03, .3), dark)


def two(m, a, b, c, d, uv, gap=.03):
    """A thin sheet seen from both sides."""
    m.quad(a, b, c, d, uv); m.quad(*[(p[0], p[1], p[2] - gap) for p in (d, c, b, a)], uv)


def extra(m, lod, e, r):
    kind = e[0]
    if kind == "porch":   # a sheet of iron on two posts, from the wall towards the front
        _, x0, x1, y, dep = e; z = 2.2; mat = r.choice(["iron_grey", "iron_rust", "iron_red", "iron_old"])
        f = two if lod == 0 else lambda m, *a: m.quad(*a)
        f(m, (x0, y - dep, z - .25), (x1, y - dep, z - .25), (x1, y + .1, z), (x0, y + .1, z), rect(mat, x1 - x0, dep, r))
        if lod < 2:
            for x in (x0 + .12, x1 - .12): cylinder(m, (x, y - dep + .1), .06, 0, z - .24, "wood", r, 3, False)
    elif kind == "fence" and lod < 2:
        _, x0, x1, y = e
        m.quad((x0, y, 0), (x1, y, 0), (x1, y, 1.3), (x0, y, 1.3), rect("iron_rust", x1 - x0, 1.3, r)); m.quad((x1, y + .04, 0), (x0, y + .04, 0), (x0, y + .04, 1.3), (x1, y + .04, 1.3), rect("iron_old", x1 - x0, 1.3, r))
    elif kind == "bike" and lod == 0: motorbike(m, *e[1:], r)
    elif kind == "wall" and lod < 2:   # a yard wall of hollow blocks, tagged
        _, x0, x1, y, h = e; w = x1 - x0; t = .14
        m.quad((x0, y, 0), (x1, y, 0), (x1, y, h), (x0, y, h), rect("block", w, h, r)); m.quad((x1, y + t, 0), (x0, y + t, 0), (x0, y + t, h), (x1, y + t, h), rect("block", w, h, r))
        m.quad((x0, y, h), (x1, y, h), (x1, y + t, h), (x0, y + t, h), rect("concrete", w, .2, r))
        for a, s in ((x0, 1), (x1, -1)): m.quad((a, y + t * (s > 0), 0), (a, y + t * (s < 0), 0), (a, y + t * (s < 0), h), (a, y + t * (s > 0), h), rect("concrete", .2, h, r))
        if lod == 0: gw = min(3.4, w - .3); m.quad((x0 + .15, y - .02, .3), (x0 + .15 + gw, y - .02, .3), (x0 + .15 + gw, y - .02, .3 + gw * .42), (x0 + .15, y - .02, .3 + gw * .42), rect("graffiti"))
    elif kind == "steps" and lod < 2:   # a plank up to a raised floor
        _, x0, x1, y, h = e; two(m, (x0, y - 1.2, .05), (x1, y - 1.2, .05), (x1, y, h), (x0, y, h), rect("wood"))
    elif kind == "stairs" and lod < 2:   # outside stairs against the left wall, up to a landing at the back
        _, x, y0, y1 = e; w = .95; z = FLOOR
        for a, b in ((x, x - w),):
            m.quad((b, y0, .05), (a, y0, .05), (a, y1, z), (b, y1, z), rect("planks", w, 3, r)); m.quad((b, y1, z - .12), (a, y1, z - .12), (a, y0, -.07), (b, y0, -.07), rect("dark"))
            two(m, (b, y1, z), (a, y1, z), (a, y1 + 1.4, z), (b, y1 + 1.4, z), rect("wood"), .1)
            if lod == 0:
                m.quad((b, y1, z + .85), (b, y0, .9), (b, y0, .78), (b, y1, z + .73), rect("wood")); m.quad((b + .03, y0, .9), (b + .03, y1, z + .85), (b + .03, y1, z + .73), (b + .03, y0, .78), rect("wood"))   # handrail
                cylinder(m, (b + .06, y1 + 1.3), .06, 0, z + .85, "wood", r, 3, False); cylinder(m, (b + .06, y1), .05, 0, z + .85, "wood", r, 3, False)
    elif kind == "deck":   # an unfinished floor: hollow blocks, a slab, a low wall, bare steel
        _, x0, x1, y0, y1 = e; z = FLOOR; c = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        m.quad(*[(*p, z) for p in c], rect("concrete", x1 - x0, y1 - y0, r))
        for k in (0, 1, 3):
            a, b = c[k], c[(k + 1) % 4]; L = math.dist(a, b); s = Side(a, ((b[0] - a[0]) / L, (b[1] - a[1]) / L), L)
            top = z + (.75 if lod < 2 else .4)
            n = max(1, round(L / 3.6)) if lod == 0 else 1
            for q in range(n): s.panel(m, L * q / n, L * (q + 1) / n, -.5, top, rect("block", L / n, 2.4, r))
            if lod < 2: i = .1; m.quad(s.at(L, z, -i), s.at(0, z, -i), s.at(0, top, -i), s.at(L, top, -i), rect("concrete", L, .7, r)); m.quad(s.at(0, top), s.at(L, top), s.at(L, top, -i), s.at(0, top, -i), rect("concrete", L, .1, r))
            if k == 0 and lod < 2:
                s.panel(m, .5, .5 + A["door2"]["w"], .05, .05 + A["door2"]["h"], rect("door2"), .05)
                s.panel(m, 2.6, 2.6 + A["win5"]["w"], .85, .85 + A["win5"]["h"], rect("win5"), .05); s.panel(m, 4.6, 4.6 + A["win2"]["w"], .85, .85 + A["win2"]["h"], rect("win2"), .05)
        if lod == 0:
            for p in ((x0 + .15, y0 + .15), (x1 - .15, y0 + .15)): cylinder(m, p, .12, z, z + 1.7, "concrete", r, 4, False); cylinder(m, p, .05, z + 1.7, z + 2.3, "iron_rust", r, 3, False)


def small_home(name, lod):
    cw, cd, parts, extras = SMALL[name]; m = Mesh(); lift = 0
    slab(m, cw * LOT - .1, cd * LOT - .1, lod)
    for e in extras: lift = e[1] if e[0] == "stilts" else lift
    for p in parts:
        x, y, w, d, floors, seed = p[:6]; r = random.Random(seed); one = Mesh(); store = len(p) > 6
        shack(one, lod, x, y, w, d, math.radians(r.uniform(-2, 2)), floors, r, True, store, y - d / 2 < -cd * LOT / 2 + 1.6, .55)
        i = len(m.v); m.v += [(a, b, c + lift) for a, b, c in one.v]; m.f += [tuple(k + i for k in f) for f in one.f]; m.uv += one.uv
        if lift and lod < 2:
            for sx in (-1, 1):
                for sy in (-1, 1): cylinder(m, (x + sx * (w / 2 - .2), y + sy * (d / 2 - .2)), .11, 0, lift - .45, "wood", r, 3, False)
    for k, e in enumerate(extras): extra(m, lod, e, random.Random(parts[0][5] + 7 * k))
    street(m, lod, cw * LOT, cd * LOT, random.Random(parts[0][5] + 5000), lift == 0)
    return m


def infill(name, lod):
    w, d, floors, seed = INFILL[name]; m = Mesh()
    # Walls stay inside the footprint the planner reserves; roofs may lap 20 cm.
    shack(m, lod, 0, 0, w - .5, d - .8, 0, floors, random.Random(seed), clutter=.7)
    # The game reserves the mesh's own bounds around its origin: centre it (all LODs by the same amount).
    full = m if lod == 0 else infill(name, 0)
    if lod == 0:
        m.shift = tuple((min(p[k] for p in m.v) + max(p[k] for p in m.v)) / 2 for k in (0, 1))
    m.v = [(x - full.shift[0], y - full.shift[1], z) for x, y, z in m.v]
    return m


# Homes on stilts: house width, depth, floors, deck in front, seed. The deck is at z = 0, the posts go down into the sea bed;
# the mod lifts the whole house to stand just over the water.
STILTS = {"ESKTubigan01": (4.2, 4.0, 1, 1.4, 301), "ESKTubigan02": (4.6, 4.4, 1, 1.2, 307), "ESKTubigan03": (3.8, 4.6, 2, 1.1, 311), "ESKTubigan04": (5.0, 4.2, 1, 1.6, 317),
          "ESKTubigan05": (4.4, 4.8, 2, 1.2, 331), "ESKTubigan06": (3.4, 3.8, 1, 1.3, 337), "ESKTubigan07": (4.8, 5.0, 2, 1.0, 347), "ESKTubigan08": (4.0, 5.2, 1, 1.2, 353)}
POST_FOOT = -13.0   # a floor stands up to 11.5 m over the bed


def deck(m, lod, x0, x1, y0, y1, r):
    """A plank floor on posts, with braces between the outer ones."""
    t, z = .14, 0.0
    m.quad((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), rect("planks", x1 - x0, y1 - y0, r))
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        m.quad((*a, -t), (*b, -t), (*b, z), (*a, z), rect("wood", 2.0, t, r))
    if lod < 2: m.quad((x0, y1, -t), (x1, y1, -t), (x1, y0, -t), (x0, y0, -t), rect("wood"))
    nx, ny = (3, 3) if lod == 0 else (2, 2); posts = {}
    for i in range(nx):
        for j in range(ny):
            px, py = x0 + .14 + (x1 - x0 - .28) * i / (nx - 1), y0 + .14 + (y1 - y0 - .28) * j / (ny - 1)
            h = .075 if lod < 2 else .1; lx, ly = r.uniform(-.12, .12), r.uniform(-.12, .12)   # no post is quite upright
            if lod == 2: lx = ly = 0
            top = [(px - h, py - h), (px + h, py - h), (px + h, py + h), (px - h, py + h)]
            for k in range(4):
                a, b = top[k], top[(k + 1) % 4]
                m.quad((a[0] + lx, a[1] + ly, POST_FOOT), (b[0] + lx, b[1] + ly, POST_FOOT), (*b, -t), (*a, -t), rect("wood"))
            posts[i, j] = (px, py)
    if lod == 0:
        for a, b in (((0, 0), (nx - 1, 0)), ((0, ny - 1), (nx - 1, ny - 1)), ((0, 0), (0, ny - 1)), ((nx - 1, 0), (nx - 1, ny - 1))):
            p, q = posts[a], posts[b]
            if r.random() < .5: p, q = q, p
            for s in (1, -1):   # seen from both sides
                u, v = (p, q) if s > 0 else (q, p); zu, zv = (-1.5, -.3) if s > 0 else (-.3, -1.5)
                m.quad((*u, zu), (*v, zv), (*v, zv + .12), (*u, zu + .12), rect("wood"))


def stilt_home(name, lod):
    w, d, floors, porch, seed = STILTS[name]; m = Mesh(); r = random.Random(seed)
    shack(m, lod, 0, porch / 2, w, d, 0, floors, random.Random(seed + 1), clutter=.6)
    m.v = [(x, y, max(z, 0.0)) for x, y, z in m.v]   # walls end on the deck, not in the ground
    x0, x1, y0, y1 = -w / 2 - .25, w / 2 + .25, porch / 2 - d / 2 - porch, porch / 2 + d / 2 + .2
    deck(m, lod, x0, x1, y0, y1, r)
    if lod == 0:   # a rail along the porch, a ladder into the water
        for x in (x0 + .05, x1 - .05):
            for s in (1, -1): m.quad(*([(x, y0, .75), (x, y0 + porch, .75), (x, y0 + porch, .85), (x, y0, .85)][::s]), rect("wood"))
        lx = r.uniform(-w / 4, w / 4)
        for k in range(5):
            z = -.35 - .4 * k; m.quad((lx - .22, y0 - .06, z), (lx + .22, y0 - .06, z), (lx + .22, y0 - .06, z + .07), (lx - .22, y0 - .06, z + .07), rect("wood"))
        for x in (lx - .26, lx + .2): m.quad((x, y0 - .05, -2.4), (x + .06, y0 - .05, -2.4), (x + .06, y0 - .05, .1), (x, y0 - .05, .1), rect("wood"))
    full = m if lod == 0 else stilt_home(name, 0)
    if lod == 0: m.shift = tuple((min(p[k] for p in m.v) + max(p[k] for p in m.v)) / 2 for k in (0, 1))
    m.v = [(x - full.shift[0], y - full.shift[1], z) for x, y, z in m.v]
    return m


def platform(lod):
    """Goes under any other house, so the player's own houses can stand in water too."""
    m = Mesh(); deck(m, lod, -2.75, 2.75, -2.75, 2.75, random.Random(41)); return m


# Three floors, the exact size of the author's PHiskwa3flr02, which the mod swaps for one of these.
TALL = {f"ESKTatlo{k + 1:02}": 900 + k for k in range(10)}
TALL_SIZE = (5.43, 4.37, 8.84)


def tall_home(name, lod):
    make = lambda l: (lambda m: (shack(m, l, 0, 0, 4.6, 3.6, 0, 3, random.Random(TALL[name]), lane=True), m)[1])(Mesh())
    full = make(0); m = full if lod == 0 else make(lod)
    lo, hi = ([f(p[k] for p in full.v) for k in range(3)] for f in (min, max))
    c = [(lo[k] + hi[k]) / 2 for k in (0, 1)]; f = [TALL_SIZE[k] / (hi[k] - lo[k]) for k in (0, 1)] + [TALL_SIZE[2] / hi[2]]
    m.v = [((x - c[0]) * f[0], (y - c[1]) * f[1], z * f[2]) for x, y, z in m.v]
    return m


# The mix for the mod's own clusters: width, depth, floors, kind, seed. No two alike in outline, one to four floors.
HALO = {f"ESKHalo{k + 1:02}": v for k, v in enumerate([
    (4.8, 4.6, 3, "deck", 1201), (4.4, 4.8, 2, "overhang", 1202), (5.6, 4.6, 4, "step", 1203), (4.6, 4.8, 3, "balcony", 1204), (5.2, 5.0, 2, "stairs", 1205), (4.0, 4.4, 4, "tower", 1206),
    (5.0, 4.4, 2, "unfinished", 1207), (4.6, 5.2, 1, "low", 1208), (4.4, 5.0, 4, "deck", 1209), (5.0, 4.4, 3, "overhang", 1210), (5.4, 4.8, 3, "step", 1211), (4.8, 4.6, 2, "balcony", 1212),
    (5.0, 4.8, 3, "stairs", 1213), (4.4, 4.6, 3, "tower", 1214), (4.6, 4.6, 3, "unfinished", 1215), (4.8, 4.8, 2, "low", 1216), (4.6, 4.6, 4, "balcony", 1217), (4.8, 4.6, 4, "overhang", 1218),
    (5.4, 4.6, 2, "step", 1219), (4.6, 4.8, 2, "deck", 1220)])}


def halo(name, lod):
    w, d, floors, kind, seed = HALO[name]; m = Mesh(); varied(sys.modules[__name__], m, lod, 0, 0, w, d, 0, floors, seed, kind, True, seed in HALO_STORES); return m


HALO_STORES = {1202, 1207, 1216}


def kerb(lod):
    """4 m of broken kerb: three blocks, none quite in line. Long side along x, as the planner expects."""
    m = Mesh(); r = random.Random(7); x = -2.0
    for L in ((1.5, 1.2, 1.3) if lod == 0 else (4.0,)):
        a, h, dy = r.uniform(-.015, .015), r.uniform(.09, .14), r.uniform(-.01, .01)
        w, x1 = .095, x + L - (.04 if lod == 0 else 0)
        p = lambda px, py, z: (px, py + dy + (px - x) * a, z)
        m.quad(p(x, -w, h), p(x1, -w, h), p(x1, w, h), p(x, w, h), rect("concrete", L, .2, r))
        for y0, y1, xa, xb in ((-w, -w, x, x1), (w, w, x1, x)): m.quad(p(xa, y0, -.15), p(xb, y1, -.15), p(xb, y1, h), p(xa, y0, h), rect("concrete", L, .25, r))
        if lod == 0:
            for xa, s in ((x, 1), (x1, -1)): m.quad(p(xa, w * s, -.15), p(xa, -w * s, -.15), p(xa, -w * s, h), p(xa, w * s, h), rect("concrete", .2, .25, r))
        x += L
    return m


def to_object(m, name):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x * 100, y * 100, z * 100) for x, y, z in m.v], [], m.f)   # centimetres, like the earlier PH assets
    layer = me.uv_layers.new(name="UVMap")
    for i, uv in enumerate(m.uv): layer.data[i].uv = uv
    mat = bpy.data.materials.get("ESKAtlas") or bpy.data.materials.new("ESKAtlas")
    me.materials.append(mat); me.validate(); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    return o


def main(out):
    public = os.path.normcase(os.path.realpath(f"{HERE}/../Assets"))
    if LOCAL and (os.path.normcase(os.path.realpath(out)) + os.sep).startswith(public + os.sep):
        sys.exit("--realvision uses textures that are not part of this repository: give an output folder outside Assets/.")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.scale_length = .01
    report = []
    for name in list(HOMES) + list(SMALL) + list(INFILL) + list(STILTS) + list(TALL) + list(HALO) + ["ESKEntablado01", "ESKKerb01"]:
        lot = HOMES.get(name) or SMALL.get(name); file = f"{name}_{lot[0]}x{lot[1]}" if lot else name
        os.makedirs(f"{out}/{file}", exist_ok=True); counts = []
        for lod in range(3):
            m = home(name, lod) if name in HOMES else small_home(name, lod) if name in SMALL else kerb(lod) if name == "ESKKerb01" else platform(lod) if name == "ESKEntablado01" else stilt_home(name, lod) if name in STILTS else tall_home(name, lod) if name in TALL else halo(name, lod) if name in HALO else infill(name, lod)
            o = to_object(m, file + (f"_LOD{lod}" if lod else ""))
            bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
            bpy.ops.export_scene.fbx(filepath=f"{out}/{file}/{o.name}.fbx", use_selection=True, axis_forward="-Z", axis_up="Y", bake_space_transform=True,
                                     apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", object_types={"MESH"}, use_triangles=True, mesh_smooth_type="FACE", use_tspace=False, bake_anim=False, path_mode="STRIP")
            counts.append(m.tris)
            if lod == 0: size = [round(max(p[k] for p in m.v) - min(p[k] for p in m.v), 2) for k in range(3)]
            bpy.data.objects.remove(o)
        # The importer resolves these relative to the asset's folder; every asset points at the same three files.
        json.dump({"sharedAssets": {"*{Model}/_BaseColorMap": "../ESKAtlas/ESKAtlas_BaseColor.png", "*{Model}/_NormalMap": "../ESKAtlas/ESKAtlas_Normal.png", "*{Model}/_MaskMap": "../ESKAtlas/ESKAtlas_MaskMap.png"}},
                  open(f"{out}/{file}/settings.json", "w"), indent=2)
        report.append((file, *counts, size)); print("%-22s %6d %5d %5d  %s" % report[-1])
    os.makedirs(f"{out}/ESKAtlas", exist_ok=True)
    for t in ("BaseColor", "Normal", "MaskMap"): shutil.copy(f"{ATLAS}/ESKAtlas_{t}.png", f"{out}/ESKAtlas/")
    json.dump([dict(name=n, lod0=a, lod1=b, lod2=c, size=s) for n, a, b, c, s in report], open(f"{out}/triangles.json", "w"), indent=1)


if __name__ == "__main__": main(os.path.abspath(sys.argv[1]))
