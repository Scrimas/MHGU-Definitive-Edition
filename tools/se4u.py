"""se4u.py : the 4U sounds the core plays that GU has no request for (module/se4u.c), as GU loose files of our own
request + banks + waves: module/out/<FILES>, shipped in core at romfs/nativeNX/mhgu_de/ (module/build.py, release.py).

  se4u.py [OUTDIR]    build FILES into OUTDIR (default module/out); module/build.py calls build(OUT)

4U (C unless marked): the quest bank is the loose request + bank loc\\sound\\se\\common\\snd_common (.srq / .sbk),
its waves sound\\se\\common\\wave\\<name> in the weapon / ot_etc arcs. A request's group is w7 >> 16 and its note
w0 byte 2, which picks the group entry whose key range {lo, hi, root} holds it (295 of the request's 297 entries name
a group with an entry keyed to their note). 4U requests these from its sound manager's bank +0xa0 (mpResSeCom: the
manager's property list 0x2fe9cc names it, setter 0x2fa3f0) through 0x2fff1c (at the unit's joint, area-gated) /
0x2faea8 (2D) / 0x2fce0c (attached to the unit, kind 7, area-gated):
  239 overcome (0x937c10, joint 1)       group 2 note 0x15  ef_em_virus_cancel
  424 Wystone swipe (G: no code request found; data-driven, se4u.c plays it at the use's frame 274)
                                          group 33 note 0   anti_virus_togi
  425 Wystone active (0xb37294 from the player update 0xb362ac: every 60 f while a stone is active, 0x2fce0c)
                                          group 33 note 1   anti_virus_effect_loop
  426 Wystone activation (G as 424; played at the use's frame 260)
                                          group 33 note 2   anti_virus_item_effect
  430 Apex weakening (0x937990, joint 1)  group 33 note 3   anti_em_parfectbody
  431 Wystone ready (0xb18560, 2D)        group 2 note 0x16  ef_virus_kaifuku
  432 Apex start roar (0x7082a0, joint 2) group 33 note 4   em_parfectbody
GU's quest bank sound\\se\\com\\snd_com_qst (415 requests, the manager's +0xd8, file ID 0xe234) lacks 424..426,
430..432 and group 33, and its 239 plays ef_virus_kaifuku (its group 2 note 0x19): GU has no ef_em_virus_cancel. So
all are 4U's, under our own paths (GU's files untouched): request + bank mhgu_de\\se4u, waves mhgu_de\\se4u_<name>.
None of these waves loops (MADP loop flag 0); 425's "loop" is the 60-f re-request.

The frenzy start sting 0x2fd110 also requests the jingle bank +0x90 (mpResSeJingle, setter 0x300a9c; 0xbe26c4 queues
kind 1): sound\\se\\jingle\\quest\\snd_quest_jingle (.srq / .sbk in <lang>\\data\\pl_base_vo_0.arc, waves beside):
  19 frenzy start   group 3 note 0  se_virus
  20 Apex start     group 4 note 0  se_Perfect
GU's jingle bank <lang>\\sound\\se\\jingle\\quest\\snd_jingle_qst has neither (requests 0..6, 11..15): ours as a
second bank mhgu_de\\se4u_jgl of the same request (w21 = 1), waves mhgu_de\\se4u_<name>. Both waves are stereo (the
only stereo ones here): planar DSP-ADPCM, channel 1's coefficients at MADP +0x60 and its data one 0x100-padded
channel after channel 0's (S: both decode smooth, an 8-byte interleave clips); GU's stereo rSoundSourceADPCM (19 in
GU, sound\\se\\com\\wav\\jin_kokoto_heroblade_LR): the mono header with channel 1's {samples, rate, 0, 0, samples-1,
0} at +0x60, its coefficients at +0x78, channel 1's block again at +0xc0, data at +0xd8, each channel padded to 0x100.
English files (the arc is per language; G: the two stings carry no speech).

Conversion: snd4u2gu.py's rules (waves bit for bit, bank entries, request words) with what GU's banks show against
4U's (C as counted). Quest bank (247 requests with the same ID and sound, 20 shared groups): records keep the low 11
flag bits and carry the category (4U flags >> 11 & 15) in x's top byte without GU's monster-bank 0x0800; request w5
kept (the monster category map does not apply), w9 / w10 - 2 dB (170 / 157 of 247), w17 low half 3 (the dominant
value), w18 0x10000 where 4U has 0 (GU's 239: G for the others), tail word 27 = -1 (all 415). Jingle bank (requests
1..5 of both games): records 0x0800 | count (GU's one record), w3 0x10000 (4 of 5), w9 - 2 dB, w17 0x10000, w18
kept, tail word 27 = -1. Each bank keeps its 4U trailer.

One GU sound the module plays itself: GU Gore Magala's request 208 (em071_vf_shell_territory, his virus area's hum,
group 20 note 8), for the virus patches (module/frenzy.c PATCH_SE). The patch effect's PTS entry loops request 208 every
82 frames, from the bank of the monster that posted it (subclass 1, index 0; S from the PTS fields, the call not
traced), so in a frenzied or Apex fight possibly that monster's own 208 (Elderfrost's breath, Drilltusk's rock dig; none
for Nightcloak or Tigrex). The maintainer heard it as Gore's hum, "way too loud" (2026-12-10). The patch's PTS no longer
asks for it (tools/frenzy_arc.py PATCH_SILENT); this request, bank group and wave are GU Gore's own entries, words and
bytes, with our ID and bank, at GU_SE_DB, the same for every monster.
"""
import os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import paths
import arcpack, ctr
import snd4u2gu as S

SRQ = '/loc/sound/se/common/snd_common.srq'
SBK = '/loc/sound/se/common/snd_common.sbk'
WAVE_ARC = '/data/ot_etc_4.arc'
P4_WAVE = 'sound\\se\\common\\wave\\'
JGL_ARC = '/eng/data/pl_base_vo_0.arc'
JGL = 'eng\\sound\\se\\jingle\\quest\\snd_quest_jingle'
P4_JGL_WAVE = 'eng\\sound\\se\\jingle\\quest\\wave\\'
PATH = 'mhgu_de\\se4u'                        # module/se4u.c SE4U_PATH
PATH_JGL = PATH + '_jgl'
SES = (239, 424, 425, 426, 430, 431, 432)     # module/se4u.c s_se (quest bank)
SES_JGL = (19, 20)                            # module/se4u.c s_se (jingle bank)
WAVES = {239: 'ef_em_virus_cancel', 424: 'anti_virus_togi', 425: 'anti_virus_effect_loop',
         426: 'anti_virus_item_effect', 430: 'anti_em_parfectbody', 431: 'ef_virus_kaifuku', 432: 'em_parfectbody'}
WAVES_JGL = {19: 'se_virus', 20: 'se_Perfect'}
GU_ARC = '/nativeNX/arc/enemy/em071_00.arc'   # GU Gore Magala
GU_SE = 208                                    # his request (module/se4u.c s_se); our request keeps the number
GU_WAVE = 'em071_vf_shell_territory'
GU_SE_DB = -10.0                               # his -2 dB, 8 lower: the hum was the maintainer's "way too loud" one
FILES = (['se4u.srqr', 'se4u.sbkr', 'se4u_jgl.sbkr'] + ['se4u_%s.adpcm' % WAVES[s] for s in SES] +
         ['se4u_%s.adpcm' % WAVES_JGL[s] for s in SES_JGL] + ['se4u_%s.adpcm' % GU_WAVE])


def wave_path(p4, prefix):
    assert p4.startswith(prefix), p4
    return PATH + '_' + p4[len(prefix):]


def group_entry(b4, gid, note):
    """index of group gid's entry whose key range holds note"""
    rec = [r for r in b4['recs'] if r[0] == gid]
    assert len(rec) == 1, gid
    _, f, start, _ = rec[0]
    for k in range(start, start + (f & 0x7FF) // 2):
        lo, hi = b4['ents'][k][2][12], b4['ents'][k][2][13]
        if lo <= note <= hi: return k
    raise AssertionError('group %d has no entry for note %#x' % (gid, note))


def group_entry_gu(b, gid, note):
    """group_entry for a GU bank: its entries keep the key {lo, hi, root} at +71 (snd4u2gu.py: 4U's +12 moved there)"""
    _, f, start, _ = [r for r in b['recs'] if r[0] == gid][0]
    for k in range(start, start + (f & 0x7FF) // 2):
        if b['ents'][k][2][71] <= note <= b['ents'][k][2][72]: return k
    raise AssertionError('group %d has no entry for note %#x' % (gid, note))


def bank(b4, picks, prefix, gu_flag, gu=None):
    """picks: {gid: [4U entry index]} -> GU SBKR of those groups (ascending), 4U's trailer kept; gu: (gid, x, wave
    name, 76-byte entry) a GU group of one entry, as GU's bank has it"""
    recs, ents = [], []
    for gid in sorted(set(picks) | ({gu[0]} if gu else set())):
        if gu and gid == gu[0]:
            recs.append(struct.pack('<HHII', gid, 0x0800 | 2, len(ents), gu[1]))
            ents.append((PATH + '_' + gu[2]).encode('ascii') + b'\0' + struct.pack('<I', S.TG['WAVE']) + gu[3])
            continue
        f, x = [(r[1], r[3]) for r in b4['recs'] if r[0] == gid][0]
        recs.append(struct.pack('<HHII', gid, gu_flag | 2 * len(picks[gid]), len(ents), ((f >> 11) & 0xF) << 24 | x))
        for k in picks[gid]:
            p4, typ, a = b4['ents'][k]
            assert typ == S.T4['WAVE'], hex(typ)
            ents.append(wave_path(p4, prefix).encode('ascii') + b'\0' + struct.pack('<I', S.TG['WAVE']) +
                        S.bank_ent_gu(a))
    return struct.pack('<4s4I', b'SBKR', 4, len(recs), len(ents), b4['x']) + b''.join(recs + ents) + b4['tail_raw']


def request(r4, rj, gu_w):
    """gu_w: GU Gore's request GU_SE (33 words), played from our bank 0 at GU_SE_DB"""
    out = []
    by_id = {w[0] & 0xFFFF: w for w in r4['ents']}
    for se in SES:
        w = by_id[se]
        assert w[21] == 0, se                                       # its own (only) bank
        g = list(struct.unpack('<33I', S.req_ent_gu(w)))
        g[5] = w[5]
        g[17] = (g[17] & 0xFFFF0000) | 3
        if g[18] == 0: g[18] = 0x10000
        g[27] = 0xFFFFFFFF
        out.append(struct.pack('<33I', *g))
    by_id = {w[0] & 0xFFFF: w for w in rj['ents']}
    for se in SES_JGL:
        w = by_id[se]
        assert w[21] == 0 and w[18] == 0, se
        g = list(struct.unpack('<33I', S.req_ent_gu(w)))
        g[3] |= 0x10000
        g[5] = w[5]
        g[17] |= 0x10000
        g[18] = w[18]
        g[21] = 1                                                   # PATH_JGL
        g[27] = 0xFFFFFFFF
        out.append(struct.pack('<33I', *g))
    g = list(gu_w)
    assert g[21] == 0 and g[0] & 0xFFFF == GU_SE, 'GU Gore\'s request %d' % GU_SE
    g[9] = g[10] = S.f2u(GU_SE_DB)                                  # w9 / w10: the volume in dB
    out.append(struct.pack('<33I', *g))
    return S.req_build({'ents': []}, {}, [PATH, PATH_JGL], extra=out)[0]


def madp_stereo(d):
    """4U stereo MADP -> {samples, rate, secs, coefs: (c0, c1), data: (d0, d1), flags}"""
    assert d[:4] == b'MADP' and struct.unpack_from('<I', d, 4)[0] == 5 and d[8] == 2, d[:12]
    samples, rate, loop, _, doff, dsize = struct.unpack_from('<6I', d, 0x0C)
    n = S.dsp_data_bytes(samples)
    pad = (n + 0xFF) // 0x100 * 0x100
    assert loop == 0 and doff == 0x90 and dsize == 2 * pad and doff + dsize <= len(d), (loop, doff, dsize, pad)
    return dict(samples=samples, rate=rate, secs=struct.unpack_from('<f', d, 0x24)[0], flags=d[8:12],
                coefs=(struct.unpack_from('<16h', d, 0x30), struct.unpack_from('<16h', d, 0x60)),
                data=(d[doff:doff + n], d[doff + pad:doff + pad + n]))


def gu_wave_stereo(m):
    n = len(m['data'][0])
    pad = (n + 0xFF) // 0x100 * 0x100
    hdr = bytearray(0xD8)
    struct.pack_into('<I', hdr, 0, 2)
    hdr[4:8] = m['flags']
    struct.pack_into('<If', hdr, 8, n, m['samples'] / m['rate'])
    hdr[0x10:0x18] = S.GU_WAVE_STAMP
    struct.pack_into('<16h', hdr, 0x18, *m['coefs'][0])
    for o in (0x60, 0xC0):
        struct.pack_into('<6I', hdr, o, m['samples'], m['rate'], 0, 0, m['samples'] - 1, 0)
    struct.pack_into('<16h', hdr, 0x78, *m['coefs'][1])
    return bytes(hdr) + b''.join(c + bytes(pad - n) for c in m['data'])


def gu_wave_stereo_parse(d):
    n, secs = struct.unpack_from('<If', d, 8)
    pad = (n + 0xFF) // 0x100 * 0x100
    assert d[4] == 2 and d[0x10:0x18] == S.GU_WAVE_STAMP and len(d) == 0xD8 + 2 * pad
    samples, rate = struct.unpack_from('<II', d, 0x60)
    return dict(samples=samples, rate=rate,
                coefs=(struct.unpack_from('<16h', d, 0x18), struct.unpack_from('<16h', d, 0x78)),
                data=(d[0xD8:0xD8 + n], d[0xD8 + pad:0xD8 + pad + n]))


def picks_of(r, b, ses):
    by_id = {w[0] & 0xFFFF: w for w in r['ents']}
    picks, names = {}, {}
    for se in ses:
        w = by_id[se]
        k = group_entry(b, w[7] >> 16, (w[0] >> 16) & 0xFF)
        picks.setdefault(w[7] >> 16, []).append(k)
        names[se] = b['ents'][k][0]
    return picks, names


def entries():
    """[(file name, data)] in FILES order"""
    n, _ = ctr.main_ncch(paths.ROM_4U)
    fs = n.romfs_reader()
    r4, b4 = S.req4_parse(fs.read(SRQ)), S.bank_parse(fs.read(SBK))
    picks, names = picks_of(r4, b4, SES)
    assert names == {s: P4_WAVE + WAVES[s] for s in SES}, names
    from romfs import RomFS
    gore = arcpack.read(RomFS(paths.GU_ROMFS).read(GU_ARC))[1]
    gw = [w for w in S.reqgu_parse([d for p, t, d in gore if t == S.TG['REQ']][0])['ents'] if w[0] & 0xFFFF == GU_SE][0]
    gb = S.bank_parse([d for p, t, d in gore if t == S.TG['BANK']][0])
    gk = group_entry_gu(gb, gw[7] >> 16, (gw[0] >> 16) & 0xFF)
    assert gb['ents'][gk][0].endswith('\\' + GU_WAVE), gb['ents'][gk][0]
    gu_grp = (gw[7] >> 16, [r[3] for r in gb['recs'] if r[0] == gw[7] >> 16][0], GU_WAVE, gb['ents'][gk][2])
    assert gu_grp[0] not in picks, 'group %d is taken in our bank' % gu_grp[0]
    gu_wave = [d for p, t, d in gore if p == gb['ents'][gk][0] and t == S.TG['WAVE']][0]
    jarc = arcpack.read(fs.read(JGL_ARC))[1]
    jf = {t: d for p, t, d in jarc if p == JGL}
    rj, bj = S.req4_parse(jf[S.T4['REQ']]), S.bank_parse(jf[S.T4['BANK']])
    picks_j, names_j = picks_of(rj, bj, SES_JGL)
    assert names_j == {s: P4_JGL_WAVE + WAVES_JGL[s] for s in SES_JGL}, names_j
    src = {p: d for p, t, d in arcpack.read(fs.read(WAVE_ARC))[1] if t == S.T4['WAVE']}
    src_j = {p: d for p, t, d in jarc if t == S.T4['WAVE']}
    out = [('se4u.srqr', request(r4, rj, gw)), ('se4u.sbkr', bank(b4, picks, P4_WAVE, 0, gu_grp)),
           ('se4u_jgl.sbkr', bank(bj, picks_j, P4_JGL_WAVE, 0x0800))]
    for s in SES:
        out.append(('se4u_%s.adpcm' % WAVES[s], S.gu_wave(S.madp_parse(src[P4_WAVE + WAVES[s]]))))
    for s in SES_JGL:
        out.append(('se4u_%s.adpcm' % WAVES_JGL[s], gu_wave_stereo(madp_stereo(src_j[P4_JGL_WAVE + WAVES_JGL[s]]))))
    out.append(('se4u_%s.adpcm' % GU_WAVE, gu_wave))              # GU's bytes
    verify(out, src, src_j)
    return out


def verify(out, src, src_j):
    d = dict(out)
    assert [name for name, _ in out] == FILES
    g = S.reqgu_parse(d['se4u.srqr'])
    assert [w[0] & 0xFFFF for w in g['ents']] == list(SES + SES_JGL) + [GU_SE]
    assert [w[21] for w in g['ents']] == [0] * len(SES) + [1] * len(SES_JGL) + [0]
    b = S.bank_parse(d['se4u.sbkr'])
    assert sorted(p for p, _, _ in b['ents']) == sorted([PATH + '_' + WAVES[s] for s in SES] + [PATH + '_' + GU_WAVE])
    w = g['ents'][-1]
    names = [p for p, _, _ in b['ents']]
    assert group_entry_gu(b, w[7] >> 16, (w[0] >> 16) & 0xFF) == names.index(PATH + '_' + GU_WAVE)
    b = S.bank_parse(d['se4u_jgl.sbkr'])
    assert sorted(p for p, _, _ in b['ents']) == sorted(PATH + '_' + WAVES_JGL[s] for s in SES_JGL)
    for s in SES:
        m, gw = S.madp_parse(src[P4_WAVE + WAVES[s]]), S.gu_wave_parse(d['se4u_%s.adpcm' % WAVES[s]])
        assert gw['data'] == m['data'] and gw['samples'] == m['samples'] and gw['rate'] == m['rate'], s
    for s in SES_JGL:
        m = madp_stereo(src_j[P4_JGL_WAVE + WAVES_JGL[s]])
        gw = gu_wave_stereo_parse(d['se4u_%s.adpcm' % WAVES_JGL[s]])
        assert gw['data'] == m['data'] and gw['coefs'] == m['coefs'] and gw['samples'] == m['samples'] and \
            gw['rate'] == m['rate'], s


def build(out_dir):
    for name, data in entries():
        with open(os.path.join(out_dir, name), 'wb') as f:
            f.write(data)


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(HERE), 'module', 'out')
    os.makedirs(out, exist_ok=True)
    build(out)
    print('%d files -> %s (verified)' % (len(FILES), out))
