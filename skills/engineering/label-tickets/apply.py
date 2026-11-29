#!/usr/bin/env python3
"""Merge rule-based and judged labels, report, then add them. Never removes a label.

usage: apply.py <rubric.json> <todo.json> <judged0.json> [judged1.json ...]
                [--report report.md] [--dry-run]

A judged file maps ticket id -> {"add": [label name or id, ...],
"no_repo": true (no code change, so no repo label), "human": "<why unclear>"}.
Every ticket in todo.json with a gap needs an entry; entries for tickets that are
not in todo.json are ignored. A missing Pillar alone is not reported. Runs `exponential` with the
inherited HOME, like fetch.py.
"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

argv = sys.argv[1:]
dry = '--dry-run' in argv
report_path = argv[argv.index('--report') + 1] if '--report' in argv else None
files = [x for i, x in enumerate(argv) if not x.startswith('--') and (i == 0 or argv[i - 1] != '--report')]
if len(files) < 3:
    sys.exit(__doc__)

R = json.load(open(files[0]))
todo = json.load(open(files[1]))
judged = {}
for f in files[2:]:
    judged.update(json.load(open(f)))

labels = {e['id']: e for k in ('pillar', 'repo', 'type', 'topic') for e in R[k]}
by_name = {e['name'].lower(): e for e in labels.values()}
repo_ids = {e['id'] for e in R['repo']}

tickets = {t['id']: t for t in todo['tickets']}
need = {tid for tid, t in tickets.items() if t['gaps']}
missing = need - set(judged)
judged = {k: v for k, v in judged.items() if k in tickets}
bad = sorted({x for j in judged.values() for x in j.get('add', [])
              if x not in labels and x.lower() not in by_name})
if missing or bad:
    sys.exit(f'refusing: {len(missing)} tickets not judged, '
             f'labels not in the rubric: {", ".join(bad) or "none"}')

plan, human = [], []
for tid, t in sorted(tickets.items(), key=lambda kv: kv[1]['n']):
    j = judged.get(tid, {})
    have = {x['id'] for x in t['current']}
    add = {a['id']: a['why'] for a in t['rule_adds']}
    for x in j.get('add', []):
        e = labels.get(x) or by_name[x.lower()]
        add.setdefault(e['id'], 'judged')
        if e.get('implies') and e['implies'].lower() in by_name:
            add.setdefault(by_name[e['implies'].lower()]['id'], f'implied by {e["name"]}')
    add = {k: v for k, v in add.items() if k not in have}
    after = have | set(add)
    left = [] if after & repo_ids or j.get('no_repo') else ['repo label']
    if add:
        plan.append((t, add))
    if left:
        human.append((t, left, j.get('human') or 'no clear-cut label'))


def names(ids):
    return ', '.join(f'`{labels[i]["name"]}`' for i in ids)


lines = [f'# Label sweep: {"dry run" if dry else "applied"}', '',
         f'{todo["counts"]["open"]} open tickets. {len(plan)} get labels added '
         f'({sum(len(a) for _, a in plan)} labels). {len(human)} left for a human.', '',
         '## Added' if not dry else '## To add', '', '| # | Title | Add | Why |', '|---|---|---|---|']
for t, add in plan:
    why = '; '.join(sorted(set(add.values())))
    lines.append(f'| {t["n"]} | {t["title"][:70]} | {names(add)} | {why} |')
lines += ['', '## Left for a human', '', '| # | Title | Missing | Note |', '|---|---|---|---|']
for t, left, note in human:
    lines.append(f'| {t["n"]} | {t["title"][:70]} | {" and ".join(left)} | {note} |')
report = '\n'.join(lines) + '\n'
if report_path:
    open(report_path, 'w').write(report)
print(report if not report_path else f'report -> {report_path}')
print(f'{len(plan)} tickets to label, {len(human)} left for a human')
if dry:
    sys.exit(0)


def write(item):
    t, add = item
    cmd = ['exponential', 'tickets', 'update', '--id', t['id']]
    for i in add:
        cmd += ['--add-label', i]
    r = subprocess.run(cmd, capture_output=True, text=True)
    return t, add, r.returncode, r.stderr[:200]


from tags import tags_for  # noqa: E402  (needs auth, so only on a real run)

fail = 0
with ThreadPoolExecutor(4) as pool:
    for t, add, code, err in pool.map(write, plan):
        got = set() if code else {x['id'] for x in tags_for(t['id'])}
        lost = {x['id'] for x in t['current']} - got
        if code or not set(add) <= got or lost:
            fail += 1
            print('FAIL', t['n'], err or f'read back: missing {names(set(add) - got)}, lost {len(lost)}')
print(f'wrote and read back {len(plan) - fail}, failed {fail}')
sys.exit(1 if fail else 0)
