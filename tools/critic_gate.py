#!/usr/bin/env python3
"""Is Steve the star? Checked before any voice is recorded and before the final render.
  python3 tools/critic_gate.py NAME script          counts in scripts/NAME.txt + the steve-critic agent's pass
  python3 tools/critic_gate.py NAME video EP        the same, plus the edit in src/EP/plan.json
  add --sha to print the fingerprint the critic must write, --counts to skip the critic's file
Script lines carry tags in {} in the action column: WHATIF REALIZE THINK ANALOGY FACT THEORY, one pace FAST MID SLOW STILL, and cam:<move>. Clips are written CLIP(6s), the one big moment CLIP(14s big)."""
import hashlib, json, os, re, sys
import oskit   # Mac and Windows
a = [x for x in sys.argv[1:] if x[:2] != '--']; flag = {x for x in sys.argv[1:] if x[:2] == '--'}
if len(a) < 2 or a[1] not in ('script', 'video') or (a[1] == 'video' and len(a) < 3): sys.exit(__doc__)
N, mode = a[:2]; txt = open(f'scripts/{N}.txt').read(); h = hashlib.sha256(txt.encode())
if mode == 'video':
    for f in ('plan.json', 'Scenes.tsx', 'Shots.tsx', 'Kit.tsx', 'lib.tsx'): h.update(open(f'src/{a[2]}/{f}', 'rb').read().replace(b'\r\n', b'\n'))
sha = h.hexdigest()[:16]
if '--sha' in flag: print(sha); sys.exit()
bad = []; rows = []; clips = []
for l in txt.splitlines():
    if l.startswith('=='): clips += [(int(s), bool(b)) for s, b in re.findall(r'CLIP\((\d+)s( big)?\)', l)]
    elif l.strip() and l[0] != '#':
        i, t, act = [x.strip() for x in l.split('|')]; m = re.search(r'\{(.*?)\}', act)
        rows.append((i, re.sub(r'\[.*?\]', '', t), m[1].split() if m else []))
words = sum(len(re.findall(r"[\w'’-]+", t)) for _, t, _ in rows); steve = words / 1.91; clip = sum(s for s, _ in clips); total = steve + clip; mins = total / 60
has = lambda *k: sum(any(x in g for x in k) for _, _, g in rows)
def need(ok, msg): print(('ok    ' if ok else 'FAIL  ') + msg); ok or bad.append(msg)
need(clip <= .30 * total, f'clips {clip} s of about {total:.0f} s = {clip/total:.0%} (30% at most: Steve is the star)')
need(all(s <= (16 if b else 8) for s, b in clips) and sum(b for _, b in clips) <= 1, f'longest clip {max([s for s, _ in clips] or [0])} s (8 at most, one big moment up to 16)')
need(has('WHATIF', 'REALIZE', 'THINK') >= 2 * mins, f"what-if / did you realize / think about it: {has('WHATIF', 'REALIZE', 'THINK')} in {mins:.1f} min (2 a minute)")
need(has('ANALOGY') >= mins, f"analogies from the viewer's life: {has('ANALOGY')} (1 a minute)")
A = [(i, len(re.findall(r"[\w'’-]+", t)), 'ANALOGY' in g) for i, t, g in rows]; lng = [i for i, n, x in A if x and n > 12]; two = [y[0] for x, y in zip(A, A[1:]) if x[2] and y[2]]
need(not lng and not two, 'segues are 12 words at most and never two in a row (viewers came for PBB)' + (f': too long {lng}, in a row {two}' if lng or two else ''))
need(has('FACT') >= 3, f"facts: {has('FACT')} (3)"); need(has('THEORY') >= 2, f"labelled theories or rumours: {has('THEORY')} (2)")
un = [i for i, t, g in rows if 'THEORY' in g and not re.search(r'theory|chismis|what if|daw|raw|baka|hula', t, re.I)]; need(not un, 'theories are said as theories' + (': not ' + ' '.join(un) if un else ''))
P = [next((x for x in g if x in ('FAST', 'MID', 'SLOW', 'STILL')), None) for *_, g in rows]; need(all(P), 'every line has a pace' + ('' if all(P) else ': not ' + ' '.join(r[0] for r, p in zip(rows, P) if not p)))
need({'FAST', 'SLOW', 'STILL'} <= set(P), 'fast, slow and still all happen'); ch = sum(x != y for x, y in zip(P, P[1:])); need(ch >= 2 * mins, f'pace changes: {ch} (2 a minute)')
C = [next((x for x in g if x.startswith('cam:')), None) for *_, g in rows]; same = [r[0] for r, x, y in zip(rows[1:], C, C[1:]) if not y or x == y]; need(all(C) and not same, 'the camera changes on every line' + (': not ' + ' '.join(same) if same else ''))
if mode == 'video':
    p = json.load(open(f'src/{a[2]}/plan.json')); real = sum(s['n'] for s in p['snd']); need(real <= .32 * p['dur'], f"clips really playing {real:.0f} of {p['dur']:.0f} s = {real/p['dur']:.0%} (32% at most)")
    s = p.get('shots') or []; need(bool(s), 'plan.json lists its camera shots: [{"t":sec,"cam":name,"still":true?}]')
    src = open(f'src/{a[2]}/Scenes.tsx').read(); src = src[src.index('export const SH'):]; todo = sorted({x['cam'] for x in s if not re.search(rf"(?m)(^\s*|[{{,;}}]\s*)['\"]?{re.escape(x['cam'])}['\"]?\s*:", src)})
    need(not todo, 'every shot has its own drawing in Scenes.tsx' + (f': still a draft card: {" ".join(todo)}' if todo else ''))
    v = f'vo/raw/{a[2]}_engine.txt'; need(not (os.path.exists(v) and open(v).read().strip() == 'draft'), 'the voice is a real one, not the computer draft')
    gap = [round(x['t'], 1) for x, y in zip(s, s[1:] + [dict(t=p['dur'])]) if y['t'] - x['t'] > 3.5 and not x.get('still')]; need(not gap, 'a new angle, move or cut at least every 3.5 s, except planned still moments' + (f': too long at {gap}' if gap else ''))
if '--counts' not in flag:
    f = f'episodes/{N}/critic_{mode}.json'
    try: c = json.load(open(f))
    except FileNotFoundError: c = {}
    low = {k: v for k, v in c.get('scores', {}).items() if v < 8}
    need(c.get('sha') == sha, 'the critic judged exactly this version' if c else 'no critic yet: run the steve-critic agent'); need(c.get('verdict') == 'PASS' and len(c.get('scores', {})) == 10 and not low, f"critic: {c.get('verdict', 'none')} {low or ''}")
print('CRITIC GATE: PASS' if not bad else f'CRITIC GATE: STOP, {len(bad)} to fix'); sys.exit(bool(bad))
