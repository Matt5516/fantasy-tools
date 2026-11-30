"""Fantasy playoff schedule (Weeks 15-17) from the nflverse games file.
load(season) returns {'season', 'weeks': [15, 16, 17], 'teams': {TEAM: {'15': ['OPP', 'H'|'A'] or None, ...}}} and caches it in data/playoff-schedule.json.
If the download fails the last cached data is used; None if there is none."""
import csv, io, json, pathlib, urllib.request
ROOT = pathlib.Path(__file__).resolve().parent.parent
CACHE = ROOT / 'data' / 'playoff-schedule.json'
URL = 'https://github.com/nflverse/nfldata/raw/master/data/games.csv'
WEEKS = (15, 16, 17)

def compute(text, season):
    games = {}
    for r in csv.DictReader(io.StringIO(text)):
        if r.get('season') != str(season) or (r.get('game_type') or 'REG') != 'REG': continue
        try: wk = int(r['week'])
        except (KeyError, ValueError): continue
        if wk not in WEEKS or not r.get('home_team') or not r.get('away_team'): continue
        games[(r['home_team'], wk)] = [r['away_team'], 'H']
        games[(r['away_team'], wk)] = [r['home_team'], 'A']
    teams = {}
    for t in sorted({t for t, _ in games}):
        teams[t] = {str(w): games.get((t, w)) for w in WEEKS}
    return {'season': str(season), 'weeks': list(WEEKS), 'teams': teams}

def load(season):
    try:
        with urllib.request.urlopen(urllib.request.Request(URL, headers={'User-Agent': 'dynastymath-build'}), timeout=60) as f:
            d = compute(f.read().decode('utf-8'), season)
        if len(d['teams']) >= 28:
            CACHE.write_text(json.dumps(d, separators=(',', ':')))
            return d
    except Exception as e:
        print(f'playoff schedule: download failed ({e})')
    try:
        d = json.loads(CACHE.read_text())
        return d if d.get('season') == str(season) and d.get('teams') else None
    except Exception:
        return None
