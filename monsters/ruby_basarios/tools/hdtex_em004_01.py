"""hdtex_em004_01.py : Ruby Basarios' HD albedo maps (0.5.2) -> dump/converted/em039/hd/hd_01_BM.png, hd_02_BM.png (RGBA,
GU size). Game data: never committed (dump/). Read by tools/build_em004_01_arc.py.

Per texel: GU em004_00's own HD Basarios map (1024 px) where 4U Ruby (em039) equals 4U Basarios (em038), else a Lanczos
x4 of Ruby's 4U map (his unique parts: red crystals, his eye, his rock tone, the wing gems). C: GU's em004_00_01/02_BM are
4U em038's layout at 4x (downscaled, they correlate 0.93 / 0.87 per channel with em038's), so the two line up texel for texel.
  - mask (4U res): max-channel difference of the two 4U maps after a 1.2 px blur > THRESH, opened / closed, +1 texel;
    plus (GU res) every texel of GU's Basarios-blue gems (his are red); blended with a FEATHER px edge.
  - alpha: 01 = Ruby's 4U alpha upscaled (his koseki material's specular mask); 02 = the grass cutout, GU's where shared.
0.5.9: Lanczos, not Real-ESRGAN (approved from previews on 2026-11-30): the step needs nothing outside the repo's Python
dependencies, and every machine builds the same bytes.

  hdtex_em004_01.py            build both maps from the game's dumps
"""
import os, sys
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(MON))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import paths
sys.path.insert(0, paths.GU_PY)
from romfs import RomFS
import arcpack, tex

OUT = os.path.join(ROOT, 'dump', 'converted', 'em039', 'hd')
TEX = 0x241F5DEB
KEYS = ('01_BM', '02_BM')
THRESH, OPEN, CLOSE, FEATHER = 30, 3, 5, 6


def textures(arc_bytes):
    return {n.split('\\')[-1]: d for n, t, d in arcpack.read(arc_bytes)[1] if t == TEX}


def unique_mask(r, b):
    blur = lambda a: np.asarray(Image.fromarray(a[..., :3]).filter(ImageFilter.GaussianBlur(1.2)), int)
    d = np.abs(blur(r) - blur(b)).max(-1)
    m = Image.fromarray(((d > THRESH) * 255).astype(np.uint8))
    m = m.filter(ImageFilter.MinFilter(OPEN)).filter(ImageFilter.MaxFilter(OPEN))
    m = m.filter(ImageFilter.MaxFilter(CLOSE)).filter(ImageFilter.MinFilter(CLOSE))
    return m.filter(ImageFilter.MaxFilter(3))


def build(k, r, b, g):
    H, W = g.shape[:2]
    assert r.shape == b.shape and (H, W) == (4 * r.shape[0], 4 * r.shape[1]), (k, r.shape, b.shape, g.shape)
    up = np.asarray(Image.fromarray(r[..., :3]).resize((W, H), Image.Resampling.LANCZOS), np.float32)
    ua = np.asarray(Image.fromarray(r[..., 3]).resize((W, H), Image.Resampling.LANCZOS), np.float32)
    gf = g.astype(np.float32)
    blue = Image.fromarray((((gf[..., 2] > gf[..., 0] + 30) & (gf[..., 2] > gf[..., 1] + 20)) * 255).astype(np.uint8))
    m4 = unique_mask(r, b)
    mh = np.maximum(np.asarray(m4.resize((W, H), Image.BILINEAR)), np.asarray(blue.filter(ImageFilter.MaxFilter(9))))
    m = np.asarray(Image.fromarray(mh).filter(ImageFilter.GaussianBlur(FEATHER)), np.float32)[..., None] / 255
    rgb = gf[..., :3] * (1 - m) + up * m
    a = ua if k == '01_BM' else gf[..., 3] * (1 - m[..., 0]) + ua * m[..., 0]
    hd = np.dstack([rgb, a]).clip(0, 255).astype(np.uint8)
    print('%s: %dx%d, Ruby-only share %.1f%% (4U res)' % (k, W, H, 100 * (np.asarray(m4) > 127).mean()))
    return hd


def main():
    R = RomFS(paths.GU_ROMFS)
    gu = textures(R.read('/nativeNX/arc/enemy/em004_00.arc'))
    e39 = textures(open(os.path.join(ROOT, 'dump/romfs/data/em039.arc'), 'rb').read())
    e38 = textures(open(os.path.join(ROOT, 'dump/romfs/data/em038.arc'), 'rb').read())
    os.makedirs(OUT, exist_ok=True)
    for k in KEYS:
        hd = build(k, tex.decode(e39['em039_' + k]), tex.decode(e38['em038_' + k]), tex.decode(gu['em004_00_' + k]))
        p = os.path.join(OUT, 'hd_%s.png' % k)
        Image.fromarray(hd).save(p)
        print('wrote', p)


if __name__ == '__main__':
    main()
