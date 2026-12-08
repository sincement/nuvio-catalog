import json, os, pathlib, random, re, urllib.request

BASE = 'https://api.nuvio.tv'
KEY = 'sb_publishable_1Clq8rlTVACkdcZuqr6_AD__xUUC_EN'
PAGE = 100

def post(path, body, token=None):
    headers = {'apikey': KEY, 'Content-Type': 'application/json'}
    if token: headers['Authorization'] = 'Bearer ' + token
    req = urllib.request.Request(BASE + path, json.dumps(body).encode(), headers)
    try:
        with urllib.request.urlopen(req, timeout=45) as r: return json.load(r)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f'API request failed: HTTP {e.code}') from None

def pull():
    if os.environ.get('PUBLIC_LIBRARY') != 'yes':
        raise RuntimeError('Set PUBLIC_LIBRARY=yes only if you accept public catalog hosting.')
    profile = int(os.getenv('NUVIO_PROFILE_ID') or '1')
    if not 1 <= profile <= 6: raise ValueError('Profile must be 1–6')
    if not os.getenv('NUVIO_EMAIL') or not os.getenv('NUVIO_PASSWORD'):
        raise RuntimeError('Set NUVIO_EMAIL and NUVIO_PASSWORD in repository Actions secrets.')
    token = post('/auth/v1/token?grant_type=password', {'email': os.environ['NUVIO_EMAIL'], 'password': os.environ['NUVIO_PASSWORD']})['access_token']
    rows = []
    for offset in range(0, 100000, 500):
        batch = post('/rest/v1/rpc/sync_pull_library', {'p_profile_id': profile, 'p_limit': 500, 'p_offset': offset}, token)
        if not isinstance(batch, list): raise ValueError('Unexpected library response')
        rows.extend(batch)
        if len(batch) < 500: return rows
    raise RuntimeError('Pagination safety limit reached')

def title_key(name):
    full = name.strip().casefold()
    return (re.sub(r'^(?:the|an|a)\s+', '', full) or full, full)

def meta(row):
    ident = row.get('content_id', '')
    if not isinstance(ident, str) or not re.fullmatch(r'(?:tt\d+|tmdb:\d+)', ident): return None
    if row.get('content_type') not in ('movie', 'series') or not row.get('name'): return None
    out = {'id': ident, 'type': row['content_type'], 'name': row['name']}
    poster = row.get('poster')
    # Reconstruct only recognized public image paths; never publish private addon URLs.
    if isinstance(poster, str) and re.fullmatch(r'https://image\.tmdb\.org/t/p/[a-zA-Z0-9_]+/[a-zA-Z0-9_.-]+', poster): out['poster'] = poster
    elif isinstance(poster, str) and re.fullmatch(r'https://images\.metahub\.space/poster/(?:small|medium|large)/tt\d+/img', poster): out['poster'] = poster
    elif isinstance(poster, str) and re.fullmatch(r'https://m\.media-amazon\.com/images/M/[a-zA-Z0-9_.@-]+', poster): out['poster'] = poster
    elif ident.startswith('tt'): out['poster'] = f'https://images.metahub.space/poster/medium/{ident}/img'
    if row.get('release_info'): out['releaseInfo'] = str(row['release_info'])
    return out

def build(rows, root, repository=None):
    root = pathlib.Path(root)
    def write(path, data):
        p = root / path; p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
    sort = os.getenv('CATALOG_SORT') or 'title'
    if sort not in ('recent','oldest','title','release'): raise ValueError('Invalid CATALOG_SORT')
    ordered = sorted(rows, key=lambda r: r.get('added_at') or 0, reverse=True)
    seen = set(); items = []
    for row in ordered:
        m = meta(row)
        if m and (m['type'], m['id']) not in seen:
            seen.add((m['type'], m['id'])); items.append(m)
    manifest = {'id':'ca.3hpm.nuvio.library', 'version':'0.2.0', 'name':'Nuvio Library by 3HPM', 'description':'Personal saved movies and series, refreshed by GitHub Actions.', 'resources':['catalog'], 'types':['movie','series'], 'catalogs':[]}
    for kind, label in [('movie','Movies'),('series','Series')]:
        recent = [m for m in items if m['type']==kind]
        main = list(recent)
        if sort == 'oldest': main.reverse()
        if sort == 'title': main.sort(key=lambda m:title_key(m['name']))
        if sort == 'release': main.sort(key=lambda m:m.get('releaseInfo',''), reverse=True)
        shuffled = list(recent); random.shuffle(shuffled)
        for ident, name, entries in [('library','My '+label,main),('recent','Recently Added '+label,recent[:100]),('random','Random '+label,shuffled)]:
            manifest['catalogs'].append({'type':kind,'id':ident,'name':name,'extra':[{'name':'skip','isRequired':False}]})
            prefix = f'catalog/{kind}/{ident}'
            write(prefix+'.json',{'metas':entries[:PAGE]})
            # Generate arbitrary offsets for clients using smaller page increments.
            for offset in range(len(entries)+1):
                if offset == 0 or offset % 25 == 0 or offset == len(entries):
                    write(f'{prefix}/skip={offset}.json',{'metas':entries[offset:offset+PAGE]})
            write(f'{prefix}/skip={((len(entries)+99)//100)*100}.json',{'metas':[]}) if entries else None
    write('manifest.json',manifest)
    (root/'.nojekyll').touch()
    site = pathlib.Path(__file__).resolve().parent / 'site'
    installer = (site / 'index.html').read_text(encoding='utf-8')
    project = (site / 'about.html').read_text(encoding='utf-8')
    official = (repository if repository is not None else os.getenv('GITHUB_REPOSITORY', '')).casefold() == 'chreid1973/nuvio-library-catalog'
    (root / 'install.html').write_text(installer, encoding='utf-8')
    (root / 'about.html').write_text(project, encoding='utf-8')
    (root / 'index.html').write_text(project if official else installer, encoding='utf-8')
    print(f'Generated {len(items)} unique supported titles; {len(rows)-len(items)} duplicate or unsupported entries omitted.')

if __name__ == '__main__': build(pull(), 'public')
