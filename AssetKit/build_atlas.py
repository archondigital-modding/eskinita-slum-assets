"""Eskinita asset kit, step 1: one shared 2048 atlas for every building.

Photo-like parts are cut from Jon's own front-view reference art in source/; corrugated iron is generated (a perfect wave
gives a clean normal map). Writes atlas/ESKAtlas_{BaseColor,Normal,MaskMap}.png and atlas/atlas.json.

Ad boards: the kit has fixed slots; ads/ holds a picture for each (ad_wide1.jpg ...). Those are third-party advertisements, see
LICENSE.md. For made-up signs without any brand run:  python build_atlas.py --plain
RealVision (optional): with --realvision FOLDER, where FOLDER is a download of github.com/MiguelRita/RealVision-Decals, four of its
textures weather the walls, roofs and slabs. The pack is not in this repository: it names Google imagery among its sources.

QR board on the stores: QR_LINK below. --mock-qr makes one that only says it is a mock. my_qr.png next to this script wins over
both; do not use a QR Ph code there: it holds your account or mobile number in plain text, for everyone who gets the mod.
--realvision writes atlas_local/ instead. That folder is for your own game only: it is in .gitignore on purpose.
Mask map channels as CS2 reads them: R metallic, G coat, B unused, A smoothness.
"""
import json, math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SIZE, PAD = 2048, 6
rng = np.random.default_rng(1206)

# name: (file, crop box in the 1024 px art, size in the atlas, real width in metres, metallic, smoothness)
CROPS = {
    "ply1": ("d315ed", (408, 290, 553, 380), (448, 300), 2.4, 0, .18), "ply2": ("07b554", (386, 548, 510, 640), (400, 300), 2.0, 0, .18),
    "ply3": ("812494", (345, 215, 480, 330), (352, 300), 1.8, 0, .15), "block": ("3472e1", (200, 763, 420, 872), (512, 256), 2.2, 0, .12),
    "concrete": ("601ab0", (304, 263, 495, 350), (448, 208), 2.4, 0, .15), "planks": ("bf2a3d", (289, 745, 437, 850), (352, 250), 1.6, 0, .15),
    "tarp": ("07b554", (556, 252, 706, 350), (320, 210), 1.8, 0, .4),
    "store1": ("601ab0", (330, 655, 702, 948), (456, 360), 2.8, 0, .25), "store2": ("f521a0", (296, 696, 603, 966), (408, 360), 2.6, 0, .25),
    "laundry": ("5d4eec", (404, 545, 600, 660), (330, 194), 1.8, 0, .1),
    "plants": ("d315ed", (339, 538, 680, 668), (400, 152), 2.4, 0, .15),
    "door1": ("5219c2", (583, 607, 709, 899), (120, 278), .95, 0, .15), "door2": ("812494", (199, 603, 374, 966), (134, 278), 1.0, 0, .15),
    "door3": ("d315ed", (344, 739, 454, 948), (146, 278), .95, 0, .15), "door4": ("f521a0", (616, 734, 743, 938), (172, 278), 1.1, 0, .2),
    "win1": ("07b554", (387, 432, 503, 536), (170, 152), 1.15, 0, .35), "win2": ("07b554", (564, 428, 661, 527), (150, 152), 1.0, 0, .35),
    "win3": ("601ab0", (357, 156, 471, 255), (175, 152), 1.2, 0, .35), "win4": ("812494", (484, 208, 622, 343), (156, 152), 1.1, 0, .35),
    "win5": ("d315ed", (506, 734, 624, 840), (170, 152), 1.15, 0, .35), "win6": ("3472e1", (268, 255, 413, 397), (156, 152), 1.2, 0, .35),
    "win7": ("5219c2", (397, 607, 506, 722), (144, 152), 1.0, 0, .35), "winac": ("f521a0", (348, 156, 473, 324), (150, 200), 1.15, 0, .3),
    "sign_parking": ("sign_12", None, (180, 126), 1.0, 0, .3), "sign_utang": ("sign_3", None, (180, 126), .9, 0, .3),
}
# slot: (atlas size, width in metres, lines on the plain board, background, text)
ADS = {"ad_wide1": ((300, 135), 2.4, ("CASH IN",), (24, 92, 190), (255, 255, 255)), "ad_wide2": ((300, 135), 2.4, ("PADALA",), (30, 120, 96), (255, 255, 255)),
       "ad_wide3": ((300, 150), 2.4, ("BAYAD BILLS", "DITO NA"), (245, 245, 240), (28, 64, 150)), "ad_wide4": ((300, 135), 2.2, ("LOAD", "24 ORAS"), (246, 198, 40), (160, 24, 28)),
       "ad_wide5": ((300, 135), 2.2, ("ICE  •  YELO",), (206, 232, 244), (20, 80, 150)), "ad_wide6": ((300, 168), 2.4, ("MERYENDA", "TURON  •  BANANA CUE"), (120, 34, 30), (255, 232, 180)),
       "ad_load": ((214, 152), 1.3, ("LOAD NA", "DITO!"), (18, 34, 120), (255, 255, 255)), "ad_cash": ((214, 152), 1.3, ("CASH IN /", "CASH OUT"), (250, 250, 250), (20, 60, 180)),
       "ad_tall": ((122, 152), 1.0, ("ROOM", "FOR", "RENT"), (250, 250, 246), (30, 30, 30))}
FLAT = {"dark": ((26, 23, 21), 0, .1), "wood": ((104, 82, 62), 0, .15), "drum": ((36, 84, 158), 0, .5), "tyre": ((38, 37, 36), 0, .15),
        "slab": ((136, 131, 122), 0, .12), "edge": ((126, 118, 110), .5, .3), "jug": ((176, 58, 46), 0, .5), "wire": ((22, 22, 22), 0, .3)}


def noise(w, h, cell):
    small = rng.random((h // cell + 2, w // cell + 2)).astype(np.float32)
    return np.asarray(Image.fromarray((small * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255


def fractal(w, h, cell):
    return (noise(w, h, cell) * .55 + noise(w, h, max(2, cell // 3)) * .3 + noise(w, h, max(2, cell // 9)) * .15)


def ad(name, size, lines, bg, fg):
    """The picture in ads/, or a plain painted board."""
    if "--plain" not in sys.argv:
        for ext in ("jpg", "jpeg", "png"):
            if os.path.exists(f"{HERE}/ads/{name}.{ext}"):
                return np.asarray(Image.open(f"{HERE}/ads/{name}.{ext}").convert("RGB").resize(size, Image.LANCZOS), np.float32)
    w, h = size[0] * 3, size[1] * 3
    im = Image.new("RGB", (w, h), bg); d = ImageDraw.Draw(im)
    fit = min(h * .8 / len(lines) * .8, 400)
    while max(FONT(int(fit)).getlength(x) for x in lines) > w * .88: fit *= .95
    for i, x in enumerate(lines): d.text((w / 2, h * (i + .5) / len(lines) * .9 + h * .05), x, font=FONT(int(fit)), fill=fg, anchor="mm")
    d.rectangle((6, 6, w - 7, h - 7), outline=fg, width=6)
    return np.clip(np.asarray(im.resize(size, Image.LANCZOS), np.float32) * (.78 + .32 * fractal(size[0], size[1], 40))[..., None], 0, 255)


QR_LINK = "Salamat! Mock QR only. No payment here."


def qr(size=208):
    own = f"{HERE}/my_qr.png"
    im = Image.new("RGB", (size, size), (255, 255, 255))
    if os.path.exists(own): im.paste(Image.open(own).convert("RGB").resize((size - 8, size - 8), Image.LANCZOS), (4, 4))
    else:
        import qrcode
        q = qrcode.QRCode(border=0, box_size=1, error_correction=qrcode.constants.ERROR_CORRECT_H); q.add_data("Salamat! Mock QR only. No payment here." if "--mock-qr" in sys.argv else QR_LINK); q.make(fit=True)
        c = q.make_image().convert("L"); k = (size - 24) // c.width
        im.paste(c.resize((c.width * k,) * 2, Image.NEAREST), ((size - c.width * k) // 2,) * 2)
    return np.asarray(im, np.float32)


def FONT(size):
    try: return ImageFont.truetype("DejaVuSans-Bold.ttf", size)
    except OSError:
        try: return ImageFont.truetype("arialbd.ttf", size)
        except OSError: return ImageFont.load_default(size)


REALVISION = None
if "--realvision" in sys.argv:
    k = sys.argv.index("--realvision") + 1
    if k >= len(sys.argv) or sys.argv[k].startswith("--"): sys.exit("--realvision needs the folder of the RealVision-Decals download.")
    REALVISION = sys.argv[k]
RV_FILES = {"Cobble027": "CustomSurfaces/Rock/Cobble 027", "Graff05": "CustomDecals/Ground/Graff - 05",
            "Texture114RoofRust": "CustomDecals/Ground/Texture114 - Roof Rust", "Texture147MuddyStain": "CustomDecals/Ground/Texture147 - Muddy Stain"}


def rv(name, size=None):
    if REALVISION is None: return None
    p = f"{REALVISION}/{RV_FILES[name]}/_BaseColorMap.png"
    if not os.path.exists(p): sys.exit(f"Not in the RealVision folder: {p}")
    im = Image.open(p).convert("RGBA")
    return np.asarray(im.resize(size, Image.LANCZOS) if size else im, np.float32)


def weather(a, name, strength, tile=1):
    """Lays a stain texture over a material: darkens where the stain is opaque and dark."""
    h, w = a.shape[:2]; s = rv(name, (w, h))
    if s is None: return a
    lum = s[..., :3].mean(-1) / 255; lum = lum / max(.05, np.median(lum[s[..., 3] > 40]) if (s[..., 3] > 40).any() else .5)
    k = 1 - (s[..., 3] / 255) * strength * np.clip(1.15 - lum * .55, 0, 1)
    return np.clip(a * k[..., None], 0, 255)


def slab_texture(size=(300, 260)):
    """Cracked concrete ground."""
    s = rv("Cobble027", size)
    if s is not None: return np.clip(s[..., :3] * 1.02, 0, 255)
    w, h = size; a = np.array((138, 133, 124), np.float32)[None, None] * (.78 + .44 * fractal(w, h, 60))[..., None]
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); g = random.Random(5)
    for _ in range(9):
        x, y, t = g.uniform(0, w), g.uniform(0, h), g.uniform(0, 6.3)
        for _ in range(g.randint(6, 16)):
            t += g.uniform(-.6, .6); x2, y2 = x + math.cos(t) * 11, y + math.sin(t) * 11; d.line((x, y, x2, y2), fill=(74, 70, 64), width=1); x, y = x2, y2
    return np.asarray(im, np.float32)


def graffiti(size=(420, 208)):
    """A plastered wall with tags; without the pack, faded paint and an old notice in our own words."""
    base = np.asarray(Image.open(f"{HERE}/source/601ab0.jpg").convert("RGB").crop((304, 263, 495, 350)).resize(size, Image.LANCZOS), np.float32)
    s = rv("Graff05", size)
    if s is not None: k = s[..., 3:] / 255 * .85; return base * (1 - k) + s[..., :3] * k
    im = Image.fromarray(base.astype(np.uint8)); d = ImageDraw.Draw(im)
    d.text((size[0] / 2, size[1] * .34), "BAWAL UMIHI DITO", font=FONT(34), fill=(150, 36, 30), anchor="mm"); d.text((size[0] / 2, size[1] * .66), "MULTA  \u20b1500", font=FONT(30), fill=(150, 36, 30), anchor="mm")
    return np.asarray(im, np.float32) * (.8 + .3 * fractal(size[0], size[1], 30))[..., None]


def corrugated(base, rust, w=496, h=256, waves=31):
    """Iron sheet: wave along x, sheets lapped every 80 cm, rust that runs down from the laps."""
    x = np.arange(w) / w * waves * 2 * np.pi
    shade = (.80 + .20 * np.sin(x))[None, :].repeat(h, 0)
    n = fractal(w, h, 34)
    streak = np.asarray(Image.fromarray((fractal(w, h, 14) * 255).astype(np.uint8)).resize((w, 12)).resize((w, h), Image.BICUBIC), np.float32) / 255
    amount = np.clip((n * .6 + streak * .55 - (1 - rust)) * 3.2, 0, .85)[..., None]
    col = np.array(base, np.float32)[None, None] * (.86 + .28 * fractal(w, h, 60))[..., None]
    rusty = np.array((122, 80, 58), np.float32) * (.6 + .75 * fractal(w, h, 18))[..., None]
    img = (col * (1 - amount) + rusty * amount) * shade[..., None]
    for lap in range(0, h, 85):
        img[lap:lap + 3] *= .55; img[lap + 3:lap + 9] *= .85
    for k in range(0, w, 124):
        img[:, k:k + 2] *= .7
    nx = -np.cos(x)[None, :].repeat(h, 0) * .62
    return np.clip(img, 0, 255), nx, amount[..., 0]


PAINT = {"paint_pink": (198, 164, 152), "paint_mint": (164, 184, 168), "paint_blue": (152, 172, 184), "paint_yellow": (206, 190, 150), "paint_green": (136, 150, 122)}   # pale: the game deepens colours


def painted(base, size=(184, 126)):
    """Old house paint on plaster: faded, dirty at the foot, bare where it came off."""
    g = np.asarray(Image.open(f"{HERE}/source/601ab0.jpg").convert("RGB").crop((304, 263, 495, 350)).resize(size, Image.LANCZOS), np.float32)
    w, h = size; k = np.clip((fractal(w, h, 26) - .30) * 5, .3, 1)[..., None]; tone = g.mean(-1, keepdims=True) / g.mean()
    a = np.array(base, np.float32)[None, None] * tone * (.9 + .2 * fractal(w, h, 70))[..., None] * k + g * (1 - k)
    foot = 1 - .3 * np.clip((np.arange(h) / h - .72) * 3.5, 0, 1)[:, None, None] * (.5 + fractal(w, h, 20))[..., None]
    return np.clip(a * foot, 0, 255)


def cloth(kind, size=(48, 64)):
    """A piece of washing, seen flat."""
    w, h = size; a = np.zeros((h, w, 3), np.float32); y, x = np.mgrid[0:h, 0:w]
    if kind == 0: a[:] = (232, 230, 224)
    elif kind == 1: a[:] = (70, 98, 150); a[(y // 5) % 2 == 0] = (150, 164, 188)
    elif kind == 2: a[:] = (146, 58, 60); a[((x // 7) + (y // 7)) % 2 == 0] = (168, 78, 74)
    elif kind == 3: a[:] = (52, 70, 104)
    elif kind == 4: a[:] = (196, 170, 112)
    else: a[:] = (112, 128, 118)
    fold = .82 + .18 * np.sin(x / w * 17 + 1.4 * np.sin(y / h * 3))
    return np.clip(a * fold[..., None] * (.88 + .24 * fractal(w, h, 40))[..., None], 0, 255)


def main():
    parts = []
    for name, (f, box, size, metres, metal, smooth) in CROPS.items():
        im = Image.open(f"{HERE}/source/{f}.jpg").convert("RGB")
        if box: im = im.crop(box)
        im = im.resize(size, Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6, 70, 2))
        a = np.asarray(im, np.float32)
        if name in ("ply1", "ply2", "concrete", "block", "planks"): a = weather(a, "Texture147MuddyStain", .5)
        lum = np.asarray(im.convert("L").filter(ImageFilter.GaussianBlur(1)), np.float32) / 255
        gy, gx = np.gradient(lum)
        parts.append((name, a, -gx * 2.2, gy * 2.2, np.full(lum.shape, metal, np.float32), np.full(lum.shape, smooth, np.float32), metres))
    for name, base, rust in (("iron_grey", (158, 162, 164), .34), ("iron_old", (128, 126, 122), .5), ("iron_rust", (138, 122, 110), .74), ("iron_red", (164, 84, 68), .3),
                             ("iron_maroon", (112, 62, 62), .3), ("iron_teal", (92, 128, 126), .32), ("iron_blue", (92, 112, 142), .32), ("iron_cream", (204, 194, 172), .3)):
        a, nx, r = corrugated(base, rust); a = weather(a, "Texture114RoofRust", .38)
        parts.append((name, a, nx, np.zeros_like(nx), .75 * (1 - r), .42 - .3 * r, 2.4))
    for name, (size, metres, lines, bg, fg) in ADS.items():
        a = ad(name, size, lines, bg, fg); z = np.zeros(a.shape[:2], np.float32)
        parts.append((name, a, z, z, z, z + .3, metres))
    for name, a, metres in (("ground", slab_texture(), 5.0), ("graffiti", np.clip(graffiti(), 0, 255), 3.6)):
        l = np.asarray(Image.fromarray(a.astype(np.uint8)).convert("L").filter(ImageFilter.GaussianBlur(1)), np.float32) / 255; gy, gx = np.gradient(l); z = np.zeros(l.shape, np.float32)
        parts.append((name, a, -gx * 2, gy * 2, z, z + .12, metres))
    a = qr(); z = np.zeros(a.shape[:2], np.float32); parts.append(("qr", a, z, z, z, z + .3, .55))
    for name, base in PAINT.items():
        a = painted(base); z = np.zeros(a.shape[:2], np.float32); l = a.mean(-1) / 255; gy, gx = np.gradient(l); parts.append((name, a, -gx * 2, gy * 2, z, z + .2, 2.6))
    for k in range(6):
        a = cloth(k); z = np.zeros(a.shape[:2], np.float32); parts.append((f"cloth{k + 1}", a, z, z, z, z + .1, .7))
    font = FONT(46)
    for name, text, bg, fg in (("sign_store1", "SARI-SARI STORE", (206, 40, 36), (255, 246, 214)), ("sign_store2", "TINDAHAN", (240, 196, 36), (176, 28, 30)), ("sign_store3", "BIGASAN  •  LUTONG ULAM", (30, 104, 74), (250, 244, 220))):
        w = int(font.getlength(text)) + 40
        im = Image.new("RGB", (w, 70), bg); d = ImageDraw.Draw(im)
        d.rectangle((3, 3, w - 4, 66), outline=fg, width=3); d.text((20, 8), text, font=font, fill=fg)
        im = im.resize((int(w * .72), 50), Image.LANCZOS)
        a = np.asarray(im, np.float32) * (.72 + .4 * fractal(im.width, 50, 24))[..., None]
        z = np.zeros(a.shape[:2], np.float32)
        parts.append((name, np.clip(a, 0, 255), z, z, z + .1, z + .35, im.width / 150))
    for name, (c, metal, smooth) in FLAT.items():
        n = fractal(56, 56, 12)
        z = np.zeros((56, 56), np.float32)
        parts.append((name, np.array(c, np.float32)[None, None] * (.8 + .4 * n)[..., None], z, z, z + metal, z + smooth, .6))

    col = np.zeros((SIZE, SIZE, 3), np.float32) + 90; nor = np.zeros((SIZE, SIZE, 3), np.float32) + (0, 0, 1); mask = np.zeros((SIZE, SIZE, 4), np.float32)
    parts.sort(key=lambda p: (-p[1].shape[0], p[0]))
    free = [(0, 0, SIZE, SIZE)]; used = 0; rects = {}
    for name, a, nx, ny, metal, smooth, metres in parts:
        h, w = a.shape[:2]
        W2, H2 = w + 2 * PAD, h + 2 * PAD
        spot = next((s for s in free if s[2] >= W2 and s[3] >= H2), None)   # tallest first, so gaps stay useful
        if spot is None: sys.exit(f"atlas is full at {name}")
        free.remove(spot); x, y, fw, fh = spot
        free += [(x + W2, y, fw - W2, H2), (x, y + H2, fw, fh - H2)]; free.sort(key=lambda s: (s[3], s[1], s[0]))
        used = max(used, y + H2)
        e = lambda m: np.pad(m, ((PAD, PAD), (PAD, PAD)) + ((0, 0),) * (m.ndim - 2), mode="edge")   # bleed, so mips stay clean
        sl = np.s_[y:y + h + 2 * PAD, x:x + w + 2 * PAD]
        col[sl] = e(np.asarray(a))
        n = np.stack([e(nx), e(ny), np.ones((h + 2 * PAD, w + 2 * PAD), np.float32)], -1)
        nor[sl] = n / np.linalg.norm(n, axis=-1, keepdims=True)
        mask[sl] = np.stack([e(metal), np.zeros_like(e(metal)), np.zeros_like(e(metal)), e(smooth)], -1)
        rects[name] = dict(u0=(x + PAD) / SIZE, v0=1 - (y + PAD + h) / SIZE, u1=(x + PAD + w) / SIZE, v1=1 - (y + PAD) / SIZE, w=metres, h=metres * h / w)
    out = f"{HERE}/atlas_local" if REALVISION else f"{HERE}/atlas"
    os.makedirs(out, exist_ok=True)
    Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).save(f"{out}/ESKAtlas_BaseColor.png", optimize=True)
    Image.fromarray(np.clip(nor * 127.5 + 127.5, 0, 255).astype(np.uint8)).save(f"{out}/ESKAtlas_Normal.png", optimize=True)
    Image.fromarray(np.clip(mask * 255, 0, 255).astype(np.uint8), "RGBA").save(f"{out}/ESKAtlas_MaskMap.png", optimize=True)
    json.dump(rects, open(f"{out}/atlas.json", "w"), indent=1)
    if not REALVISION:   # for "Add RealVision.bat": where the parts that get extra wear sit, in pixels without their padding
        wear = {n: "stain" for n in ("ply1", "ply2", "concrete", "block", "planks")}; wear.update({n: "rust" for n in rects if n.startswith("iron_")}); wear["graffiti"] = "graffiti"
        os.makedirs(f"{HERE}/realvision", exist_ok=True)
        with open(f"{HERE}/realvision/regions.txt", "w", newline="\n") as f:
            for n, kind in wear.items(): r = rects[n]; f.write(f"{kind} {round(r['u0'] * SIZE)} {round((1 - r['v1']) * SIZE)} {round((r['u1'] - r['u0']) * SIZE)} {round((r['v1'] - r['v0']) * SIZE)}\n")
    print(f"{len(rects)} parts, used {used} of {SIZE} px")


main()
