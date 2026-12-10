"""release.py : build, check and package an MHGU Definitive Edition release on the machine that holds the game dumps (a
release can never be built in hosted CI: the converters read ~15 GB of 4U / GU data and the module build reads GU's
main).

  release.py build           every monster's build.py (all steps), then the module, both without test switches
  release.py check           release checks on the current outputs (exit 1 on any failure)
  release.py package [DIR] [--pre N]
                             check, then the all-in-one zip(s), the update zips, the icons zip, manifest.json and
                             NOTES.md into DIR
                             (default dump/release/v<release>); --pre N: pre-release <core version>-pre.N. The
                             installer's version (installer/Cargo.toml) must be the release's: one tag for both. The
                             release goes first in the bug report form's release list
                             (.github/ISSUE_TEMPLATE/bug_report.yml): commit that file with the release
  release.py all [DIR] [--pre N]   build + package
  release.py publish [DIR] [--yes]
                             REPO's draft v<release> (drafted by .github/workflows/installer.yml on the tag, with the
                             installer's files) gets DIR's zip(s), update zips, icons zip and manifest.json, NOTES.md
                             as its text, the title "MHGU Definitive Edition <release>" and for a pre-release the
                             pre-release mark (gh CLI); asks first unless --yes. A published release is left alone: the
                             maintainer publishes the draft

A release is one zip, Zip-MHGU-Definitive-Edition-<release>-all-in-one.zip (issue #34; from 4.0.0 on the only download:
the installer takes it whole too). Past GitHub's 2 GiB limit per release file it comes in parts instead,
...-all-in-one.part1.zip, .part2.zip...: each a whole zip of whole files (no split volumes), so any unzip tool extracts
each part on its own and the parts fill the same folder. Beside it, up to three update zips for the installer alone,
Zip-update-<from>-to-<release>-installer-only.zip: the files that changed since the newest release tag before this one,
the newest X.Y.0 and the newest X.0.0 from 4.0.3 on (each once; dump/release/v<from>/manifest.json says what it held),
so that a place on one of them downloads only that; the release's text warns against extracting one by hand. The zip
extracts into the game's mod directory ('<mods>/contents/<title>/' for Ryujinx, '<load>/<TITLE>/' for the yuzu family)
as one 'MHGU Definitive Edition' folder, the files of every package: core = exefs/{subsdk1, <build id>.ips} +
romfs/nativeNX/mhgu_de/<every monster>.bin and <every shared package appending items>.bin (tools/alloc.py data_entries)
+ the icon atlases micon_sd/hd.tex and hudicon_sd/hd.tex + the sounds se4u.* (tools/se4u.py) + LICENSE and CREDITS.md; a
monster = its romfs assets; a map = a map package's RomFS (maps/<map>: a ported arena); a shared package = its RomFS
(shared/<name>, kind "utility"; shared/frenzy = the frenzy arcs); a bundle (bundles/<name>) = no files. NOTES.md (the
release's text, the page players land on): what the mod is, What's new (notes/release-news.md, one section per core
version: write it before packaging), the monsters and their quests (read from the quest files), how to install (the
installer's four files, or the zip by hand), online play and removing the mod.
manifest.json (schema 3) is what the MHGU Definitive Edition Installer reads (installer/core/src/manifest.rs,
notes/installer.md): the release, its zip (name, size, sha256), its update zips (the same, with their files), every
package with its requires, the release that first shipped it (since: the packaged releases in dump/release) and every
file (path below 'MHGU Definitive Edition/', size, sha256), its name in each installer language as the game shows it
(titles; class and with: GU's class name and the package's other monsters, the subtitle), its quests (a map's Harvest
Tours; board, stars and name in each installer language: its card in the installer), the save migrations and cleaning
data, the save format (core 3.0.0: the quest list entries that are the mod's, for its own save files) and extra
warnings. The mod's releases 2.0.0 to 3.1.1 are on MHGU-Definitive-Edition-Packages, one zip per package; those before
2.0.0 (MH4U Port v1.x) on REPO.
"""
import concurrent.futures, glob, hashlib, io, json, os, re, struct, subprocess, sys, tomllib, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import alloc, paths, portdata, se4u, ui_icons

ROOT = paths.ROOT
TITLE_ID = '0100770008DD8000'
MOD_NAME = 'MHGU Definitive Edition'
MANIFEST_SCHEMA = 3        # bump on a change an older installer would misread (installer/core/src/manifest.rs);
                           # 2: save_format, the mod's own save files (core 3.0.0); 3: the release's one zip (4.0.0)
INSTALLER_MIN = '4.0.2'    # oldest installer that installs this release (it asks for its own update otherwise);
                           # 4.0.1: the mod file's box record (format version 2, older installers refuse the file);
                           # 4.0.2: the Equipment Box's pair files (mhgu_de_<slot>_eq0/1.bin)
ICONS = 'Zip-icons-%s.zip'  # the installer's icons zip (its Zip- prefix: write_all_in_one)
UPDATE = 'Zip-update-%s-to-%s-installer-only.zip'   # an update zip (write_updates): never extracted by hand
UPDATES_SINCE = (4, 0, 3)  # the first release with update zips: an X.Y.0 / X.0.0 starts one from it on (4.1.0, 5.0.0)
LEGACY_NAME = 'MH4U Port'  # the mod's folder before 2.0.0 (installer/core/src/places.rs LEGACY_FOLDER)
REPO = 'Scrimas/MHGU-Definitive-Edition'   # the code and the releases (installer/core/src/lib.rs)
MODULE_OUT = os.path.join(ROOT, 'module', 'out')
BUG_FORM = os.path.join(ROOT, '.github', 'ISSUE_TEMPLATE', 'bug_report.yml')   # bug_form()
ASSET_MAX = 2 << 30        # GitHub: a release file is under 2 GiB
INSTALLER_FILES = (('x86_64', '.exe', 'Windows 10 / 11'), ('arm64', '.exe', 'Windows 11 on ARM'),
                   ('x86_64', '.AppImage', 'Linux'), ('arm64', '.AppImage', 'Linux on ARM'))   # packaging/build.py


def toml(path):
    with open(path, 'rb') as f:
        return tomllib.load(f)


# the installer's languages (installer/gui/src/i18n.rs LANGS) in the order of a data file's NAME (portdata LANGS + ZH)
SHOWN = (('en', 'eng'), ('fr', 'fre'), ('de', 'ger'), ('it', 'ita'), ('es', 'spa'), ('zh_TW', 'chT'), ('zh_CN', 'chS'))
GU_CLASSES = range(253, 268)   # monsterName entries: GU's monster classes (package.toml class = the English one)
_CLASSES = []


_GU_HP = {}


def gu_lowest_hp():
    """{(village, star, rank class): GU's lowest boss HP row} over every boss slot of GU's listed board quests (IDs
    below 20000), the floor every quest builder keeps (never below GU's own rows); questData +0x12 star, +0x13 class"""
    if not _GU_HP:
        sys.path.insert(0, paths.GU_PY)
        from romfs import RomFS
        from quest4u import arc_files
        import modsave
        rom = RomFS(paths.GU_ROMFS)
        have = set(rom.files)
        for qid in modsave.gu_quest_indexes():
            p = '/nativeNX/loc/arc/quest/q%07d.arc' % qid
            if qid >= 20000 or p not in have: continue          # event lists, DUMMY entries
            d = arc_files(rom.read(p)).get('loc\\quest\\questData\\questData_%07d' % qid)
            if not d: continue
            d = d[1]
            for k in range(5):
                if struct.unpack_from('<H', d, 0x64 + 13 * k)[0]:
                    key = (qid < 10000, d[0x12], d[0x13])
                    _GU_HP[key] = min(_GU_HP.get(key, 255), d[0x64 + 13 * k + 5])
    return _GU_HP


def gu_classes():
    """{English class: {installer language: GU's own name}} of monsterName 253..267"""
    if not _CLASSES:
        sys.path.insert(0, paths.GU_PY)
        from romfs import RomFS
        import gmd
        rom = RomFS(paths.GU_ROMFS)
        s = [(code, portdata.zh_text(rom, lang)[0] if lang in portdata.ZH else gmd.gmd_strings(
            rom.read('/nativeNX/%s/GUI/06_msg/monsterName_%s.gmd' % (lang, lang)))) for code, lang in SHOWN]
        _CLASSES.append({s[0][1][i]: {code: x[i] for code, x in s} for i in GU_CLASSES})
    return _CLASSES[0]


def entry_names(e):
    """{installer language: name} of entry e as the game shows it (its data file's NAME), None without one; a
    format-1 data file gives English for Chinese, as the game did"""
    hdr, secs = portdata.read(os.path.join(paths.gen(e), e + '.bin'))
    n = [portdata.decode(t, b, portdata.nlangs(hdr))['name'] for t, b in secs if t == 'NAME']
    n += [[x[0] for x in a['text']] for t, b in secs if t == 'TXTA'    # an appended name (portdata.name_section)
          for a in portdata.decode(t, b, portdata.nlangs(hdr)) if a['gmd'] == 'monsterName']
    if not n:
        return None
    n = n[0] + [n[0][0]] * (len(SHOWN) - len(n[0]))
    return {code: x for (code, _), x in zip(SHOWN, n)}


def map_titles(p):
    """{installer language: the map's quest-board name}: 4U's mapName[stage_4u] in its five languages, the Chinese
    from lang/zh_*.toml [maps] board (English without one)"""
    from items4u import msg4u, gu_text
    out = {code: gu_text(msg4u(lang)['mapName'][p['stage_4u']]) for code, lang in SHOWN if lang in portdata.LANGS}
    import translate
    for code in translate.GAME:
        b = translate.load(code).get('maps', {}).get(p['name'], {}).get('board')
        out[code] = b or out['en']
    return out


def shown_names(p):
    """(titles, class, with) of a package for the manifest: its name, class (GU's) and the other named entries
    (Shah Dalamadur), each {installer language: text}; a map has its quest-board names (map_titles); a bundle or a
    shared package its package.toml [titles], and [subtitles] as its class (the installer shows the class in its
    language as the card's second line); so does a monster package with [titles] (the Apex package: its 8 entries show
    their parents' names and span five classes)"""
    if p.get('kind') == 'map':
        return map_titles(p), {}, []
    if p.get('kind') in ('bundle', 'utility') or 'titles' in p:
        return dict(p.get('titles', {'en': p['title']})), dict(p.get('subtitles', {})), []
    names = [n for n in (entry_names(m['name']) for m in shown_entries(p)) if n]
    return names[0], gu_classes()[p['class']], names[1:]


def shown_entries(p):
    """a package's entries with its package.toml `main` first (its name and icon in the installer: the Desert Seltas
    Queen's package), else in allocations.toml order (which never changes: it orders the appended quests)"""
    return sorted(p['entries'], key=lambda m: m['name'] != p.get('main'))


def vtuple(v):
    return tuple(int(x) for x in v.split('.'))


def core():
    return toml(os.path.join(ROOT, 'module', 'core.toml'))


def packages():
    """one dict per package: its package.toml + romfs = its RomFS folder + entries = its allocations.toml entries (one
    data file each) + alloc = the first entry + data = the entries whose data file it brings (a monster package's
    entries; a shared package's own [[shared]] entry when it appends items, a map's own [[map]] entry when it has
    [map.append]: alloc.data_entries; all ship in core); monster packages in registry order, then the map packages
    (maps/<name>: no entries, alloc None; tours = boards = its Harvest Tour quests, allocations.toml [[map]])"""
    out = []
    for p in alloc.packages():
        ents = [m for m in alloc.monsters() if alloc.package(m) == p]
        out.append(dict(toml(os.path.join(paths.monster(p), 'package.toml')), entries=ents, alloc=ents[0],
                        romfs=paths.romfs(p), data=ents))
    for mp in paths.maps():
        ts = [t for t in alloc.tours() if t['map'] == mp]
        out.append(dict(toml(os.path.join(paths.map_dir(mp), 'package.toml')), entries=[], alloc=None,
                        data=[e for e in alloc.map_data() if e['name'] == mp],   # its own data file (core zip)
                        romfs=paths.map_romfs(mp), tours=[t['quest'] for t in ts], boards=[t['quest'] for t in ts]))
    for b in paths.bundles():               # bundles/<name>: no files (an empty zip), `requires` only
        out.append(dict(paths.package_toml(b), entries=[], alloc=None, data=[], romfs=None))
    for s in paths.shared():                # shared/<name>: installed with the packages requiring it, or ticked when its
        qs = [t['quest'] for t in alloc.pkg_quests() if t['pkg'] == s]   # package.toml has card = true; its quests
        out.append(dict(paths.package_toml(s), entries=[], alloc=None, romfs=os.path.join(paths.package_dir(s), 'romfs'),
                        data=[e for e in alloc.data_entries() if alloc.package(e) == s],
                        tours=qs, boards=qs))   # (allocations.toml [[shared]]) are listed like a map's tours
    return out


def clean_env():
    env = dict(os.environ)
    for k in ('GOG_DEFINES', 'GOG_MOD_ROOT', 'PORT_ASSETS'):
        env.pop(k, None)
    return env


def build():
    for p in packages():
        if p.get('kind') == 'bundle':        # no files, no build.py (bundles/harvest_tours: its requires only)
            continue
        print('== build %s' % p['name'], flush=True)
        subprocess.run([sys.executable, os.path.join(paths.package_dir(p['name']), 'build.py')], check=True,
                       env=clean_env())
    print('== build module', flush=True)
    subprocess.run([sys.executable, os.path.join(ROOT, 'module', 'build.py')], check=True, env=clean_env())


def build_id():
    ips = [f for f in os.listdir(MODULE_OUT) if f.endswith('.ips')]
    assert len(ips) == 1, ips
    return ips[0]


def check():
    """[problem] of the current outputs (empty = releasable)"""
    bad = ['allocations.toml: ' + e for e in alloc.check()] + moved_ids()
    steps = migrations(core()['version'])
    if [s['step'] for s in steps] != list(range(1, len(steps) + 1)):
        bad.append('migrations.toml: steps are numbered 1, 2, 3... in order (%s)' % [s['step'] for s in steps])
    c = core()
    defines = open(os.path.join(MODULE_OUT, 'defines.txt')).read().split() \
        if os.path.exists(os.path.join(MODULE_OUT, 'defines.txt')) else ['(module not built)']
    if defines:
        bad.append('module built with %s: rebuild without test switches (release.py build)' % ' '.join(defines))
    owner = {}
    for p in packages():
        name = p['name']
        if vtuple(p['requires_core']) > vtuple(c['version']):
            bad.append('%s requires core %s, core is %s' % (name, p['requires_core'], c['version']))
        for e in (m['name'] for m in p['data']):
            data = os.path.join(paths.gen(e), e + '.bin')
            if not os.path.exists(data):
                bad.append('%s: no data file %s' % (e, data)); continue
            hdr, _ = portdata.read(data)
            if hdr['version'] != portdata.version(e)[1]:
                bad.append('%s: data file version %x != package.toml %s' % (e, hdr['version'], p['version']))
            if os.path.getmtime(data) < os.path.getmtime(os.path.join(paths.package_dir(e), 'package.toml')):
                bad.append('%s: data file older than package.toml (repack)' % e)
        if p.get('kind') not in ('map', 'bundle', 'utility') and 'titles' not in p and all(os.path.exists(os.path.join(paths.gen(m['name']), m['name'] + '.bin'))
                                          for m in p['entries']):
            if p.get('class') not in gu_classes():
                bad.append('%s: class %r is not one of GU\'s (%s)' % (name, p.get('class'), ', '.join(gu_classes())))
            else:
                titles = shown_names(p)[0]
                if titles['en'] != p['title']:
                    bad.append('%s: package.toml title %r, the game shows %r' % (name, p['title'], titles['en']))
                if p.get('zh') and titles['zh_CN'] != p['zh'][shown_entries(p)[0]['name']][1]:
                    bad.append('%s: data file has no Chinese name (rebuild its name step)' % name)
        if p.get('kind') in ('bundle', 'utility') or 'titles' in p:
            codes = {code for code, _ in SHOWN}
            for key in ('titles', 'subtitles'):
                if set(p.get(key, {})) != codes:
                    bad.append('%s: package.toml [%s] needs %s' % (name, key, ', '.join(sorted(codes))))
        if p.get('kind') == 'bundle':        # no files: its requires are checked by tools/alloc.py
            continue
        if p.get('kind') == 'map':
            zh = [z for z in ('chT', 'chS') if not os.path.isdir(os.path.join(p['romfs'], 'nativeNX', z, 'arc', 'stage'))]
            if zh:
                bad.append('%s: no %s map UI (its builder copies the English, as GU does)' % (name, ' / '.join(zh)))
        rf = p['romfs']
        files = [os.path.relpath(os.path.join(d, f), rf) for d, _, fs in os.walk(rf) for f in fs]
        if not files:
            bad.append('%s: empty romfs %s' % (name, rf))
        for rel in files:
            if rel in owner:
                bad.append('RomFS path %s shipped by %s and %s' % (rel, owner[rel], name))
            owner[rel] = name
            m = re.search(r'questData_(\d{7})\.ext$', rel)
            if m:                    # boss record +5 = HP row: test builds (--hp-table N) use rows 0..9 (5 % HP), below
                qd = open(os.path.join(rf, rel), 'rb').read()   # GU's lowest at a hub board; the first boss used (a
                                     # Harvest Tour's intruder sits in slot 2)
                qid = int(m.group(1))
                hp = next((qd[0x64 + 13 * k + 5] for k in range(5) if struct.unpack_from('<H', qd, 0x64 + 13 * k)[0]),
                          qd[0x69])
                if qid not in [q for m in p['entries'] for q in m.get('quests', [])] + p.get('tours', []):
                    bad.append('%s: quest %d is not in its allocations' % (name, qid))
                # GU's village Low Rank rows go down to 7 (★4), so no fixed bound; 10 on a board where GU has no boss
                low = gu_lowest_hp().get((qid < 10000, qd[0x12], qd[0x13]), 10)
                if hp < low:
                    bad.append('%s: quest %d has HP row %d, below GU\'s lowest %d at its board (a test build?)' % (
                        name, qid, hp, low))
    import translate
    for code, r in translate.check().items():
        if r['missing'] or r['stale']:
            bad.append('lang/%s.toml: %d missing, %d stale translations (tools/translate.py check %s)' % (
                code, len(r['missing']), len(r['stale']), code))
    for e in (m['name'] for p in packages() for m in p['data']):
        data = os.path.join(paths.gen(e), e + '.bin')
        lt = max([os.path.getmtime(f) for f in glob.glob(os.path.join(translate.LANG_DIR, '*.toml'))] or [0])
        if os.path.exists(data) and os.path.getmtime(data) < lt:
            bad.append('%s: data file older than lang/ (repack: tools/portdata.py pack %s)' % (e, e))
    return bad


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def write_zip(path, members):
    """members: [(zip path, source file)] -> deterministic zip (sorted, fixed timestamps)"""
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for arc, src in sorted(members):
            zi = zipfile.ZipInfo(arc, date_time=(2026, 1, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            with open(src, 'rb') as f:
                z.writestr(zi, f.read(), compresslevel=9)


def all_in_one_names(rel, n):
    """the names of release rel's zips: one zip, or n parts"""
    # Zip- prefix: GitHub lists a release's files by name (case ignored), this puts the mod's zips under the
    # installers and their SHA256SUMS; the installer takes these names from manifest.json
    base = 'Zip-%s-%s-all-in-one' % (MOD_NAME.replace(' ', '-'), rel)
    return [base + '.zip'] if n == 1 else ['%s.part%d.zip' % (base, k + 1) for k in range(n)]


def write_all_in_one(out, rel, members):
    """release rel's zip from every package's members (core, every monster, every map: their paths never overlap,
    check()), or its parts when one zip would reach GitHub's limit: sorted members, a new part when the next could pass
    it (a file's worst case: deflate grows it by under 1/1024 + 64 bytes, its two headers 76 bytes + its name twice;
    22 bytes of end record). Returns the zips' names."""
    seen = set()
    dup = sorted({a for a, _ in members if a in seen or seen.add(a)})
    assert not dup, 'shipped by two packages: %s' % dup
    parts, cur, size = [], [], 22
    for arc, src in sorted(members):
        n = os.path.getsize(src)
        need = n + (n >> 10) + 64 + 76 + 2 * len(arc.encode('utf-8'))
        if cur and size + need >= ASSET_MAX:
            parts.append(cur)
            cur, size = [], 22
        cur.append((arc, src))
        size += need
    parts.append(cur)
    names = all_in_one_names(rel, len(parts))
    for f in glob.glob(os.path.join(out, all_in_one_names(rel, 1)[0][:-len('.zip')] + '*.zip')):
        os.remove(f)                        # an earlier packaging's zip or parts
    for name, ms in zip(names, parts):
        path = os.path.join(out, name)
        write_zip(path, ms)
        if os.path.getsize(path) >= ASSET_MAX:      # one file alone past the limit
            sys.exit('%s: %d bytes, GitHub takes release files under %d: %s' % (name, os.path.getsize(path),
                                                                                 ASSET_MAX, [a for a, _ in ms]))
    return names


def update_bases():
    """the releases this one's update zips start from, each once: the newest release tag before it, and the newest
    X.Y.0 and X.0.0 tags before it from UPDATES_SINCE on"""
    r = subprocess.run(['git', '-C', ROOT, 'tag', '--list', 'v*'], capture_output=True, text=True, check=True)
    now = vtuple(core()['version'])
    tags = sorted((vtuple(t[1:]) for t in r.stdout.split() if re.fullmatch(r'v\d+\.\d+\.\d+', t)), reverse=True)
    tags = [t for t in tags if t < now]
    later = [t for t in tags if t >= UPDATES_SINCE]
    picks = [tags[:1], [t for t in later if t[2] == 0][:1], [t for t in later if t[1:] == (0, 0)][:1]]
    return list(dict.fromkeys('%d.%d.%d' % t for p in picks for t in p))


def write_updates(out, rel, members, files):
    """release rel's update zips, one per update_bases() release: the members whose file (path, sha256) that release's
    manifest (dump/release/v<base>) does not list, so that a place holding it downloads only these. The installer's
    alone: they lack every file that stayed, and tell nothing of the files that left. One past GitHub's limit is left
    out (the installer takes the whole zip). Returns [(name, its paths below the mod folder)]"""
    for f in glob.glob(os.path.join(out, UPDATE % ('*', rel))):
        os.remove(f)                        # an earlier packaging's
    sums = {f['path']: f['sha256'] for fs in files.values() for f in fs}
    cut = len(MOD_NAME) + 1
    jobs, made = [], []
    for base in update_bases():
        mf = os.path.join(ROOT, 'dump', 'release', 'v' + base, 'manifest.json')
        if not os.path.exists(mf):
            sys.exit('%s missing: the update zip from %s is made against it (gh release download v%s --repo %s '
                     '-p manifest.json -D %s)' % (mf, base, base, REPO, os.path.dirname(mf)))
        old = {f['path']: f['sha256'] for p in json.load(open(mf, encoding='utf-8'))['packages'] for f in p['files']}
        jobs.append((base, UPDATE % (base, rel), [(a, src) for a, src in members if old.get(a[cut:]) != sums[a[cut:]]]))
    with concurrent.futures.ThreadPoolExecutor() as ex:   # zlib and file I/O release the GIL, each zip is its own
        list(ex.map(lambda j: write_zip(os.path.join(out, j[1]), j[2]), jobs))
    for base, name, ms in jobs:
        if os.path.getsize(os.path.join(out, name)) >= ASSET_MAX:
            os.remove(os.path.join(out, name))
            print('%s: past GitHub\'s limit, left out (a place on %s downloads the whole zip)' % (name, base))
            continue
        made.append((name, sorted(a[cut:] for a, _ in ms)))
    return made


def release_id(pre=None):
    """the release (= tag without 'v'): the core version, '<core>-pre.N' for a pre-release"""
    return core()['version'] + ('-pre.%d' % pre if pre else '')


def member_files(members):
    """[{path below 'MHGU Definitive Edition/', size, sha256}] of a package's zip members, in zip order"""
    return [dict(path=arc[len(MOD_NAME) + 1:], size=os.path.getsize(src), sha256=sha256(src))
            for arc, src in sorted(members)]


def first_shipped(out_dir):
    """{package: the first release that shipped it}, from the packaged releases' manifests in dump/release (2.0.0 on:
    v1.x manifests have no release; pre-releases and out_dir, the release being packaged, left out)"""
    out = {}
    for mf in glob.glob(os.path.join(ROOT, 'dump', 'release', 'v*', 'manifest.json')):
        if os.path.samefile(os.path.dirname(mf), out_dir):
            continue
        m = json.load(open(mf, encoding='utf-8'))
        if 'release' not in m or m.get('prerelease'):
            continue
        for p in m['packages']:
            if p['name'] not in out or vtuple(m['release']) < vtuple(out[p['name']]):
                out[p['name']] = m['release']
    return out


def write_icons(path):
    """Zip-icons-<release>.zip: <package>.png per monster and shared package (tools/ui_icons.py package_icons) and per map
    (its minimap: map_icons), deterministic"""
    from PIL import Image
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_STORED) as z:
        for name, img in sorted({**ui_icons.package_icons(), **ui_icons.map_icons()}.items()):
            b = io.BytesIO()
            Image.fromarray(img, 'RGBA').save(b, 'PNG', optimize=True)
            zi = zipfile.ZipInfo(name + '.png', date_time=(2026, 1, 1, 0, 0, 0))
            zi.external_attr = 0o644 << 16
            z.writestr(zi, b.getvalue())
    with zipfile.ZipFile(path) as z:
        return sorted(n[:-4] for n in z.namelist())


MIGRATIONS = os.path.join(ROOT, 'migrations.toml')
ID_KEYS = alloc.RANGES + alloc.LISTS + alloc.SCALARS + alloc.ORDERED + ('em_id', 'stage_alias', 'append', 'package')


def migrations(rel):
    """the migration steps released up to `rel` (migrations.toml), as the manifest lists them"""
    steps = toml(MIGRATIONS).get('step', []) if os.path.exists(MIGRATIONS) else []
    out = []
    for s in sorted(steps, key=lambda s: s['step']):
        if vtuple(s['release'].split('-')[0]) <= vtuple(rel.split('-')[0]):
            out.append({k: s.get(k, []) if k not in ('step', 'release') else s[k]
                        for k in ('step', 'release', 'items', 'decorations', 'armor', 'weapons', 'quests', 'save_slots')})
    return out


def cleaning(p):
    """what a monster package owns in a save (the installer's cleaning on removal): its items and decorations (item ID
    ranges, allocations.toml), its armor series and weapons (class, ID) as its data files append them (TBLA records
    appended to table\\armorSeriesData and table\\weaponNNBaseData from their `base`)"""
    items, armor, weapons = [], [], []
    for m in p['entries']:
        items += [list(m[k]) for k in ('items', 'decorations') if k in m]
        _, secs = portdata.read(os.path.join(paths.gen(m['name']), m['name'] + '.bin'))
        for tag, b in secs:
            if tag != 'TBLA':
                continue
            for t in portdata.decode(tag, b):
                ids = list(range(t['base'], t['base'] + t['count']))
                w = re.fullmatch(r'table\\weapon(\d\d)BaseData', t['path'])
                if t['path'] == 'table\\armorSeriesData':
                    armor += ids
                elif w:
                    weapons += [[int(w.group(1)), i] for i in ids]
    return dict(items=items, armor=sorted(set(armor)), weapons=weapons)


def last_tag():
    """the newest release tag v<major.minor.patch> before this one (None without git or tags)"""
    r = subprocess.run(['git', '-C', ROOT, 'tag', '--list', 'v*'], capture_output=True, text=True)
    tags = [t for t in r.stdout.split() if re.fullmatch(r'v\d+\.\d+\.\d+', t) and t != 'v' + core()['version']]
    return max(tags, key=lambda t: vtuple(t[1:])) if r.returncode == 0 and tags else None


def moved_ids():
    """[problem]: an ID shipped in the last release tag that allocations.toml moved, without a migration step of this
    release (migrations.toml)"""
    tag = last_tag()
    if not tag:
        return []
    r = subprocess.run(['git', '-C', ROOT, 'show', '%s:allocations.toml' % tag], capture_output=True, text=True)
    if r.returncode:
        return []
    old = {m['name']: m for m in tomllib.loads(r.stdout).get('monster', [])}
    now = {m['name']: m for m in alloc.monsters()}
    names = [m['name'] for m in tomllib.loads(r.stdout).get('monster', [])]
    bad = []
    if [n for n in now if n in old] != names:
        bad.append('allocations.toml: the entries shipped in %s changed order or left (registry order)' % tag)
    # a table no entry appended to at the tag (rapidshot since 3.1.0) moves no shipped ID, whoever appends to it now
    shipped_tables = {t for o in old.values() for t in o.get('append', {})}
    for n, o in old.items():
        for k in ID_KEYS:
            cur = now[n].get(k) if n in now else None
            if k == 'append' and cur is not None:
                cur = {t: v for t, v in cur.items() if t in shipped_tables}
            grown = k in ('quests', 'quest_slots') and isinstance(cur, list) and cur[:len(o.get(k, []))] == o.get(k, [])
            if n in now and o.get(k) != cur and not grown:      # a new quest after the shipped ones moves nothing
                bad.append('allocations.toml: %s %s changed since %s (%s -> %s)' % (n, k, tag, o.get(k), now[n].get(k)))
        # guest_in only grows: module/notes.c keys a guest's spawn bit in the save store by its index (core 3.3.0)
        og, cg = o.get('guest_in', []), now[n].get('guest_in', []) if n in now else []
        if n in now and cg[:len(og)] != og:
            bad.append('allocations.toml: %s guest_in changed since %s (%s -> %s: append only)' % (n, tag, og, cg))
    old_sh = {e['name']: e for e in tomllib.loads(r.stdout).get('shared', [])}   # shared packages: quests, items
    now_sh = {e['name']: e for e in alloc.shared()}
    for n, o in old_sh.items():
        for k in ('quests', 'items', 'append', 'append_after'):
            cur = now_sh.get(n, {}).get(k)
            grown = k == 'quests' and isinstance(cur, list) and cur[:len(o.get(k, []))] == o.get(k, [])
            if o.get(k) != cur and not grown:
                bad.append('allocations.toml: shared %s %s changed since %s (%s -> %s)' % (n, k, tag, o.get(k), cur))
    steps = [s for s in migrations(core()['version']) if s['release'] == core()['version']]
    if bad and steps:
        print('allocations moved shipped IDs since %s, with migration step(s) %s: check that they cover:\n  %s' % (
            tag, [s['step'] for s in steps], '\n  '.join(bad)))
        return []
    return [b + ' (shipped IDs never move: a migration step in migrations.toml if it must)' for b in bad]


def save_format():
    """the mod's own save files (core 3.0.0, notes/mod-save-format.md): the quest list entries that are the mod's,
    the list the core carries too (module/build.py modsave_quests_h, from tools/modsave.py quest_bits)"""
    import modsave
    return dict(version=1, quests=[[i, q] for i, q in modsave.quest_bits()])


def manifest(rel, pre, c, pk, out, icons, files, zips, updates):
    """manifest.json of the release in out (its zips written, named zips; its update zips, write_updates()): what the
    installer reads; files = {package: its files}"""
    since = first_shipped(out)

    def pkg(name, kind, title, version, **more):
        return dict(name=name, kind=kind, title=title, version=version, since=since.get(name, rel), **more,
                    files=files[name])
    ps = [pkg('core', 'core', 'Core', c['version'], subtitle='Needed by every monster', requires=[])]
    # the installer lists the packages in this order: a package.toml listed_after puts its package right after that one
    order = [p for p in pk if 'listed_after' not in p]
    for p in pk:
        if 'listed_after' in p:
            order.insert([q['name'] for q in order].index(p['listed_after']) + 1, p)
    for p in order:
        titles, cls, also = shown_names(p)
        sub = cls.get('en', '') + ''.join(', with ' + o['en'] for o in also)   # older installers show it as is
        more = dict(subtitle=sub, titles=titles, requires=p.get('requires', []), requires_core=p['requires_core'])
        if cls: more.update({'class': cls, 'with': also})
        if p.get('kind') == 'map':
            more['folder'] = p['folder']
        elif p.get('kind') in ('bundle', 'utility'):
            more['subtitle'] = p.get('subtitles', {}).get('en', '')
            if p.get('card'): more['card'] = True     # a utility shown with the monsters (the frenzy package)
        else:
            more['entries'] = [m['name'] for m in p['entries']]
        if p['name'] in icons: more['icon'] = p['name'] + '.png'
        if p['romfs']:
            qs = [q for _, q in quest_list(p)]
            if qs: more['quests'] = qs
        ps.append(pkg(p['name'], p.get('kind', 'monster'), p['title'], p['version'], **more))
    return dict(schema=MANIFEST_SCHEMA, release=rel, prerelease=bool(pre), installer_min=INSTALLER_MIN,
                title_id=TITLE_ID, mod_folder=MOD_NAME, icons=ICONS % rel,
                zips=[dict(name=n, size=os.path.getsize(os.path.join(out, n)), sha256=sha256(os.path.join(out, n)))
                      for n in zips],
                updates=[dict(name=n, size=os.path.getsize(os.path.join(out, n)),
                              sha256=sha256(os.path.join(out, n)), files=fs) for n, fs in updates], packages=ps,
                migrations=migrations(rel), save_format=save_format(),
                cleaning={p['name']: cleaning(p) for p in pk if p.get('kind') not in ('map', 'bundle', 'utility')},
                warnings=[w if isinstance(w, str) else w['en'] for w in c.get('warnings', [])],
                warnings_i18n=[{'en': w} if isinstance(w, str) else w for w in c.get('warnings', [])])


def package(out, pre=None):
    bad = check()
    if bad:
        sys.exit('not releasable:\n  ' + '\n  '.join(bad))
    c = core()
    pk = packages()
    rel = release_id(pre)
    if installer_version() != rel:
        sys.exit('installer/Cargo.toml is %s, the release %s: one tag for both (bump the installer)'
                 % (installer_version(), rel))
    os.makedirs(out, exist_ok=True)
    members = [('exefs/subsdk1', os.path.join(MODULE_OUT, 'subsdk1')),
               ('exefs/' + build_id(), os.path.join(MODULE_OUT, build_id()))]
    members += [('romfs/nativeNX/mhgu_de/%s.bin' % m['name'], os.path.join(paths.gen(m['name']), m['name'] + '.bin'))
                for p in pk for m in p['data']]
    members += [('romfs/nativeNX/mhgu_de/' + name, os.path.join(MODULE_OUT, name))
                for name in ui_icons.FILES + se4u.FILES]
    # the GPL's license text and copyright notice travel with the binaries. In the data folder, not the mod folder's
    # root: the installer takes only exefs/ and romfs/ paths (installer/core/src/manifest.rs safe_path), and on an SD
    # card every mod shares one romfs, where mhgu_de is ours alone
    members += [('romfs/nativeNX/mhgu_de/' + name, os.path.join(ROOT, name)) for name in ('LICENSE', 'CREDITS.md')]
    by = {'core': [(MOD_NAME + '/' + a, s) for a, s in members]}
    for p in pk:
        rf = p['romfs']                     # None: a bundle, no files
        by[p['name']] = [(MOD_NAME + '/romfs/' + os.path.relpath(os.path.join(d, f), rf).replace(os.sep, '/'),
                          os.path.join(d, f)) for d, _, fs in (os.walk(rf) if rf else []) for f in fs]
    files = {n: member_files(ms) for n, ms in by.items()}
    with concurrent.futures.ThreadPoolExecutor(1) as ex:   # the update zips while the all-in-one zip is written
        upd = ex.submit(write_updates, out, rel, [m for ms in by.values() for m in ms], files)
        zips = write_all_in_one(out, rel, [m for ms in by.values() for m in ms])
        updates = upd.result()
    icons = write_icons(os.path.join(out, ICONS % rel))
    m = manifest(rel, pre, c, pk, out, icons, files, zips, updates)
    with open(os.path.join(out, 'manifest.json'), 'w', encoding='utf-8') as f:
        json.dump(m, f, indent=1, ensure_ascii=False)
        f.write('\n')
    with open(os.path.join(out, 'NOTES.md'), 'w', encoding='utf-8') as f:
        f.write(notes(c, pk, rel, pre, zips, updates))
    for f in sorted(os.listdir(out)):
        print('%10d %s' % (os.path.getsize(os.path.join(out, f)), os.path.join(out, f)))
    if bug_form(rel):
        print('bug report form: %s added to its release list (commit %s)' % (rel, os.path.relpath(BUG_FORM, ROOT)))
    return out


NEWS = os.path.join(ROOT, 'notes', 'release-news.md')   # "## v<core version>" sections: this release's What's new


def news(version):
    """the What's new section of notes/release-news.md for this core version (its lines up to the next '## v')"""
    text = open(NEWS).read().split('\n')
    head = '## v' + version
    assert head in text, '%s has no section %s' % (NEWS, head)
    i = text.index(head) + 1
    j = next((k for k in range(i, len(text)) if text[k].startswith('## v')), len(text))
    return [l for l in text[i:j]]


def quest_list(p):
    """[(monster title, quest)] of a package's shipped quests (a map's: its Harvest Tours), quest = dict(board, star,
    titles): board from the ID ('village' below 10000, GU's numbering, else 'hub'; questData +0x11 is a quest type, not
    the board: GU uses 0..10 on both), star = questData +0x12 (Hub: 1..7 = Low / High Rank, 11.. = G1..; Village: the
    star count), titles = {installer language: its GMD's first string}"""
    sys.path.insert(0, paths.GU_PY)
    import gmd
    rf, out = p['romfs'], []
    if rf is None:                          # a bundle: no files, no quests of its own
        return out
    label = p['title'] + (' (Harvest Tours)' if p.get('kind') == 'map' else '')
    gmd_path = os.path.join(rf, 'nativeNX', '%s', 'quest', 'questData', 'questData_%07d_%s.gmd')
    for m in shown_entries(p) + ([{'title': label, 'quests': p['boards']}] if p.get('boards') else []):
        for q in m.get('quests', []):
            qd = open(os.path.join(rf, 'nativeNX/loc/quest/questData/questData_%07d.ext' % q), 'rb').read()
            titles = {code: gmd.gmd_strings(open(gmd_path % (lang, q, lang), 'rb').read())[0] for code, lang in SHOWN}
            out.append((m.get('title', p['title']),
                        dict(board='village' if q < 10000 else 'hub', star=qd[0x12], titles=titles)))
    return out


def quests(p):
    """[(monster title, rank, quest title)] of a package's shipped quests (quest_list), in English"""
    out = []
    for who, q in quest_list(p):
        star = q['star']
        if q['board'] == 'village':
            rank = 'Village ★%d' % star
        else:
            rank = 'Hub ' + ('G★%d' % (star - 10) if star > 10 else '%s ★%d' % ('High Rank' if star >= 4 else 'Low Rank',
                                                                                  star))
        out.append((who, rank, q['titles']['en']))
    return out


def bug_form(rel):
    """the bug report form's release dropdown (id: release) offers `rel` first: GitHub's form and the installer's
    Report a problem read it. True when the file changed"""
    text = open(BUG_FORM, encoding='utf-8').read()
    m = re.search(r'id: release\n(?:.*\n)*?\s+options: (\[.*\])\n', text)
    opts = json.loads(m.group(1))
    if rel in opts:
        return False
    with open(BUG_FORM, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text[:m.start(1)] + json.dumps([rel] + opts, ensure_ascii=False) + text[m.end(1):])
    return True


def installer_version():
    return toml(os.path.join(ROOT, 'installer', 'Cargo.toml'))['workspace']['package']['version']


def notes(c, pk, rel, pre, zips, updates):
    """the release's text (the page players land on): what the mod is, What's new, the monsters and their quests, how
    to install (the installer's files, or the zip or its parts by hand, never an update zip), the tips"""
    v, f = c['version'], 'MHGU-Definitive-Edition-Installer-%s' % installer_version()
    whole = ' and '.join(filter(None, [', '.join('`%s`' % n for n in zips[:-1]), '`%s`' % zips[-1]]))
    lines = (['> **Pre-release**: a test build that may contain bugs; use it at your own discretion.', '']
             if pre else []) + \
            ['MH4U monsters in MHGU (Switch 1.4): the monsters, their arenas, music, quests and gear.', '',
             "## What's new"] + '\n'.join(news(v)).strip().split('\n') + ['', '## Monsters and quests',
             # folded: the list is long, the page's install part comes after it
             '<details><summary>On the Hub quest board (Village: on the village board)</summary>', '']
    for p in pk:
        qs = quests(p)
        for t in dict.fromkeys(t for t, _, _ in qs):
            mine = [(r.replace('Hub ', ''), q) for tt, r, q in qs if tt == t]
            lines.append('- **%s**: %s' % (t, ' · '.join('%s: %s' % (r, ', '.join('*%s*' % q for rr, q in mine if rr == r))
                                                          for r in dict.fromkeys(r for r, _ in mine))))
    lines += ['', '</details>', '', '## Install',
              '**With the installer**: download yours below and run it (an AppImage: make it executable first): %s. '
              'Tick where to install (Ryujinx, the yuzu family, an SD card...): it downloads the whole mod, and '
              'updates or removes it later.'
              % ', '.join('`%s-%s%s` (%s)' % (f, a, ext, what) for a, ext, what in INSTALLER_FILES), '',
              '**By hand**: download %s below (%s). Open the game\'s mod folder (Ryujinx: '
              'right-click MHGU > Open Mods Directory; yuzu / Eden and others: right-click MHGU > Open Mod Data '
              'Location), delete `%s` (and `%s`, its name before 2.0.0) if there, then extract %s there.'
              % (whole, 'everything in one zip' if len(zips) == 1 else 'the whole mod in %d parts, each a zip of its own'
                 % len(zips), MOD_NAME, LEGACY_NAME,
                 'the zip' if len(zips) == 1 else 'every part: they fill the same `%s` folder' % MOD_NAME), '']
    if updates:
        lines += ['> [!WARNING]',
                  '> The `%s` files are for the installer alone: each holds only the files that changed since an '
                  'earlier release, so extracting one by hand leaves the mod broken. To install by hand, download %s.'
                  % (UPDATE % ('…', '…'), whole), '']
    lines += ['- **Online**: everyone needs the same release.',
              '- **Removing the mod**: unequip its armor and weapons first (their models leave with it).']
    return '\n'.join(lines) + '\n'


def publish(out, yes):
    """REPO's draft v<release> (the tag workflow's, with the installer's files) gets the mod's files, NOTES.md as its
    text, its title and the pre-release mark; a published release is left alone"""
    body, mf = os.path.join(out, 'NOTES.md'), os.path.join(out, 'manifest.json')
    assert os.path.exists(body) and os.path.exists(mf), 'package %s first' % out
    m = json.load(open(mf, encoding='utf-8'))
    tag = 'v' + m['release']
    files = [os.path.join(out, n) for n in [z['name'] for z in m['zips'] + m.get('updates', [])] +
             [m['icons'], 'manifest.json']]
    assert all(os.path.exists(f) for f in files), 'package %s again' % out
    r = subprocess.run(['gh', 'release', 'view', tag, '--repo', REPO, '--json', 'isDraft'], capture_output=True,
                       text=True)
    if r.returncode:
        sys.exit('no release %s on %s yet: push the tag, and once .github/workflows/installer.yml has drafted it, '
                 'publish again' % (tag, REPO))
    if not json.loads(r.stdout)['isDraft']:
        sys.exit('%s on %s is published: left alone' % (tag, REPO))
    print('draft %s%s on %s gets %d files and NOTES.md:' % (tag, ' (pre-release)' if m['prerelease'] else '', REPO,
                                                           len(files)))
    for f in files: print('  ', os.path.basename(f))
    if not yes and input('upload? [y/N] ').strip().lower() != 'y':
        sys.exit('not uploaded')
    subprocess.run(['gh', 'release', 'upload', tag, '--repo', REPO, '--clobber'] + files, check=True)
    # a pre-release never takes the Latest badge (the installer installs the Latest release, pre-releases on request)
    subprocess.run(['gh', 'release', 'edit', tag, '--repo', REPO, '--title', '%s %s' % (MOD_NAME, m['release']),
                    '--notes-file', body] + (['--prerelease'] if m['prerelease'] else []), check=True)
    print('%s on %s: still a draft, for the maintainer to publish' % (tag, REPO))


def main():
    a = sys.argv[1:]
    pre = None
    if '--pre' in a:
        i = a.index('--pre')
        pre = int(a[i + 1]); assert pre > 0, '--pre N: N from 1'
        del a[i:i + 2]
    default_out = os.path.join(ROOT, 'dump', 'release', 'v' + release_id(pre))
    if not a or a[0] not in ('build', 'check', 'package', 'all', 'publish'):
        sys.exit(__doc__)
    if a[0] in ('build', 'all'):
        build()
    if a[0] == 'check':
        bad = check()
        print('releasable' if not bad else 'not releasable:\n  ' + '\n  '.join(bad))
        sys.exit(1 if bad else 0)
    if a[0] in ('package', 'all'):
        package(a[1] if len(a) > 1 else default_out, pre)
    if a[0] == 'publish':
        publish(a[1] if len(a) > 1 and not a[1].startswith('--') else default_out, '--yes' in a)


if __name__ == '__main__':
    main()
