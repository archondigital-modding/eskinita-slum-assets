"""Houses that differ in shape and height, for the clusters: roof decks, overhangs, steps, balconies, outside stairs, towers,
unfinished tops, lofts. One house is one to four floors on a plot of about 4 to 6 m; the front is -y. Used by build_kit.py.
"""
import math, random

KINDS = ["deck", "overhang", "step", "balcony", "stairs", "tower", "unfinished", "low"]
ROOFS = ["iron_grey"] * 4 + ["iron_old"] * 4 + ["iron_rust"] * 3 + ["iron_red"] * 3 + ["iron_maroon", "iron_teal", "iron_blue", "iron_cream"]
SOLID = ["block", "block", "concrete", "paint_pink", "paint_mint", "paint_blue", "paint_yellow", "paint_green"]
LIGHT = ["ply1", "ply2", "ply3", "planks", "iron_grey", "iron_old", "iron_rust", "iron_teal", "iron_blue", "paint_blue", "paint_mint", "paint_yellow"]
WINDOWS = ["win1", "win2", "win3", "win4", "win5", "win6", "win7"]
DOORS = ["door1", "door2", "door3", "door4"]
FLOOR = 2.35


class House:
    def __init__(self, kit, lod, w, d, floors, kind, seed, lane=True, store=False):
        self.k, self.lod, self.w, self.d, self.floors, self.kind, self.seed, self.lane, self.store = kit, lod, w, d, floors, kind, seed, lane, store
        self.m = kit.Mesh(); r = self.rnd("mats")
        self.ground = r.choice(SOLID); self.upper = [r.choice(LIGHT) for _ in range(4)]; self.roof_mat = r.choice(ROOFS); self.roof2 = r.choice([self.roof_mat, r.choice(ROOFS)])
        getattr(self, kind)()

    def rnd(self, tag): return random.Random(f"{self.seed}:{tag}")   # the same in every LOD, whatever was drawn before

    def uv(self, name, w=None, h=None, r=None): return self.k.rect(name, w, h, r or random.Random(self.seed))

    # ── walls ──

    def side(self, a, b):
        L = math.dist(a, b); return self.k.Side(a, ((b[0] - a[0]) / L, (b[1] - a[1]) / L), L)

    def vol(self, tag, x0, x1, y0, y1, z0, z1, mat, front="window", solid=False, faces="frbl"):
        """Four walls. front: what the street side gets (door, window, store, open)."""
        c = {"f": ((x0, y0), (x1, y0)), "r": ((x1, y0), (x1, y1)), "b": ((x1, y1), (x0, y1)), "l": ((x0, y1), (x0, y0))}
        low = -.5 if z0 == 0 else z0
        for f in faces:
            s = self.side(*c[f]); r = self.rnd(tag + f)
            if self.lod == 2: s.panel(self.m, 0, s.len, low, z1, self.uv(mat)); continue
            n = 1 if solid else max(1, round(s.len / (2.2 if self.lod == 0 else 4.5))); x = 0.0
            for q in range(n):
                x2 = s.len if q == n - 1 else x + s.len / n * r.uniform(.75, 1.2); roll, other = r.random(), r.choice(LIGHT)
                s.panel(self.m, x, x2, low, z1, self.uv(mat if solid or roll < .6 else other, x2 - x, z1 - low, r)); x = x2
            self.openings(s, r, z0, z1, front if f == "f" else "side" if s.len > 1.8 else "none", f)
        return c

    def openings(self, s, r, z0, z1, what, face):
        A, m = self.k.A, self.m
        taken = []
        def put(name, x, z, out=.05, scale=1.0):
            w, h = A[name]["w"] * scale, A[name]["h"] * scale; x = max(.1, min(s.len - w - .1, x))
            if w > s.len - .15 or z + h > z1 + .02 or any(x < b and a < x + w for a, b in taken): return None
            taken.append((x - .08, x + w + .08)); s.panel(m, x, x + w, z, z + h, self.uv(name), out); return x, x + w, z, z + h
        a, b, c, d2 = r.random(), r.random(), r.random(), r.random()
        if what == "door":
            put(DOORS[int(a * 4)], (.08 if b < .5 else .72) * s.len, z0)
            w = put(WINDOWS[int(c * 7)], (.6 if b < .5 else .1) * s.len, z0 + .85)
            if w and d2 < .5: self.awning(s, w[0] - .15, w[1] + .15, w[3] + .12, .5, r)
        elif what == "store":
            put("store1" if a < .5 else "store2", .1 + b * max(0, s.len - 4), z0 + .02); put(DOORS[int(c * 4)], s.len - 1.2, z0)
            sign = ["sign_store1", "sign_store2", "sign_store3"][int(d2 * 3)]; k = min(1.2, (s.len - .3) / A[sign]["w"]); s.panel(m, .15, .15 + A[sign]["w"] * k, z1 - .1, z1 - .1 + A[sign]["h"] * k, self.uv(sign), .5)
        elif what == "window":
            w = put(WINDOWS[int(a * 7)], b * s.len, z0 + .75)
            if w and d2 < .35: self.cage(s, w)
            elif w and d2 < .6: self.awning(s, w[0] - .12, w[1] + .12, w[3] + .1, .45, r)
            if s.len > 3.2: put(WINDOWS[int(c * 7)], (b + .5) % 1 * s.len, z0 + .8)
            if c < .28 and self.lod == 0: self.aircon(s, (b + .32) % 1 * (s.len - .9) + .1, z0 + .25, r)
        elif what == "side":
            if a < .6: put(WINDOWS[int(b * 7)], c * s.len, z0 + .85)
        if face == "f" and self.lod == 0 and d2 > .8 and z0 == 0: s.panel(m, s.len - .32, s.len - .08, 1.35, 1.75, self.uv("edge"), .1)   # electricity meter

    def cage(self, s, w):
        """Window bars that stand out from the wall, with a tin roof of their own."""
        if self.lod: return
        x0, x1, z0, z1 = w; o = .35; g = self.uv("wire")
        for k in range(5): x = x0 + (x1 - x0) * k / 4; s.panel(self.m, x - .012, x + .012, z0 - .05, z1, g, o)
        for z in (z0 - .05, (z0 + z1) / 2): s.panel(self.m, x0, x1, z, z + .04, g, o)
        self.m.quad(s.at(x0 - .05, z1 - .02, o + .08), s.at(x1 + .05, z1 - .02, o + .08), s.at(x1 + .05, z1 + .12, 0), s.at(x0 - .05, z1 + .12, 0), self.uv("iron_old", x1 - x0, .4))
        self.m.quad(s.at(x0, z0 - .05, o), s.at(x0, z0 - .05, 0), s.at(x1, z0 - .05, 0), s.at(x1, z0 - .05, o), self.uv("wood"))

    def aircon(self, s, x, z, r): self.k.box(self.m, s, x, x + .75, z, z + .5, .4, self.uv("iron_cream", .75, .5, r), "edge", r)

    def awning(self, s, x0, x1, z, depth, r, mat=None):
        x0, x1 = max(-.1, x0), min(s.len + .1, x1); q = s.at(x0, z - .22, depth), s.at(x1, z - .22, depth), s.at(x1, z, 0), s.at(x0, z, 0); uv = self.uv(mat or r.choice(["iron_grey", "iron_grey", "iron_rust", "iron_old", "iron_red", "iron_teal", "tarp"]), x1 - x0, depth, r)
        if self.lod == 0: self.k.two(self.m, *q, uv)
        elif self.lod == 1: self.m.quad(*q, uv)

    # ── tops ──

    def shed(self, x0, x1, y0, y1, z, to, mat=None, over=.25, rise=None, wall="iron_old"):
        """One slope, low towards `to` (f, b, l or r)."""
        r = self.rnd(f"shed{x0:.2f}{z:.2f}"); rise = rise or r.uniform(.35, .7); mat = mat or self.roof_mat; e = over
        z += .02
        H = {"b": (rise, rise, 0, 0), "f": (0, 0, rise, rise), "l": (0, rise, rise, 0), "r": (rise, 0, 0, rise)}[to]
        p = [(x0 - e, y0 - e, z + H[0]), (x1 + e, y0 - e, z + H[1]), (x1 + e, y1 + e, z + H[2]), (x0 - e, y1 + e, z + H[3])]
        self.sheets(p, mat, r)
        if self.lod < 2:
            c = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
            for k in range(4):   # the gap between wall and roof
                a, b, ha, hb = c[k], c[(k + 1) % 4], H[k], H[(k + 1) % 4]
                if ha and hb: self.m.quad((*a, z), (*b, z), (*b, z + hb - .03), (*a, z + ha - .03), self.uv(wall, math.dist(a, b), rise, r))
                elif ha: self.m.tri((*a, z), (*b, z), (*a, z + ha - .03), self.uv(wall, 1.5, rise, r)[:3])
                elif hb: self.m.tri((*a, z), (*b, z), (*b, z + hb - .03), self.uv(wall, 1.5, rise, r)[:3])

    def gable(self, x0, x1, y0, y1, z, along, over=.28, rise=None, wall="ply3"):
        r = self.rnd(f"gable{x0:.2f}{z:.2f}"); rise = rise or r.uniform(.7, 1.15); e = over
        if along == "x":
            m = (y0 + y1) / 2; A, B = (x0 - e, m, z + rise), (x1 + e, m, z + rise)
            self.sheets([(x0 - e, y0 - e, z - .08), (x1 + e, y0 - e, z - .08), B, A], self.roof_mat, r); self.sheets([(x1 + e, y1 + e, z - .08), (x0 - e, y1 + e, z - .08), A, B], self.roof2, r)
            ends = [((x1, y0), (x1, y1), (x1, m)), ((x0, y1), (x0, y0), (x0, m))]
        else:
            m = (x0 + x1) / 2; A, B = (m, y0 - e, z + rise), (m, y1 + e, z + rise)
            self.sheets([(x1 + e, y0 - e, z - .08), (x1 + e, y1 + e, z - .08), B, A], self.roof_mat, r); self.sheets([(x0 - e, y1 + e, z - .08), (x0 - e, y0 - e, z - .08), A, B], self.roof2, r)
            ends = [((x0, y0), (x1, y0), (m, y0)), ((x1, y1), (x0, y1), (m, y1))]
        if self.lod < 2:
            for a, b, c in ends: self.m.tri((*a, z), (*b, z), (*c, z + rise * .95), self.uv(wall, 2, rise, r)[:3])

    def sheets(self, p, mat, r):
        """A roof plane, seen from above and (close by) from below; two runs of sheets when it is wide."""
        a, b, c, d = p; w, l = math.dist(a, b), math.dist(b, c); other = r.choice(ROOFS); f = r.uniform(.35, .65); patch = r.random() < .55
        if self.lod == 0 and w > 2.4 and patch:
            mid = lambda s, t: tuple(s[i] + (t[i] - s[i]) * f for i in range(3)); e, g = mid(a, b), mid(d, c)
            self.m.quad(a, e, g, d, self.uv(mat, w * f, l, r)); self.m.quad(e, b, c, g, self.uv(other, w * (1 - f), l, r))
        else: self.m.quad(a, b, c, d, self.uv(mat, w, l, random.Random(self.seed)))
        if self.lod == 0: self.m.quad(*[(q[0], q[1], q[2] - .05) for q in (d, c, b, a)], self.uv("dark"))
        if self.lod == 0:
            for _ in range(r.choice([0, 0, 1, 2])):
                u, v = r.uniform(.2, .8), r.uniform(.2, .8); q = [(a[i] * (1 - u) + b[i] * u) * (1 - v) + (d[i] * (1 - u) + c[i] * u) * v for i in range(3)]
                if r.random() < .6: self.k.cylinder(self.m, q, .3, q[2] - .08, q[2] + .13, "tyre", r, 6)
                else: self.k.two(self.m, (q[0] - .5, q[1] - .3, q[2] + .06), (q[0] + .5, q[1] - .34, q[2] + .06), (q[0] + .5, q[1] + .3, q[2] + .09), (q[0] - .5, q[1] + .3, q[2] + .09), self.uv(r.choice(["tarp", "ply2", "iron_rust"]), 1, .6, r))

    def slab(self, x0, x1, y0, y1, z, mat="concrete", thick=.16):
        x0, x1, y0, y1 = x0 - .05, x1 + .05, y0 - .05, y1 + .05   # never level with the wall under it
        self.m.quad((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), self.uv(mat, x1 - x0, y1 - y0))
        if self.lod < 2:
            for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))): self.m.quad((*a, z - thick), (*b, z - thick), (*b, z), (*a, z), self.uv("wood" if mat == "planks" else "slab", 2, thick))
            self.m.quad((x0, y1, z - thick), (x1, y1, z - thick), (x1, y0, z - thick), (x0, y0, z - thick), self.uv("dark"))

    def rail(self, a, b, z, r, solid=None):
        """A railing from a to b: bars, boards or a low wall."""
        s = self.side(a, b); h = .85
        if solid:
            s.panel(self.m, 0, s.len, z, z + h, self.uv(solid, s.len, h, r))
            if self.lod < 2: self.m.quad(s.at(s.len, z, -.08), s.at(0, z, -.08), s.at(0, z + h, -.08), s.at(s.len, z + h, -.08), self.uv(solid, s.len, h, r)); self.m.quad(s.at(0, z + h), s.at(s.len, z + h), s.at(s.len, z + h, -.08), s.at(0, z + h, -.08), self.uv("concrete", s.len, .1, r))
            return
        if self.lod == 2: return
        g = self.uv("wood"); bars = [(z + h - .08, z + h)] + ([(z + .4, z + .46)] if self.lod == 0 else [])
        def both(x0, x1, z0, z1): s.panel(self.m, x0, x1, z0, z1, g); self.m.quad(s.at(x1, z0, -.02), s.at(x0, z0, -.02), s.at(x0, z1, -.02), s.at(x1, z1, -.02), g)
        for q in bars: both(0, s.len, *q)
        n = max(2, round(s.len / (.55 if self.lod == 0 else 2.0)))
        for k in range(n + 1): x = (s.len - .05) * k / n; both(x, x + .05, z, z + h)

    def post(self, x, y, z0, z1, mat="wood", t=.06):
        if self.lod == 2: return
        c = [(x - t, y - t), (x + t, y - t), (x + t, y + t), (x - t, y + t)]
        for k in range(4 if self.lod == 0 else 2): a, b = c[k], c[(k + 1) % 4]; self.m.quad((*a, z0), (*b, z0), (*b, z1), (*a, z1), self.uv(mat, .2, 1.5))

    # ── life ──

    def washing(self, a, b, z, r):
        """A line with real pieces of cloth on it."""
        if self.lod: return
        s = self.side(a, b); s.panel(self.m, 0, s.len, z, z + .015, self.uv("wire")); x = r.uniform(.05, .3)
        while x < s.len - .5:
            w, h = r.uniform(.3, .62), r.uniform(.45, .85); g = self.uv(f"cloth{r.randint(1, 6)}"); o = r.uniform(-.06, .06)
            self.m.quad(s.at(x, z - h, o), s.at(x + w, z - h + r.uniform(-.05, .05), o), s.at(x + w, z, 0), s.at(x, z, 0), g); self.m.quad(s.at(x + w, z - h, o - .01), s.at(x, z - h, o - .01), s.at(x, z, -.01), s.at(x + w, z, -.01), g); x += w + r.choice([.04, .08, .2, .6])

    def pots(self, a, b, z, r):
        if self.lod: return
        s = self.side(a, b); w = min(s.len, r.uniform(.8, 1.7)); x = r.uniform(0, s.len - w); u = self.uv("plants"); f = w / 2.4; k = r.uniform(0, 1 - f)
        u0, u1 = u[0][0] + (u[1][0] - u[0][0]) * k, u[0][0] + (u[1][0] - u[0][0]) * (k + f); s.panel(self.m, x, x + w, z, z + .85, [(u0, u[0][1]), (u1, u[0][1]), (u1, u[2][1]), (u0, u[2][1])], .06)

    def tank(self, x, y, z, r):
        if self.lod == 2: return
        for dx in (-.28, .28): self.post(x + dx, y, z, z + .55)
        self.m.quad((x - .42, y - .36, z + .55), (x + .42, y - .36, z + .55), (x + .42, y + .36, z + .55), (x - .42, y + .36, z + .55), self.uv("wood"))
        self.k.cylinder(self.m, (x, y), .36, z + .56, z + 1.45, r.choice(["drum", "drum", "iron_grey", "tyre"]), r, 8 if self.lod == 0 else 5)

    def dish(self, x, y, z, r):
        if self.lod: return
        self.post(x, y, z, z + .7, t=.02); t = r.uniform(-.6, .6); n = (math.sin(t), -math.cos(t)); u = (math.cos(t), math.sin(t)); g = self.uv("iron_cream", .5, .5, r)
        p = [(x + n[0] * .1 + u[0] * .36 * math.cos(k * math.pi / 3), y + n[1] * .1 + u[1] * .36 * math.cos(k * math.pi / 3), z + .8 + .36 * math.sin(k * math.pi / 3)) for k in range(6)]; c = (x, y, z + .72)
        for k in range(6): self.m.tri(p[k], p[(k + 1) % 6], c, g[:3]); self.m.tri(p[(k + 1) % 6], p[k], c, g[:3])

    def steel(self, x, y, z, r):
        """A column that waits for the next floor, with its bars sticking out."""
        if self.lod == 2: return
        self.post(x, y, z, z + r.uniform(.4, 1.1), "concrete", .11)
        if self.lod == 0:
            for dx, dy in ((-.06, -.06), (.06, .06), (.06, -.06)): self.k.cylinder(self.m, (x + dx, y + dy), .015, z, z + 1.7 + r.uniform(-.2, .3), "iron_rust", r, 3, False)

    def on_top(self, x0, x1, y0, y1, z, r):
        """What stands on a flat roof."""
        w = x1 - x0
        if r.random() < .75: self.tank(x0 + .6 if r.random() < .5 else x1 - .6, y1 - .5, z, r)
        if r.random() < .6: self.dish(r.uniform(x0 + .4, x1 - .4), y0 + .3, z, r)
        ym = y0 + (y1 - y0) * r.uniform(.3, .6)
        for x in (x0 + .1, x1 - .1): self.post(x, ym, z, z + 1.8, t=.035)
        self.washing((x0 + .1, ym), (x1 - .1, ym), z + 1.7, r)

    def mat(self, fl): return self.ground if fl == 0 else self.upper[(fl - 1) % 4]

    def first(self): return "store" if self.store else "door"

    # ── the kinds ──

    def stack(self, x0, x1, y0, y1, a, b, front=None):
        for fl in range(a, b): self.vol(f"v{x0:.1f}{fl}", x0, x1, y0, y1, fl * FLOOR, (fl + 1) * FLOOR, self.mat(fl), front or (self.first() if fl == 0 else "window"), fl == 0 or self.mat(fl).startswith("paint"))

    def deck(self):
        """Flat roof used as a terrace, with a shack on the back of it."""
        w, d, n = self.w / 2, self.d / 2, self.floors - 1; r = self.rnd("deck"); self.stack(-w, w, -d, d, 0, n); z = n * FLOOR
        self.slab(-w, w, -d - .3, d, z); solid = r.choice([None, "block", self.ground]); y = -d + self.d * r.uniform(.42, .55); x = (-w, w * .25) if r.random() < .5 else (-w * .25, w)
        self.rail((-w, -d - .3), (w, -d - .3), z, r, solid); self.rail((w, -d - .3), (w, d), z, r, solid); self.rail((-w, d), (-w, -d - .3), z, r, solid)
        self.vol("top", x[0], x[1], y, d, z, z + 2.15, self.mat(n), "door"); self.shed(x[0], x[1], y, d, z + 2.15, r.choice("bflr"))
        self.on_top(-w + .1, w - .1, -d, y - .1, z, r); self.pots((-w + .2, -d - .3), (w - .2, -d - .3), z + (.8 if solid else .02), r)

    def overhang(self):
        """Upper floors that stand out over the lane on struts."""
        w, d, n = self.w / 2, self.d / 2, max(2, self.floors); r = self.rnd("over"); o = r.uniform(.6, .95)
        self.stack(-w + .1, w - .1, -d + o, d, 0, 1); z = FLOOR; self.stack(-w, w, -d, d, 1, n)
        if self.lod < 2:
            self.m.quad((-w, d, z - .01), (w, d, z - .01), (w, -d, z - .01), (-w, -d, z - .01), self.uv("wood"))
            for x in (-w + .12, 0, w - .12) if self.lod == 0 else (): self.post(x, -d + .1, 0, z, t=.05)
        z = n * FLOOR
        if r.random() < .5: self.gable(-w, w, -d, d, z, r.choice("xy"))
        else: self.shed(-w, w, -d, d, z, r.choice("bfb"))
        if n > 2: s = self.side((-w, -d), (w, -d)); self.awning(s, 0, s.len, 2 * FLOOR + .1, .6, r)
        self.washing((-w + .2, -d - .25), (w * r.uniform(.2, .9), -d - .25), z - .6 - (FLOOR if n > 2 and r.random() < .5 else 0), r)

    def step(self):
        """Two builders, two heights: a tall narrow part and a lower one that stands back."""
        w, d, n = self.w / 2, self.d / 2, max(2, self.floors); r = self.rnd("step"); f = r.uniform(-.15, .2) * self.w; left = r.random() < .5; back = r.uniform(.5, 1.1)
        tall, low = ((-w, f), (f, w)) if left else ((f, w), (-w, f)); m = max(1, n - r.choice([1, 1, 2]))
        self.stack(*tall, -d, d, 0, n); self.shed(*tall, -d, d, n * FLOOR, r.choice("bfb" + ("l" if left else "r")))
        keep = self.upper; self.upper = keep[1:] + keep[:1]; g = self.ground; self.ground = r.choice(SOLID); self.stack(*low, -d + back, d, 0, m, None); self.upper, self.ground = keep, g; z = m * FLOOR
        if r.random() < .5:
            self.slab(*low, -d + back, d, z); a = (low[0], -d + back); b = (low[1], -d + back); self.rail(a, b, z, r); self.washing((low[0] + .1, -d + back + .7), (low[1] - .1, -d + back + .7), z + 1.7, r); self.tank((low[0] + low[1]) / 2, d - .6, z, r)
        else: self.shed(*low, -d + back, d, z, "f", self.roof2)
        if self.lod == 0 and r.random() < .6: self.k.cylinder(self.m, (sum(low) / 2 + .4, -d + back - .3), .28, 0, .85, "drum", r, 8)

    def balcony(self):
        """Real balconies: the upper front walls stand back, with a floor and a railing before them."""
        w, d, n = self.w / 2, self.d / 2, max(2, self.floors); r = self.rnd("balc"); b = r.uniform(.9, 1.2); self.stack(-w, w, -d + .25, d, 0, 1)
        for fl in range(1, n):
            z = fl * FLOOR; self.slab(-w, w, -d, d if fl == 1 else -d + b + .1, z, r.choice(["concrete", "planks"])); solid = r.choice([None, None, "planks", "paint_mint", "iron_blue"])
            self.vol(f"b{fl}", -w, w, -d + b, d, z, z + FLOOR, self.mat(fl), r.choice(["door", "window"])); self.rail((-w, -d + .03), (w, -d + .03), z, r, solid); self.rail((w, -d), (w, -d + b), z, r, solid); self.rail((-w, -d + b), (-w, -d), z, r, solid)
            for x in (-w + .07, w - .07): self.post(x, -d + .1, z, z + FLOOR)
            if r.random() < .6: self.washing((-w + .15, -d + .3), (w - .15, -d + .3), z + 1.95, r)
            else: self.pots((-w + .1, -d + .03), (w - .1, -d + .03), z + .05, r)
        self.shed(-w, w, -d, d, n * FLOOR, r.choice("bf"), rise=r.uniform(.3, .55))

    def stairs(self):
        """Outside stairs up the front to a landing."""
        w, d, n = self.w / 2, self.d / 2, max(2, self.floors); r = self.rnd("stairs"); y = -d + 1.0; left = r.random() < .5; k = -1 if left else 1
        self.stack(-w, w, y, d, 0, 1); self.stack(-w, w, y, d, 1, n, "window"); z = FLOOR; x0, x1 = -k * (w - .2), k * (w - 1.5)   # foot, head
        g, back = self.uv("planks", .9, 3, r), self.uv("dark"); a, b = (-d + .05, y - .05)
        q = [(x0, a, .05), (x1, a, z), (x1, b, z), (x0, b, .05)]
        if k < 0: q = [q[1], q[0], q[3], q[2]]
        self.m.quad(*q, g)
        if self.lod < 2:
            self.m.quad(*[(p[0], p[1], p[2] - .14) for p in q[::-1]], back); e0, e1 = min(x1, k * w), max(x1, k * w); self.slab(e0, e1, -d, y, z, "planks", .1); self.rail((e0, -d + .03), (e1, -d + .03), z, r)
            h = self.uv("wood")
            for o in (0, .02):
                p = [(x0, a + o, .8), (x1, a + o, z + .85), (x1, a + o, z + .77), (x0, a + o, .72)]; self.m.quad(*(p if (k < 0) == (o == 0) else p[::-1]), h)
            self.post(k * (w - .1), -d + .1, 0, z); self.post(x1, -d + .1, 0, z)
            s = self.side((-w, y), (w, y)); dx = s.len - 1.15 if k > 0 else .15; s.panel(self.m, dx, dx + .95, z, z + 2.1, self.uv(DOORS[r.randint(0, 3)]), .07)
        z = n * FLOOR
        if r.random() < .5: self.gable(-w, w, y, d, z, r.choice("xy"))
        else: self.shed(-w, w, y, d, z, r.choice("bflr"))

    def tower(self):
        """Every floor a little different from the one below: in, out, askew."""
        w, d, n = self.w / 2, self.d / 2, max(3, self.floors); r = self.rnd("tower"); z = 0; box = (-w + .25, w - .25, -d + .35, d)
        for fl in range(n):
            z = fl * FLOOR; self.vol(f"t{fl}", *box, z, z + FLOOR, self.mat(fl), self.first() if fl == 0 else "window", fl == 0); old = box
            if fl < n - 1:
                box = (max(-w, old[0] + r.uniform(-.3, .55)), min(w, old[1] + r.uniform(-.55, .3)), max(-d, old[2] + r.uniform(-.4, .5)), d); z += FLOOR
                u = (min(box[0], old[0]), max(box[1], old[1]), min(box[2], old[2]), d); self.slab(*u, z, r.choice(["concrete", "planks"]), .14)
                if box[2] - old[2] > .3: self.rail((u[0], u[2] + .03), (u[1], u[2] + .03), z, r)
                elif r.random() < .5: s = self.side((box[0], box[2]), (box[1], box[2])); self.awning(s, 0, s.len, z, .55, r)
        self.shed(*box, n * FLOOR, r.choice("bflr"))
        self.washing((old[0] + .1, old[2] - .12), (old[1] - .1, old[2] - .12), FLOOR * r.randint(1, n - 1) + 1.6, r)

    def unfinished(self):
        """Hollow blocks and a slab; the next floor is columns and a sheet of tarpaulin, for now."""
        w, d, n = self.w / 2, self.d / 2, max(1, self.floors - 1); r = self.rnd("raw"); g = self.ground; self.ground = "block"
        for fl in range(n): self.vol(f"u{fl}", -w, w, -d, d, fl * FLOOR, (fl + 1) * FLOOR, "block" if fl < 2 else "concrete", self.first() if fl == 0 else "window", True)
        self.ground = g; z = n * FLOOR; self.slab(-w - .05, w + .05, -d - .25, d, z)
        for x in (-w + .15, w - .15):
            for y in (-d + .15, d - .15): self.steel(x, y, z, r)
        c = [(-w, -d), (w, -d), (w, d), (-w, d)]
        for k in r.sample(range(4), 2): s = self.side(c[k], c[(k + 1) % 4]); h = r.uniform(.5, 1.2); s.panel(self.m, 0, s.len, z, z + h, self.uv("block", s.len, h, r)); self.m.quad(s.at(s.len, z, -.1), s.at(0, z, -.1), s.at(0, z + h, -.1), s.at(s.len, z + h, -.1), self.uv("block", s.len, h, r))
        x = r.uniform(-.2, .3) * self.w; y0 = -d + self.d * .3; f = self.k.two if self.lod == 0 else lambda m, *a: m.quad(*a)
        f(self.m, (x - 1.4, y0, z + 1.75), (x + 1.5, y0 - .1, z + 1.6), (x + 1.5, d, z + 2.1), (x - 1.4, d, z + 2.2), self.uv("tarp"))
        for q in ((x - 1.35, y0 + .05, 1.75), (x + 1.45, y0, 1.6), (x + 1.45, d - .1, 2.1), (x - 1.35, d - .1, 2.2)): self.post(q[0], q[1], z, z + q[2], t=.035)
        self.washing((-w + .2, -d + .15), (w - .2, -d + .15), z + 1.35, r)

    def low(self):
        """One floor and a loft under a steep roof, with a porch."""
        w, d = self.w / 2, self.d / 2; r = self.rnd("low"); p = r.uniform(.8, 1.2); z = FLOOR; self.vol("l0", -w, w, -d + p, d, 0, z, self.ground, self.first(), True); up = r.uniform(.5, 1.1) if self.floors < 2 else FLOOR
        self.vol("l1", -w, w, -d + p, d, z, z + up, self.upper[0], "window" if up > 1.8 else "none"); self.gable(-w, w, -d + p, d, z + up, "y" if r.random() < .6 else "x", rise=r.uniform(1.1, 1.6))
        f = self.k.two if self.lod == 0 else lambda m, *a: m.quad(*a)
        f(self.m, (-w, -d, z - .35), (w, -d, z - .35), (w, -d + p, z + .05), (-w, -d + p, z + .05), self.uv(self.roof2, self.w, p, r))
        for x in (-w + .1, w - .1): self.post(x, -d + .1, 0, z - .35)
        if r.random() < .6: self.washing((-w + .15, -d + .15), (w * .6, -d + .15), 1.85, r)


def varied(kit, m, lod, cx, cy, w, d, angle, floors, seed, kind=None, lane=True, store=False):
    """Adds one house to a mesh, turned and moved to its plot."""
    r = random.Random(seed)
    if kind is None: kind = r.choice([k for k in KINDS if (k == "low") == (floors == 1) and (floors > 2 or k != "tower") or k == "unfinished" and floors > 1])
    one = House(kit, lod, w, d, floors, kind, seed, lane, store).m; ca, sa = math.cos(angle), math.sin(angle); i = len(m.v)
    m.v += [(cx + x * ca - y * sa, cy + x * sa + y * ca, z) for x, y, z in one.v]; m.f += [tuple(k + i for k in f) for f in one.f]; m.uv += one.uv
