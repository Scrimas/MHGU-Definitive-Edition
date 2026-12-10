"""recolour_em021_01.py : Emerald Congalala's body albedo at GU's size, for build_em021_01_arc.py: its own 4U colours with
GU Congalala's painted detail (tools/recolour_gu.py recolour(); the user's choice 2026-12-05 "4U-Form, scharf": the 4U
model with its crest, GU's sharpness).

  recolour_em021_01.py PNG     write a preview (4U picture | result, at 1024) and print the numbers

Premises (C, 2026-12-05): GU em021_00_01_BM (1024) is in the 4U atlas layout (its luminance at 256 vs 4U em017_01_BM r
0.957), and 4U em018_01_BM is em017's atlas recoloured (r 0.826): the same islands, but Emerald paints new patterns in some
of them (the pale belly band, extra mushroom pictures, its fur stripes). So the 4U colour is read texel for texel (lightly
blurred against 4U's ETC1 block noise, bilinear up to 1024) and multiplied by GU's detail, EXCEPT where its 4U picture has
structure em017's has not (guard()): there GU's detail belongs to another painting, and the result is its own 4U picture
(bicubic at 1024), feathered in. The mask is built from the two 4U pictures' high-pass luminance over 8-texel windows:
a window counts as Emerald's own where the two correlate below GUARD_R and its own detail is not flat. GU's alpha (its
specular mask in the BM) is kept, as recolour() does.
"""
import os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import paths
sys.path.insert(0, paths.GU_PY)
import arcpack, recolour_gu, tex

T_TEX = 0x241F5DEB
GU_ARC = '/nativeNX/arc/enemy/em021_00.arc'
GU_BM = 'enemy\\em021\\em021_00\\mod\\em021_00_01_BM'
BM_17 = ('em017', 'enemy\\em017\\mod\\em017_01_BM')
BM_18 = ('em018', 'enemy\\em018\\mod\\em018_01_BM')
LAYOUT_MIN = 0.9                 # GU vs 4U em017 luminance at 256
WIN = 8                          # guard window, 4U texels
GUARD_R = 0.5                    # high-pass correlation below this: Emerald's own painting
FLAT = 3.0                       # high-pass std below this (both pictures): no structure to judge, GU's detail kept


def tex4u(em, path):
    S = {p: d for p, t, d in arcpack.read(open(os.path.join(ROOT, 'dump/romfs/data/%s.arc' % em), 'rb').read())[1]
         if t == T_TEX}
    return tex.decode(S[path])


def corr(x, y):
    x = x - x.mean(); y = y - y.mean()
    d = np.sqrt((x * x).sum() * (y * y).sum())
    return float((x * y).sum() / d) if d else 1.0


def guard(t17, t18):
    """(256 x 256 mask 0..1 of Emerald's own painting, windows flagged)"""
    hp = lambda t: recolour_gu.luma(t.astype(np.float64)) - recolour_gu.blur(recolour_gu.luma(t.astype(np.float64)), 1.5)
    a, b = hp(t17), hp(t18)
    H, W = a.shape
    m = np.zeros((H // WIN, W // WIN))
    for i in range(H // WIN):
        for j in range(W // WIN):
            p, q = a[i * WIN:(i + 1) * WIN, j * WIN:(j + 1) * WIN], b[i * WIN:(i + 1) * WIN, j * WIN:(j + 1) * WIN]
            if q.std() < FLAT and p.std() < FLAT: continue
            m[i, j] = corr(p, q) < GUARD_R
    full = np.kron(m, np.ones((WIN, WIN)))
    return np.clip(recolour_gu.blur(full, 2.0) * 1.5, 0, 1), int(m.sum()), m.size


def build(rom, notes):
    from PIL import Image
    g = tex.decode({p: d for p, t, d in arcpack.read(rom.read(GU_ARC))[1] if t == T_TEX}[GU_BM])
    t17, t18 = tex4u(*BM_17), tex4u(*BM_18)
    gl = np.asarray(Image.fromarray(np.ascontiguousarray(g[..., :3])).convert('L').resize(t17.shape[1::-1],
                                                                                            Image.BILINEAR), np.float64)
    r = corr(gl, recolour_gu.luma(t17.astype(np.float64)))
    assert r >= LAYOUT_MIN, ('GU Congalala\'s albedo is not in the 4U layout', r)
    H, W = g.shape[:2]
    c4 = np.stack([recolour_gu.blur(t18[..., k], 0.5) for k in range(3)], -1)
    v, u = np.meshgrid((np.arange(H) + 0.5) / H, (np.arange(W) + 0.5) / W, indexing='ij')
    colour = recolour_gu.sample(c4, u.ravel(), v.ravel()).reshape(H, W, 3)
    sharp = recolour_gu.recolour(g, colour, W / t18.shape[1])
    mask, n, of = guard(t17, t18)
    m = np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), np.float64)[..., None] / 255
    own = np.asarray(Image.fromarray(np.ascontiguousarray(t18[..., :3])).resize((W, H), Image.BICUBIC), np.float64)
    out = sharp.copy()
    out[..., :3] = np.clip(np.round(sharp[..., :3] * (1 - m) + own * m), 0, 255).astype(np.uint8)
    notes.append('body albedo: its 4U colours x GU Congalala\'s detail at %d x %d (layout r %.3f vs em017), its own 4U '
                 'picture where it paints what em017 does not (%d of %d 8-texel windows)' % (W, H, r, n, of))
    return {'em021_00_01_BM': out}


if __name__ == '__main__':
    from PIL import Image
    from romfs import RomFS
    notes = []
    img = build(RomFS(paths.GU_ROMFS), notes)['em021_00_01_BM']
    t18 = tex4u(*BM_18)
    up = np.asarray(Image.fromarray(np.ascontiguousarray(t18[..., :3])).resize((1024, 1024), Image.NEAREST))
    Image.fromarray(np.concatenate([up, img[..., :3]], 1)).save(sys.argv[1])
    print('\n'.join(notes))
