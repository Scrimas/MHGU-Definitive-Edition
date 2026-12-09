"""build_quests.py : the 54 Apex Deviant quests (notes/apex-deviants.md; a NON-4U addition) from
shared/apex_deviants/quests.toml, each built from GU's own files: its source (the matching Special Permit quest,
ID - 2000000) and GU quests on its map. Listed by the core in the Frenzy category (module/quest.c apex_dev_put), Apex
at spawn by its ID (module/apex_dev.h), so no per-quest core rows.

  build_quests.py [--out DIR] [--only ID]

Writes (default DIR = shared/apex_deviants/romfs), per quest: the quest arc, loose questData / questLink and the 7
GMDs (tools/quest4u.py assemble / write). Marks: C = read in data / code, S = strong, G = guess.

questData: the source's, with
  ID, map (+0x14), start 0 (+0x15, base camp, as GU's solo permit quests), minutes / carts by level (quests.toml
  [defaults]); one boss in slot 0, the line's Deviant: a solo source's own record, else the source's Deviant record
  with the highest vital row (its size, size table, stamina, restore) on quests.toml `rows` (vital / attack / other /
  difficulty). A source with more than one boss (20: two Deviants, a Deviant and another species, or 41112 / 41512's
  three in a type-5 quest with the Deviant in slot 2) takes type, rule, objectives and spawn conditions (+0x10,
  +0x1D..+0x28, +0xA8..+0xCB) from the line's EX quest: hunt one Deviant, no conditions (C: every EX quest is solo).
  Subquest: the source's (G2's "topple it while mounted"), but one that names another monster (the 8 sources with a
  second species: a break of that one) goes with that monster: none, its money and reward row 0 (rem_000000), as GU's
  solo G4 / EX permit quests. Icons: the line's EX quest's (the Deviant alone), then 4U's Apex OUTBREAK icon.
  Ticket cost +0xD5 = 0 (decision 8; record +0xdf, read by every permit screen and the accept, C). Everything else
  stays the source's: rewards (decision 5), fee, entry level, flags, questPlus.
Map donor (a GU quest on the exact stage: day and night differ): small monsters (emSetList), supply box (with its
  delivery bytes +0x58..+0x5F, as the frenzy quest builder) and the "other monsters" line: a solo Special Permit G
  quest (levels 11..16) of the nearest level, else a solo hub G quest, one with small monsters first. Solo = one boss
  and no intruder (+0x16F bit 3), so the "other monsters" line names no large one. On an arena-type map (ARENAS: the
  18 EX quests) the source's own, itself on an arena: no small monsters, and the empty box and questPlus 0000 of
  every EX permit quest (C).
Boss set: GU's setEmMain of the Deviant on that map (stage % 100: a night stage shares the day's sets, C: 40114 on
  stage 104 uses b_m04em060_00), else of its base species, else (an arena: one area) of any boss there; the quests
  searched skip GU's challenge quests 900NN, whose set names do not follow their stage (90032: Ruined Pinnacle,
  b_m09em001_00); a permit G quest of the nearest level first, then the lowest ID. GU's resource names hold one content
  each over all its quest arcs (C, every setEmMain / emSetList / rem / supp), so its names are reused as they are.
Text (7 languages): title, client and description = quests.toml's English, the other 6 from lang/<code>.toml [quests]
  "<ID>.<field>" (tools/translate.py; a missing or stale one shows the English, counted on stdout). The description is
  wrapped as GU's (WRAP: at most 7 lines, C: GU's permit and hub quests) unless the text holds its own line breaks.
  Other monsters: the map donor's; objective: the source's (a multi-boss source: the line's EX quest's); failure: GU's
  line of that objective and cart count (FAIL; GU has no 2-cart quest and its 3-cart line names no count, so 2 carts
  take it); subquest: the source's, or the line's EX quest's (none) when it was dropped.
"""
import argparse, os, re, struct, sys, textwrap, tomllib

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)                         # shared/apex_deviants
ROOT = os.path.dirname(os.path.dirname(PKG))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import alloc, paths, quest4u, translate
sys.path.insert(1, paths.GU_PY)
from romfs import RomFS

BASE = 2000000                                      # module/apex_dev.h APEX_DEV_BASE
LEVEL = {12: 'G2', 14: 'G4', 16: 'EX'}
EMPTY_SET, EMPTY_ESL, EMPTY_REM = 'b_m00em000_00', 'z_m00d_000', 'rem_000000'
INTRUDER_FLAG = quest4u.INTRUDER_FLAG
# 4U's red OUTBREAK icon of Apex quests, after the boss icon as on 4U's own (tools/quest4u.py outbreak_icons)
OUTBREAK_APEX = alloc.board_byte(alloc.ICON_OUTBREAK_APEX)
# GU's failure lines by (objective type +0x1F, one cart): each shared by its kind of quest (C: 1023 / 17 / 77 GU quests)
FAIL = {(1, False): 40316, (1, True): 40314, (2, False): 40407}
TR_CODE = {'fre': 'fr', 'spa': 'es', 'ger': 'de', 'ita': 'it', 'chT': 'zh_TW', 'chS': 'zh_CN'}
WRAP = {'chT': 16, 'chS': 16}                       # characters per line; GU's p95 (C); 34 for the others, as reviewed
WRAP_LATIN, MAX_LINES = 34, 7
CJK_PUNCT = '，。！？：；、」）…'


def qd_of(f, q):
    return f['loc\\quest\\questData\\questData_%07d' % q][1]


def link_names(f, q):
    tl = f['loc\\quest\\questLink\\questLink_%07d' % q][1]
    return tl, [tl[8 + 20 * i + 4:8 + 20 * (i + 1)].split(b'\0')[0].decode() for i in range(15)]


def recs(d):
    return [struct.unpack_from('<HBBBBBBBHBB', d, 0x64 + 13 * k) for k in range(5)]


def solo(d):
    return sum(1 for r in recs(d) if r[0]) == 1 and not struct.unpack_from('<H', d, 0x16F)[0] & INTRUDER_FLAG


def permit_g(q):
    return 40000 < q < 50000 and 11 <= q % 100 <= 16


def hub_g(q):
    return 11100 < q < 11500


class GU:
    """every GU quest arc with a questData, by ID (the challenge quests 900NN left out of every search)"""
    def __init__(self):
        self.R = RomFS(paths.GU_ROMFS)
        self.qd, self.names = {}, {}
        for p in self.R.files:
            if '/loc/arc/quest/q' not in p or not p.endswith('.arc'): continue
            q = int(p[-11:-4])
            if 90000 <= q < 100000: continue
            f = self.arc(q)
            if 'loc\\quest\\questData\\questData_%07d' % q not in f: continue
            self.qd[q] = qd_of(f, q)
            self.names[q] = link_names(f, q)[1]

    def arc(self, q):
        return quest4u.arc_files(self.R.read('/nativeNX/loc/arc/quest/q%07d.arc' % q))

    def map_donor(self, stage, level, src):
        if stage in ARENAS:
            assert self.qd[src][0x14] in ARENAS and self.names[src][5] == EMPTY_ESL, (src, 'an arena quest from a field one')
            return src
        c = [(not permit_g(q), self.names[q][5] == EMPTY_ESL, abs(q % 100 - level) if permit_g(q) else 0, q)
             for q, d in self.qd.items() if d[0x14] == stage and solo(d) and (permit_g(q) or hub_g(q))]
        return min(c)[-1]

    def resource(self, path, *arcs):
        """a named resource from the first of arcs holding it, else from any GU quest arc naming it (one content per
        name, C)"""
        for a in arcs:
            if path in a: return a[path][1]
        n = path.rsplit('\\', 1)[-1]
        q = next(q for q, ns in self.names.items() if n in ns or 'questPlus_' + ns[14] == n)
        return self.arc(q)[path][1]

    def boss_set(self, stage, dev, level):
        """(quest, set name, how) of the Deviant's start on that map"""
        for how, ok in (('own', lambda r, k: r[0] == dev), ('base', lambda r, k: r[0] == dev & 0xff),
                        ('any boss on the arena', lambda r, k: stage in ARENAS and r[0] and k < 2)):
            c = [(not permit_g(q), abs(q % 100 - level) if permit_g(q) else 0, q, k)
                 for q, d in self.qd.items() if d[0x14] % 100 == stage % 100 for k, r in enumerate(recs(d)) if ok(r, k)]
            if c:
                _, _, q, k = min(c)
                return q, self.names[q][k], how
        raise KeyError('no GU set for %#x on stage %d' % (dev, stage))


# arena-type maps (one area: no monster has area data there, C, notes/apex-deviants.md "Quest setup")
ARENAS = {9, 10, 15, 16, 17, 18, 19, 20, 21, 25, 26, 27}


def wrap(text, lang):
    if '\r\n' in text:
        lines = text.split('\r\n')
    elif lang in WRAP:
        lines, cur = [], ''
        for ch in text:
            if len(cur) >= WRAP[lang] and ch not in CJK_PUNCT:
                lines.append(cur); cur = ''
            cur += ch
        lines.append(cur)
    else:   # French sets a space before ! ? : ;, which must not start a line (wrapped as a no-break space)
        lines = [x.replace('\xa0', ' ') for x in textwrap.wrap(re.sub(r' ([!?:;])', '\xa0\\1', text), WRAP_LATIN)]
    assert len(lines) <= MAX_LINES, (lang, len(lines), text)
    return '\r\n'.join(lines)


def texts(qid, q, lang, missing):
    """[title, client, desc] in lang: the English, or its lang/<code>.toml [quests] translation when that is current"""
    out = []
    for field in ('title', 'client', 'desc'):
        en = q[field]
        s = en
        if lang != 'eng':
            v = translate.load(TR_CODE[lang]).get('quests', {}).get('%d.%s' % (qid, field))
            # keyed on the English as built (translate.py reads the arcs): the description wrapped
            built = wrap(en, 'eng') if field == 'desc' else en
            if isinstance(v, dict) and v.get('text') and v.get('en') == translate.src_hash(built):
                s = v['text']
            else:
                missing.append('%s %d.%s' % (TR_CODE[lang], qid, field))
        out.append(wrap(s, lang if s is not en else 'eng') if field == 'desc' else s)
    return out


def build(G, q, defaults, out, missing):
    qid = q['id']
    src = qid - BASE
    line, level = src // 100 % 100, src % 100
    lv = LEVEL[level]
    ex = 40016 + 100 * line
    sid = '%07d' % qid
    f, fx = G.arc(src), G.arc(ex)
    d, dx = qd_of(f, src), qd_of(fx, ex)
    tlink, names = link_names(f, src)
    dev = recs(dx)[0][0]
    assert solo(dx) and dx[0x1F] == 1 and struct.unpack_from('<HH', dx, 0x20) == (dev, 1), (ex, 'EX quest: hunt one')
    rs = [(k, r) for k, r in enumerate(recs(d)) if r[0]]
    multi = len(rs) > 1
    assert multi == ('rows' in q), (qid, 'rows exactly for a multi-boss source')
    stage = q['map']

    qd = bytearray(d)
    struct.pack_into('<I', qd, 0x0C, qid)
    qd[0x14], qd[0x15] = stage, 0
    qd[0x16], qd[0x17] = defaults['minutes'][lv], defaults['carts'][lv]

    # --- the boss: the Deviant alone in slot 0
    k, r = max(((k, r) for k, r in rs if r[0] == dev), key=lambda kr: kr[1][4])
    if multi:
        r = r[:4] + tuple(q['rows'][:3]) + (q['rows'][3],) + r[8:]
        qd[0x10] = dx[0x10]
        qd[0x1D:0x29] = dx[0x1D:0x29]
        qd[0xA8:0xCC] = dx[0xA8:0xCC]
    qd[0x64:0x64 + 65] = struct.pack('<HBBBBBBBHBB', *r) + bytes(52)
    qd[0xD5] = 0                                    # free: GU's permit screens read it as the ticket cost
    qd[0xD6:0xDB] = bytes(([b for b in dx[0xD6:0xDB] if b] + [OUTBREAK_APEX] + [0] * 5)[:5])
    set_q, set_name, set_how = G.boss_set(stage, dev, level)

    # --- subquest: dropped when it names another monster
    sub_em = struct.unpack_from('<H', qd, 0x2A)[0]
    dropped = qd[0x29] and sub_em and sub_em != dev
    rem = names[8:13]
    if dropped:
        qd[0x29:0x2E] = bytes(5)
        for o in (0x3D, 0x49, 0x51):
            struct.pack_into('<I', qd, o, 0)
        rem[4] = EMPTY_REM

    # --- map donor: small monsters, supply box (+ delivery bytes), other monsters line
    md = G.map_donor(stage, level, src)
    fm = f if md == src else G.arc(md)
    mnames = link_names(fm, md)[1]
    qd[0x58:0x60] = G.qd[md][0x58:0x60]
    supp = fm['quest\\supp\\' + mnames[13]][1]

    for i, lang in enumerate(quest4u.QLANGS):
        qd[0xDF + 20 * i:0xDF + 20 * (i + 1)] = quest4u.ref(quest4u.T_GMD, '%s_%s' % (sid, lang))
    qd = bytes(qd)

    # --- resources (GU's names and bytes) + questLink
    esl = mnames[5:8]
    res = [('quest\\boss\\setEmMain\\' + n, quest4u.T_SET, G.resource('quest\\boss\\setEmMain\\' + n, f))
           for n in (set_name, EMPTY_SET)]
    res += [('quest\\zako\\emSetList\\' + n, quest4u.T_ESL, G.resource('quest\\zako\\emSetList\\' + n, fm, f))
            for n in dict.fromkeys(esl + [EMPTY_ESL])]
    res += [('quest\\rem\\' + n, quest4u.T_REM, G.resource('quest\\rem\\' + n, f)) for n in dict.fromkeys(rem + [EMPTY_REM])]
    res.append(('quest\\supp\\supp_' + sid, quest4u.T_SUPP, supp))
    plus = names[14]
    res.append(('quest\\plus\\questPlus_' + plus, quest4u.T_PLUS, G.resource('quest\\plus\\questPlus_' + plus, f)))
    link = tlink[:8] + quest4u.ref(quest4u.T_SET, set_name) + b''.join(quest4u.ref(quest4u.T_SET, EMPTY_SET)
                                                                       for _ in range(4))
    link += b''.join(quest4u.ref(quest4u.T_ESL, n) for n in esl) + b''.join(quest4u.ref(quest4u.T_REM, n) for n in rem)
    link += quest4u.ref(quest4u.T_SUPP, 'supp_' + sid) + quest4u.ref(quest4u.T_PLUS, plus)
    assert len(link) == 308

    # --- text
    fail_q = FAIL[qd[0x1F], qd[0x17] == 1]
    ff = G.arc(fail_q)
    assert (G.qd[fail_q][0x1F], G.qd[fail_q][0x17] == 1) == (qd[0x1F], qd[0x17] == 1), (fail_q, 'FAIL')
    gmds = {}
    for lang in quest4u.QLANGS:
        g = lambda arc, n: quest4u.gmd_unpack(arc['%s\\quest\\questData\\questData_%07d_%s' % (lang, n, lang)][1])
        _, s_src, unk = g(f, src)
        s_src = [x.decode() for x in s_src]
        s_ex = [x.decode() for x in g(fx, ex)[1]]
        other = [x.decode() for x in g(fm, md)[1]][3]
        fail = [x.decode() for x in g(ff, fail_q)[1]][5]
        obj = s_ex[4] if multi else s_src[4]
        sub = s_ex[6] if dropped else s_src[6]
        gmds[lang] = quest4u.gmd('questData_' + sid, texts(qid, q, lang, missing) + [other, obj, fail, sub], unk)
    quest4u.write(out, quest4u.assemble(res, link, gmds, qd, sid))
    r0 = recs(qd)[0]
    print('quest %d (%s %s, source %d%s): stage %d, %d min, carts %d; boss %#x rows %d/%d/%d d%d size %d/%d; '
          'set %s (q%d, %s); map donor q%d (small monsters %s); objective %s; sub %s%s; rewards %s; fail q%d' % (
              qid, LEVEL[level], 'line %02d' % line, src, ', %d bosses' % len(rs) if multi else '', stage, qd[0x16],
              qd[0x17], r0[0], r0[4], r0[5], r0[6], r0[7], r0[8], r0[9], set_name, set_q, set_how, md, esl[0],
              qd[0x1F:0x29].hex(' '), qd[0x29:0x2E].hex(' '), ' (dropped: it named %#x)' % sub_em if dropped else '',
              rem, fail_q))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--out', default=os.path.join(PKG, 'romfs'))
    ap.add_argument('--only', type=int)
    a = ap.parse_args()
    T = tomllib.load(open(os.path.join(PKG, 'quests.toml'), 'rb'))
    G, missing = GU(), []
    for q in T['quest']:
        if a.only in (None, q['id']):
            build(G, q, T['defaults'], a.out, missing)
    if missing:
        print('%d strings without a current translation (English shown; tools/translate.py)' % len(missing))


if __name__ == '__main__':
    main()
