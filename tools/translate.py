"""translate.py : the mod's own translations, lang/<code>.toml, for the text 4U cannot give (4U has no Chinese, and
no text of the mod's own quests: OWN_TEXT).

  translate.py check [CODE ...]       every key the data files and quests need: missing, stale (its English changed
                                      since it was translated) and unused ones, characters GU's own text of that
                                      language never uses (its font may lack them); exit 1 on a missing or stale key
  translate.py worksheet CODE [FILE]  a local sheet for a translator (default dump/translate/<code>.json, never
                                      committed: it holds the English): each distinct English string once, with
                                      what it is, the keys that use it and its current translation
  translate.py apply CODE [FILE]      the filled sheet -> lang/<code>.toml [text] / [items] / [quests] (every key
                                      of a string, with its source hash)

lang/<code>.toml (codes: installer/gui/src/i18n.rs LANGS) holds only translations, keyed by stable IDs, never the
English or 4U text they translate:
  [monsters]  <allocations.toml entry> = "<name>"              (data file NAME)
  [maps]      <map package> = { board = "<board name>", full = "<full name>" }   board: the quest board's name (the
              installer shows it); English, French, German, Italian and Spanish take theirs from 4U, so their files
              hold only `full` (unused for now)
  [text]      "<GMD>.<string index>" = { text = "...", en = "<hash>" }   data file TXTA strings (gear, skills, Notes,
              itemData, the stage name)
  [items]     "<GU item ID>.name" / ".desc" = { text, en }    data file ITEM records
  [quests]    "<quest ID>.<field>" = { text, en }             questData GMDs (fields: QUEST_FIELDS)
`en` = the first 8 hex digits of the English string's SHA-1 when it was translated: a changed English string makes
the key stale. Chinese (GAME) needs every key; French, Spanish, German and Italian (LATIN) only the OWN_TEXT quests'
and own_items' (the Wystone rework's stones). Line breaks are GU's \\r\\n, written "\\r\\n" in TOML. The data file languages chT / chS come from
zh_TW / zh_CN (portdata.py ZH, packed by portdata.pack); a key a file lacks shows English.
"""
import glob, hashlib, json, os, struct, sys, tomllib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import paths

ROOT = paths.ROOT
LANG_DIR = os.path.join(ROOT, 'lang')
GAME = {'zh_TW': 'chT', 'zh_CN': 'chS'}     # translated code -> GU text language (portdata.ZH order)
LATIN = {'fr': 'fre', 'es': 'spa', 'de': 'ger', 'it': 'ita'}   # codes 4U gives text in, but not for OWN_TEXT quests
# shared packages whose quests are the mod's own (no 4U quest): only these questData fields are new text, the others
# are GU's own in every language (shared/apex_deviants/tools/build_quests.py)
OWN_TEXT = {'apex_deviants': ('title', 'client', 'desc')}


def own_items():
    """item IDs whose itemData strings are the mod's own (no 4U text: needed in LATIN too): the Wystone rework's 15
    stones (shared/frenzy/tools/items_frenzy.py STONES): the frenzy entry's four Lv1 stones after its crystal and
    every frenzy_stones item"""
    import alloc
    f, (a, b) = alloc.data_entry('frenzy')['items'][0], alloc.data_entry('frenzy_stones')['items']
    return set(range(f + 1, f + 5)) | set(range(a, b + 1))
QUEST_FIELDS = ('title', 'client', 'desc', 'other', 'obj', 'fail', 'sub')   # questData GMD string order
_CACHE = {}


def src_hash(en):
    return hashlib.sha1(en.encode('utf-8')).hexdigest()[:8]


def load(code):
    """lang/<code>.toml as a dict (empty without the file)"""
    if code not in _CACHE:
        p = os.path.join(LANG_DIR, code + '.toml')
        _CACHE[code] = tomllib.load(open(p, 'rb')) if os.path.exists(p) else {}
    return _CACHE[code]


def text(code, table, key, en=None):
    """the translation of key in [table] (a plain string or {text, en}), None without one"""
    v = load(code).get(table, {}).get(key)
    if isinstance(v, dict):
        v = v.get('text')
    return v or None


def game_text(lang, table, key, en, missing=None):
    """the string of GU language lang (chT / chS) for key: its translation, else the English (key added to missing)"""
    code = {v: k for k, v in GAME.items()}[lang]
    t = text(code, table, key)
    if t is None and missing is not None:
        missing.append('%s [%s] %s' % (code, table, key))
    return t if t is not None else en


# ---- the keys the mod needs ----
def needed(code=None):
    """[(table, key, English)] of every string the data files and quests carry (their source sections and arcs); for a
    LATIN code only the OWN_TEXT quests' and own_items' strings"""
    import alloc, portdata
    out, mine = [], own_items()
    for m in alloc.data_entries():
        e = m['name']
        d = portdata.sec_dir(e)
        for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
            if not f.endswith('.sec'):
                continue
            b = open(os.path.join(d, f), 'rb').read()
            tag, body = b[:4].decode(), b[4:]
            if tag == 'NAME':
                out.append(('monsters', e, portdata.decode(tag, body)['name'][0]))
            elif tag == 'TXTA':
                for t in portdata.decode(tag, body):
                    for i, en in enumerate(t['text'][0]):
                        if en and t['gmd'] == 'monsterName':     # an appended name (portdata.name_section)
                            out.append(('monsters', e, en))
                        elif en: out.append(('text', '%s.%d' % (t['gmd'], t['base'] + i), en,
                                             t['gmd'] == 'itemData' and (t['base'] + i) // 2 in mine))
            elif tag == 'ITEM':
                for gu, name, desc in item_texts(body, 0):
                    out += [('items', '%d.name' % gu, name), ('items', '%d.desc' % gu, desc)]
    seen, uniq = set(), []
    for t, k, en, own in [x if len(x) == 4 else x + (False,) for x in out] + quest_texts():
        if (t, k) not in seen and (own or code not in LATIN):
            seen.add((t, k))
            uniq.append((t, k, en))
    return uniq


def item_texts(body, lang):
    """[(GU item ID, name, description)] of an ITEM section in language index lang"""
    n = struct.unpack_from('<I', body, 0)[0]
    base = 4 + 20 * n
    s = lambda k: (lambda o: body[o:body.index(b'\0', o)].decode())(struct.unpack_from('<I', body, base + 4 * k)[0])
    return [(struct.unpack_from('<H', body, 4 + 20 * i)[0], s(2 * (lang * n + i)), s(2 * (lang * n + i) + 1))
            for i in range(n)]


def quest_texts():
    """[('quests', '<ID>.<field>', English, own)] of every shipped quest arc's English questData GMD (the monsters' and
    the maps' Harvest Tours, the shared packages' quests); own: an OWN_TEXT field, the only ones of such a quest"""
    sys.path.insert(0, paths.GU_PY)
    import gmd
    from arc import arc_entries, arc_read
    out = []
    for p in sorted(glob.glob(os.path.join(ROOT, 'monsters', '*', 'romfs', 'nativeNX', 'loc', 'arc', 'quest', 'q*.arc')) +
                    glob.glob(os.path.join(ROOT, 'maps', '*', 'romfs', 'nativeNX', 'loc', 'arc', 'quest', 'q*.arc')) +
                    glob.glob(os.path.join(ROOT, 'shared', '*', 'romfs', 'nativeNX', 'loc', 'arc', 'quest', 'q*.arc'))):
        d = open(p, 'rb').read()
        own = OWN_TEXT.get(os.path.basename(p.split(os.sep + 'romfs' + os.sep)[0]))
        for e in arc_entries(d):
            if e[0].startswith('eng\\quest\\questData\\questData_'):
                qid = int(e[0].rsplit('_', 2)[-2])
                for f, en in zip(QUEST_FIELDS, gmd.gmd_strings(arc_read(d, e))):
                    if en and (own is None or f in own): out.append(('quests', '%d.%s' % (qid, f), en, own is not None))
    return out


# ---- checks ----
_GU_CHARS = {}


def gu_chars(lang):
    """every character GU's own text of lang (chT / chS) uses: its resident arc, its loose GMDs and every quest's"""
    if lang not in _GU_CHARS:
        import portdata
        sys.path.insert(0, paths.GU_PY)
        import gmd
        from arc import arc_entries, arc_read
        from romfs import RomFS
        rom = RomFS(paths.GU_ROMFS)
        chars = set(portdata.zh_text(rom, lang)[1])
        for name in rom.files:
            if name.startswith('/nativeNX/%s/' % lang) and name.endswith('.gmd'):
                for s in gmd.gmd_strings(rom.read(name)): chars.update(s)
            elif name.startswith('/nativeNX/loc/arc/quest/q') and name.endswith('.arc'):
                d = rom.read(name)
                for e in arc_entries(d):
                    if e[0].startswith(lang + '\\quest\\questData\\'):
                        b = arc_read(d, e)
                        if b[:4] == b'GMD\0':
                            for s in gmd.gmd_strings(b): chars.update(s)
        _GU_CHARS[lang] = chars
    return _GU_CHARS[lang]


def check(codes=None):
    """{code: {'missing': [...], 'stale': [...], 'unused': [...], 'glyphs': [...]}}"""
    out = {}
    for code in codes or sorted(GAME) + sorted(LATIN):
        need = needed(code)
        tr = load(code)
        r = dict(missing=[], stale=[], unused=[], glyphs=[])
        keys = set()
        for table, key, en in need:
            keys.add((table, key))
            v = tr.get(table, {}).get(key)
            if v is None:
                r['missing'].append('[%s] %s' % (table, key))
            elif isinstance(v, dict) and v.get('en') and v['en'] != src_hash(en):
                r['stale'].append('[%s] %s' % (table, key))
        for table in ('text', 'items', 'quests', 'monsters'):
            r['unused'] += ['[%s] %s' % (table, k) for k in tr.get(table, {}) if (table, k) not in keys]
        if code in GAME:
            chars = gu_chars(GAME[code])
            for table, vals in tr.items():
                for k, v in vals.items():
                    s = ''.join(x for f, x in v.items() if f != 'en') if isinstance(v, dict) else v
                    bad = sorted(c for c in set(s) - chars if not c.isascii())
                    if bad: r['glyphs'].append('[%s] %s: %s' % (table, k, ''.join(bad)))
        out[code] = r
    return out


def kind(table, key):
    """what a key is, for the translator: the GMD or table and the field"""
    if table == 'text':
        return key.rsplit('.', 1)[0]
    return '%s %s' % (table, key.rsplit('.', 1)[-1]) if table in ('items', 'quests') else table


def worksheet(code, path=None):
    """dump/translate/<code>.json: one entry per distinct English string {id, kind, en, keys, text, was} (text = the
    current translation of its first key, '' without; was = the same, for apply); a translator fills `text`, then
    `apply` writes lang/<code>.toml"""
    path = path or os.path.join(ROOT, 'dump', 'translate', code + '.json')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    groups = {}
    for table, key, en in needed(code):
        if table == 'monsters':
            continue                                  # names: hand-kept with their sources in lang/<code>.toml
        g = groups.setdefault((kind(table, key), en), dict(kind=kind(table, key), en=en, keys=[], text=''))
        g['keys'].append('%s:%s' % (table, key))
        g['text'] = g['text'] or text(code, table, key) or ''
    out = [dict(id=i, **g, was=g['text']) for i, g in enumerate(groups.values())]
    json.dump(out, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return path, len(out), sum(1 for g in out if g['text'])


def toml_str(s):
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"').replace('\r', '\\r').replace('\n', '\\n') + '"'


def apply(code, sheet):
    """lang/<code>.toml [text] / [items] / [quests] from a filled worksheet (entries without text are left out); the
    file's head, [monsters] and [maps] are kept as they are, and so are the hand comments of the generated tables
    (table_comments) and the keys' own texts of an entry whose text is still its `was`"""
    en = {(table, key): e for table, key, e in needed(code)}
    vals = {}
    for g in json.load(open(sheet, encoding='utf-8')):
        if not g.get('text'):
            continue
        for k in g['keys']:
            table, key = k.split(':', 1)
            if (table, key) in en:   # an entry left as it was keeps each key's own text: they may differ on purpose
                vals.setdefault(table, {})[key] = g['text'] == g.get('was') and text(code, table, key) or g['text']
    p = os.path.join(LANG_DIR, code + '.toml')
    head = open(p, encoding='utf-8').read() if os.path.exists(p) else ''
    kept = {}
    for table in TRANSLATED:                          # drop the generated tables, keep the rest verbatim
        i = head.find('\n[%s]' % table)
        if i >= 0:
            j = head.find('\n[', i + 1)
            kept[table] = table_comments(head[i + 1:j if j >= 0 else len(head)])
            head = head[:i] + (head[j:] if j >= 0 else '\n')
    body = head.rstrip('\n') + '\n'
    for table in TRANSLATED:
        if table not in vals:
            continue
        title, rows, last = kept.get(table, (None, {}, []))
        body += '\n' + (title or '[%s]                     # generated by tools/translate.py apply: edit there or here, '
                                 'keep `en`' % table) + '\n'
        for key in sorted(vals[table], key=sort_key):
            above, tail = rows.get(key, ([], ''))
            body += ''.join(c + '\n' for c in above)
            body += '%s = { text = %s, en = "%s" }%s\n' % (toml_str(key), toml_str(vals[table][key]),
                                                           src_hash(en[table, key]), tail)
        body += ''.join(c + '\n' for c in last)
    tomllib.loads(body)
    open(p, 'w', encoding='utf-8').write(body)
    _CACHE.pop(code, None)
    return p, sum(len(v) for v in vals.values())


TRANSLATED = ('text', 'items', 'quests')


def table_comments(section):
    """a generated table's hand comments, for apply to write back: (its header line, key -> (the comment lines above
    its row, the rest of its row after the inline table: spaces and comment), the comment lines after the last row).
    A row's text may hold braces and #: the inline table ends at the brace that closes it outside a string"""
    lines = section.split('\n')
    rows, above = {}, []
    for line in lines[1:]:
        if line.strip().startswith('#'):
            above.append(line)
        elif line.strip():
            depth, quoted, k = 0, False, 0
            while k < len(line):
                c = line[k]
                if quoted:
                    k += c == '\\'
                    quoted = c != '"'
                elif c == '"':
                    quoted = True
                elif c in '{}':
                    depth += 1 if c == '{' else -1
                    if depth == 0:
                        break
                k += 1
            (key,) = tomllib.loads(line[:k + 1])
            rows[key] = (above, line[k + 1:].rstrip())
            above = []
    return lines[0], rows, above


def sort_key(k):
    a, b = k.rsplit('.', 1)
    return (a, int(b)) if b.isdigit() else (a, b)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['worksheet'] and len(a) >= 2:
        print('wrote %s: %d strings, %d translated' % worksheet(a[1], a[2] if len(a) > 2 else None))
    elif a[:1] == ['apply'] and len(a) >= 2:
        print('wrote %s: %d keys' % apply(a[1], a[2] if len(a) > 2 else os.path.join(ROOT, 'dump', 'translate', a[1] + '.json')))
    elif a[:1] == ['check']:
        bad = 0
        for code, r in check(a[1:] or None).items():
            print('%s: %d missing, %d stale, %d unused, %d with unseen glyphs' % (
                code, len(r['missing']), len(r['stale']), len(r['unused']), len(r['glyphs'])))
            for k in ('stale', 'unused', 'glyphs'):
                for x in r[k][:20]: print('  %s %s' % (k, x))
            bad += len(r['missing']) + len(r['stale'])
        sys.exit(1 if bad else 0)
    else:
        sys.exit(__doc__)
