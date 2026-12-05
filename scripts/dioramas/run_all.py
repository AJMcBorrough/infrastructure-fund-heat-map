"""Prep and/or render every tracked country.

python3 run_all.py prep|render [--force] [--only slug,slug] [--jobs N]
"""
import json, os, re, subprocess, sys, unicodedata, concurrent.futures as cf
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get('OUT', '/tmp/out')
ART = os.path.join(HERE, '..', '..', 'art', 'dioramas')

def slug(c):
    s = unicodedata.normalize('NFKD', c).encode('ascii', 'ignore').decode().lower().replace("'", '')
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')

def countries():
    a = json.load(open(os.path.join(HERE, '..', '..', 'data', 'assets.json')))['assets']
    return sorted(set(x['country'] for x in a))

def prep(c, force):
    d = f'{OUT}/{slug(c)}'
    if not force and os.path.exists(f'{d}/scene.json'): return 'skip ' + c
    r = subprocess.run([sys.executable, '-W', 'ignore', f'{HERE}/prep.py', c, d], capture_output=True, text=True)
    open(f'{OUT}/{slug(c)}.log', 'w').write(r.stdout + r.stderr)
    return ('ok ' if r.returncode == 0 else 'FAIL ') + c

def render(c, force, samples):
    d = f'{OUT}/{slug(c)}'; png = f'{OUT}/{slug(c)}.png'
    if not force and os.path.exists(png): return 'skip ' + c
    r = subprocess.run([sys.executable, f'{HERE}/render.py', d, png, str(samples)], capture_output=True, text=True)
    open(f'{OUT}/{slug(c)}.render.log', 'w').write(r.stdout[-4000:] + r.stderr[-4000:])
    return ('ok ' if r.returncode == 0 and os.path.exists(png) else 'FAIL ') + c

def inset(c, force, samples):
    d = f'{OUT}/{slug(c)}'; png = f'{OUT}/{slug(c)}-inset.png'
    S = json.load(open(f'{d}/scene.json'))
    if not S['models']: return 'none ' + c
    if not force and os.path.exists(png): return 'skip ' + c
    r = subprocess.run([sys.executable, f'{HERE}/render.py', d, png, str(samples), S['models'][0]['id']], capture_output=True, text=True)
    return ('ok ' if r.returncode == 0 and os.path.exists(png) else 'FAIL ') + c

if __name__ == '__main__':
    mode = sys.argv[1]; force = '--force' in sys.argv
    only = None; jobs = 3; samples = 64
    for i, a in enumerate(sys.argv):
        if a == '--only': only = set(sys.argv[i + 1].split(','))
        if a == '--jobs': jobs = int(sys.argv[i + 1])
        if a == '--samples': samples = int(sys.argv[i + 1])
    cs = [c for c in countries() if not only or slug(c) in only]
    os.makedirs(OUT, exist_ok=True)
    if mode == 'prep':
        with cf.ThreadPoolExecutor(jobs) as ex:
            for r in ex.map(lambda c: prep(c, force), cs): print(r, flush=True)
    elif mode == 'inset':
        for c in cs: print(inset(c, force, samples), flush=True)
    else:
        for c in cs: print(render(c, force, samples), flush=True)
