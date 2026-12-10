"""build_dunes_night_ui.py : the in-quest maps of the night Dunes (4U m18) on the Dunes alias (stage 5 -> folder m32),
after build_dunes_night.py (it reads our map_com m32.arc).

  build_dunes_night_ui.py [--out DIR] [--preview DIR]
      write DIR/nativeNX/<lang>/arc/stage/mapUI/m32d/aNN_ui_<lang>.arc (area maps 0..11, kind 49) and
      DIR/nativeNX/<lang>/arc/stage/map_com/m32_<lang>.arc (whole map, kind 55) for eng fre ger ita spa, and the
      English ones copied to chT / chS as GU ships its own (mapui4u2gu.zh_copies)
      (default DIR = maps/dunes_night/romfs); --preview: the composed pictures as PNG

Sunken Hollow's route (maps/sunken_hollow/tools/build_sunken_hollow_ui.py, copied with 4U m18's names):
  area maps: 4U lyt\quest\m18\m18aNN_ID (4U's night pictures: bluish, area 3 larger than the day map's), left
    128 x 128 (pane ui298aNN_map1); exit labels from OUR area info (= 4U m18's): the 4U glyph panes of the target area
    (ui298aNN_<target>, area 10 / 11 as 4U's two panes ui298aNN_<target>_1 / _2 side by side), the camp icon for 0, 13
    4U px outside each exit (G, as the other maps). Every GU record takes the 4U record (package.toml [stage] maprec,
    checked here against 4U's table 0xeebe0c + 0x18 * 18), picture at 2x into HD_m05aNNdn (BC3 256 x 256). GUI
    m05aNNdn: GU's exit highlights and animated players off-screen (DEVIATION, the 4U picture carries the labels).
  whole map: 4U m18d_ID 128 x 128 (pane ui268_map), k = dims[5] / W = 60000 / 60000 = 1.0 (package.toml wholemap_k);
    checked: the SIS points of the 12 areas land on the art. 2x into HD_map_05dn. GUI map05dn: the highlights the host
    has (area01..) = 4U ui268_areaNN.
"""
import argparse, os, re, struct, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(PKG))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import paths                                         # noqa: E402
sys.path.insert(0, paths.GU_PY)
import alloc, arcpack, sis, tex, tomllib             # noqa: E402
import mapui4u2gu as mu                              # noqa: E402
sys.path.insert(0, os.path.join(ROOT, 'maps', 'heavens_mount', 'tools'))
import build_heavens_mount_ui as hmu                 # noqa: E402  (generic map helpers)

LANGS = mu.LANGS
STAGE4U, S4, N4 = 18, 'm18', 12
STAGE, FOLDER = paths.package_toml('dunes_night')['gu_stage'], paths.package_toml('dunes_night')['folder']   # 5, 32
G, NGU = 'm%02d' % STAGE, 12
UI_AREA, UI_WHOLE = 'ui298a%02d', 'ui268'            # 4U lyt names (m18aNN_map.arc / m18_map.arc)
WMAP_W4U, WMAP_WGU = 60000, 60000                    # 4U m18 W (literal 0x659258), GU dims[5] (0x5058d0..: +0x28 =
# r1 = 0xea60, C)
LABEL_DIST, OFFSCREEN, T_GUI = mu.LABEL_DIST, mu.OFFSCREEN, mu.TYPE_GUI
gu_arc, pane4u = hmu.gu_arc, hmu.pane4u


def rec4u():
    m = open(mu.MEM4U, 'rb').read()
    p = struct.unpack_from('<I', m, mu.MAPTAB4U + 0x18 * STAGE4U + 0xc - 0x100000)[0]
    return {a: struct.unpack_from('<fhh', m, p + 8 * a - 0x100000) for a in range(N4)}


def arc4u(name):
    return {p: d for p, _, d in arcpack.read(open(os.path.join(mu.SRC4U, name), 'rb').read())[1]}


def mapcom():
    return {(p, t): d for p, t, d in arcpack.read(open(os.path.join(paths.map_romfs('dunes_night'), 'nativeNX', 'loc',
                                                                    'arc', 'stage', 'map_com', 'm%02d.arc' % FOLDER),
                                                       'rb').read())[1]}


def sis_points(area, mc):
    """our area info (4U m18's): {section: [(x, z, area byte, y)]}"""
    s = sis.parse(mc[('stage\\%sd\\%sa%02dd\\%sa%02dd-info' % (G, G, area, G, area), 0x065375d5)])
    out = {}
    for k, name in ((0, 'points'), (1, 'exits'), (2, 'arrivals')):
        out[name] = [struct.unpack_from('<f', r, 4) + struct.unpack_from('<f', r, 12) + (r[17],) +
                     struct.unpack_from('<f', r, 8) for r in s['sec'][k]]
    return out


def digit(area, n, atlas, lyt):
    names = sorted(set(re.findall(rb'(%s_%d(?:_\d)?)\0' % ((UI_AREA % area).encode(), n), lyt)))
    if not names:
        return None
    (_, _), (_, _, _, _), (u, v, du, dv) = pane4u(lyt, names[0].decode())
    x0, y0, w, h = int(round(u * 256)), int(round(abs(v) * 128)), int(round(du * 256)), int(round(dv * 128))
    return atlas[y0:y0 + h, x0:x0 + w]


def camp_glyph():
    """mu.camp_icon() with its background cut out. The 16 x 16 crop of 4U's cmn_icon_GSM is opaque everywhere (alpha 255
    on all 256 pixels, 138 of them black, C): pasted as is, area 1's camp label sat in a black box at the map's left
    edge (test 2026-11-02, screenshot). The black pixels connected to the crop's border (the background) get alpha 0;
    the tent's black eyes / door inside the white outline stay. G: how 4U draws that icon (its pane's colour / blend)
    is not traced. Heaven's Mount / Speartip / the Battlequarters use the same mu.camp_icon (not changed here)."""
    g = mu.camp_icon().copy()
    h, w = g.shape[:2]
    dark = g[:, :, :3].max(2) < 40
    bg = np.zeros((h, w), bool)
    todo = [(y, x) for y in range(h) for x in range(w) if (y in (0, h - 1) or x in (0, w - 1)) and dark[y, x]]
    while todo:
        y, x = todo.pop()
        if bg[y, x]: continue
        bg[y, x] = True
        todo += [(y + dy, x + dx) for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1))
                 if 0 <= y + dy < h and 0 <= x + dx < w and dark[y + dy, x + dx] and not bg[y + dy, x + dx]]
    g[bg, 3] = 0
    return g


def pane_img(name, atlas, lyt):
    (_, _), (_, _, _, _), (u, v, du, dv) = pane4u(lyt, name)
    x0, y0, w, h = int(round(u * 256)), int(round(abs(v) * 128)), int(round(du * 256)), int(round(dv * 128))
    return atlas[y0:y0 + h, x0:x0 + w]


def glyph(area, target, atlas, lyt):
    """the 4U label of an exit to `target`: its glyph pane ui298aNN_<target>, or for 10 / 11 its two panes
    ui298aNN_<target>_1 / _2 side by side (4U m18's layouts, C); the camp icon for 0"""
    if target == 0:
        return camp_glyph()
    base = (UI_AREA % area).encode()
    one = re.findall(rb'(%s_%d)\0' % (base, target), lyt)
    if one:
        return pane_img(one[0].decode(), atlas, lyt)
    parts = sorted(set(re.findall(rb'(%s_%d_\d)\0' % (base, target), lyt)))
    if not parts:
        return digit(area, target, atlas, lyt)
    gs = [pane_img(p.decode(), atlas, lyt) for p in parts]
    h = max(g.shape[0] for g in gs)
    out = np.zeros((h, sum(g.shape[1] for g in gs), 4), np.uint8)
    x = 0
    for g in gs:
        out[:g.shape[0], x:x + g.shape[1]] = g; x += g.shape[1]
    return out


def compose_area(area, rec, mc, log):
    """4U area picture (128 px) with the exit labels (hmu.compose_area for m18)"""
    f = arc4u('%sa%02d_map.arc' % (S4, area))
    atlas = tex.decode(f['lyt\\quest\\%s\\%sa%02d_ID' % (S4, S4, area)])
    lyt = f['eng\\lyt\\quest\\%s\\%s' % (S4, UI_AREA % area)]
    img = atlas[:128, :128].copy()
    ys, xs = np.nonzero(img[:, :, 3] > 0)
    cx, cy = xs.mean(), ys.mean()
    k = rec[0] * 128 / 20000
    placed = []
    for x, z, dst, y in sis_points(area, mc)['exits']:
        g = glyph(area, dst, atlas, lyt)
        if g is None:
            log.append('a%02d: no 4U label for the exit to %d' % (area, dst)); continue
        u, v = rec[1] + 64 + x * k, rec[2] + 64 + z * k
        d = np.array([u - cx, v - cy]); d /= max(np.linalg.norm(d), 1e-6)
        h, w = g.shape[:2]
        lx = min(max(u + d[0] * LABEL_DIST, w / 2 + 1), 127 - w / 2)
        ly = min(max(v + d[1] * LABEL_DIST, h / 2 + 1), 127 - h / 2)
        x0, y0 = int(round(lx - w / 2)), int(round(ly - h / 2))
        reg = img[y0:y0 + h, x0:x0 + w]
        m = g[:, :, 3:4].astype(np.float32) / 255
        reg[:] = (g * m + reg * (1 - m)).astype(np.uint8)
        reg[:, :, 3] = np.maximum(reg[:, :, 3], g[:, :, 3])
        placed.append((round(x0 + w / 2, 1), round(y0 + h / 2, 1), dst))
    return img, placed


def wholemap_check(img, mc):
    d = mc[('stage\\%sd\\%sd' % (G, G), 0x6ff78212)]
    offs = [struct.unpack_from('<2i', d, 8 + 20 * a) for a in range(N4)]
    pts = []
    for area in range(N4):
        for sec, lst in sis_points(area, mc).items():
            for x, z, _, y in lst:
                u = (x + offs[area][0] + WMAP_W4U / 2) / WMAP_W4U * 128
                v = (z + offs[area][1] + WMAP_W4U / 2) / WMAP_W4U * 128
                iu, iv = int(u), int(v)
                on = 0 <= iu < 128 and 0 <= iv < 128 and img[max(iv - 2, 0):iv + 3, max(iu - 2, 0):iu + 3, 3].any()
                pts.append((round(u, 1), round(v, 1), area, sec, bool(on)))
    return pts


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--out', default=paths.map_romfs('dunes_night'))
    ap.add_argument('--preview')
    a = ap.parse_args()
    st = tomllib.load(open(os.path.join(PKG, 'package.toml'), 'rb'))['stage']
    r4 = rec4u()
    assert len(st['maprec']) == N4
    for area in range(N4):
        got = (round(r4[area][0], 4), r4[area][1], r4[area][2])
        assert got == tuple(st['maprec'][area]), ('4U record differs from package.toml maprec', area, got)
    assert abs(st['wholemap_k'] - WMAP_WGU / WMAP_W4U) < 1e-6, st['wholemap_k']
    mc = mapcom()
    log = []
    # --- area maps (every area takes its 4U record: picture at 2x)
    for area in range(NGU):
        pic, labels = compose_area(area, r4[area], mc, log)
        img = pic.repeat(2, 0).repeat(2, 1)
        print('area %d: 4U record %s, 2x, labels %s' % (area, r4[area], labels))
        if a.preview:
            from PIL import Image
            os.makedirs(a.preview, exist_ok=True)
            Image.fromarray(img).save(os.path.join(a.preview, 'm%02da%02d_map.png' % (FOLDER, area)))
        tex_img = tex.encode_gu(img, 'bc3', mips=1)
        for lang in LANGS:
            ents = arcpack.read(gu_arc('%s/arc/stage/mapUI/%sd/a%02d_ui_%s.arc' % (lang, G, area, lang)))[1]
            out, hit = [], 0
            for p, t, d in ents:
                base = p.split('\\')[-1]
                if base == 'HD_%sa%02ddn_BM_NOMIP' % (G, area):
                    assert len(d) == len(tex_img); d = tex_img; hit += 1
                elif base == '%sa%02ddn' % (G, area) and t == T_GUI:
                    _, items = mu.gui_items(d)
                    e = {k: (OFFSCREEN, -OFFSCREEN) for k in items
                         if (k.startswith(('Tex_area', 'AnimP_', 'Anim_area')) and 'PosX' in items[k])}
                    if e: d = mu.gui_set_pos(d, e)
                out.append((p, t, d))
            assert hit == 1, ('no area picture in GU a%02d_ui_%s' % (area, lang))
            dst = os.path.join(a.out, 'nativeNX', lang, 'arc', 'stage', 'mapUI', 'm%02dd' % FOLDER,
                               'a%02d_ui_%s.arc' % (area, lang))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            open(dst, 'wb').write(arcpack.build(out))
    for line in log: print('  ', line)
    # --- whole map
    f = arc4u('%s_map.arc' % S4)
    src = tex.decode(f['lyt\\quest\\%s\\%sd_ID' % (S4, S4)])
    lyt = f['eng\\lyt\\quest\\%s\\%s' % (S4, UI_WHOLE)]
    (_, _), (_, _, _, _), uv = pane4u(lyt, UI_WHOLE + '_map')
    assert uv == (0.0, 0.0, 1.0, 1.0) and src.shape[:2] == (128, 128), (uv, src.shape)
    img = src.copy()
    pts = wholemap_check(img, mc)
    print('whole map: SIS points on the art %d / %d %s' % (sum(p[4] for p in pts), len(pts),
                                                           [p for p in pts if not p[4]]))
    assert all(p[4] for p in pts if p[3] == 'arrivals' and p[0] >= 0) and sum(p[4] for p in pts) >= 0.9 * len(pts), \
        'SIS points off the 4U whole-map art: offsets wrong'
    hl, size = {}, {}
    for area in range(1, N4):
        (px, py), (w, h, sx, sy), _ = pane4u(lyt, '%s_area%02d' % (UI_WHOLE, area))
        hl['area%02d' % area] = {'PosX': 2 * (-px - 64), 'PosY': 2 * (-py - 64)}
        size['area%02d' % area] = {'Size': (2 * w * sx, 2 * h * sy, 0.0, 0.0)}
    print('whole map highlights', {k: (round(v['PosX']), round(v['PosY'])) for k, v in hl.items()})
    img2 = img.repeat(2, 0).repeat(2, 1)
    if a.preview:
        from PIL import Image, ImageDraw
        im = Image.new('RGBA', (512, 512), (40, 40, 90, 255))
        im.alpha_composite(Image.fromarray(img2).resize((512, 512), Image.NEAREST))
        dr = ImageDraw.Draw(im)
        for u, v, ar, sec, on in pts:
            dr.ellipse((4 * u - 3, 4 * v - 3, 4 * u + 3, 4 * v + 3), outline='red', width=2)
        im.save(os.path.join(a.preview, 'm%02d_wholemap.png' % FOLDER))
    tex_img = None
    for lang in LANGS:
        ents = arcpack.read(gu_arc('%s/arc/stage/map_com/%s_%s.arc' % (lang, G, lang)))[1]
        out, hit = [], 0
        for p, t, d in ents:
            base = p.split('\\')[-1]
            if base == 'HD_map_%sdn_BM_NOMIP' % G[1:]:
                # BC3 always (Sunken Hollow's rule): stage 7's own whole map is BC1 (format byte 0x13, 32 KB, C), and tools/tex.py's
                # BC1 has no punch-through alpha: the 4U art's transparent surround came out black (test 2026-11-01).
                # The TEX header carries the format and size, so the BC3 file (64 KB, as most stages') loads as well
                tex_img = tex_img or tex.encode_gu(img2, 'bc3', mips=1)
                d = tex_img; hit += 1
            elif base == 'map%sdn' % G[1:] and t == T_GUI:
                # only the highlights the host's whole map has (GU m05's; a missing one stays without, logged)
                # GU m05's GUI shares some highlight Size vectors between instances (area04's with another, C):
                # those keep GU's size (Capcom's day highlight of the same area shape; logged), the rest take 4U's
                _, items = mu.gui_items(d)
                users = {}
                for ps in items.values():
                    for i, tt, v in ps.values():
                        if tt == 4: users[v] = users.get(v, 0) + 1
                own = {k: v for k, v in size.items() if k in items and users[items[k]['Size'][2]] == 1}
                if lang == LANGS[0]:
                    print('whole map: highlights missing on GU m05 %s, sizes kept GU\'s (shared vector) %s' % (
                        sorted(set(hl) - set(items)), sorted(k for k in size if k in items and k not in own)))
                d = mu.gui_set_vec(mu.gui_set_floats(d, {k: v for k, v in hl.items() if k in items}), own); hit += 1
            out.append((p, t, d))
        assert hit == 2, ('whole-map picture / GUI not found in GU %s_%s' % (G, lang), hit)
        dst = os.path.join(a.out, 'nativeNX', lang, 'arc', 'stage', 'map_com', 'm%02d_%s.arc' % (FOLDER, lang))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, 'wb').write(arcpack.build(out))
    print('wrote <lang>/arc/stage/mapUI/m%02dd/aNN_ui_<lang>.arc and map_com/m%02d_<lang>.arc for %s' % (
        FOLDER, FOLDER, ' '.join(LANGS)))
    mu.zh_copies(a.out, FOLDER)                      # chT / chS: GU's are byte copies of its English map arcs


if __name__ == '__main__':
    main()
