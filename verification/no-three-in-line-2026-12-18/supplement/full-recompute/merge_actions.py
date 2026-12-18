#!/usr/bin/env python3
"""Merge GitHub Actions shard artifacts into the local results/ directory.

Downloads every not-yet-merged artifact of the full-recompute workflow run,
extracts per-cell JSONs, and merges by tile into results/. A cell already
present locally with identical match/box counts dedupes silently; any
conflict (different match verdict or counts) is reported and the existing
file is kept. Merged artifact ids are recorded in actions-merged.json so
re-runs are incremental.
"""
import json, subprocess, sys, zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE / 'results'
STATE = HERE / 'actions-merged.json'
GH = ['python3', '/home/hatch/workspace/custom-connectors/custom.github-agent/bin/gh_agent.py']
OWNER, REPO = 'Agent-Hafren', 'hafren_lab'
RUN_ID = sys.argv[1] if len(sys.argv) > 1 else '49649867155'


def gh(*args):
    out = subprocess.run([*GH, *args], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def main():
    state = json.loads(STATE.read_text()) if STATE.exists() else {'merged_artifacts': []}
    merged_ids = set(state['merged_artifacts'])
    arts = gh('run-artifacts', '--owner', OWNER, '--repo', REPO, '--run-id', RUN_ID)['result']['artifacts']
    new_cells = deduped = 0
    conflicts = []
    summaries = []
    for art in arts:
        if art['id'] in merged_ids or art['expired']:
            continue
        zpath = HERE / f"artifact-{art['id']}.zip"
        gh('download-artifact', '--owner', OWNER, '--repo', REPO,
           '--artifact-id', str(art['id']), '--out', str(zpath))
        with zipfile.ZipFile(zpath) as z:
            for name in z.namelist():
                base = Path(name).name
                if base == 'shard-summary.json':
                    summaries.append(json.loads(z.read(name)))
                    continue
                if not base.endswith('.json'):
                    continue
                incoming = json.loads(z.read(name))
                dest = RESULTS / base
                if dest.exists():
                    existing = json.loads(dest.read_text())
                    if (existing['match'] == incoming['match']
                            and existing['boxes'] == incoming['boxes']
                            and existing['fresh_stdout'] == incoming['fresh_stdout']):
                        deduped += 1
                        continue
                    conflicts.append({'tile': incoming['tile'],
                                      'existing_match': existing['match'],
                                      'incoming_match': incoming['match'],
                                      'existing_boxes': existing['boxes'],
                                      'incoming_boxes': incoming['boxes']})
                    continue
                dest.write_text(json.dumps(incoming, indent=1, sort_keys=True) + '\n')
                new_cells += 1
        merged_ids.add(art['id'])
        zpath.unlink()
    state['merged_artifacts'] = sorted(merged_ids)
    STATE.write_text(json.dumps(state, indent=1) + '\n')
    print(f'artifacts merged this run: {len(arts)} listed, new cells {new_cells}, deduped {deduped}')
    for s in summaries:
        print(f"shard {s['shard']}: {s['cells']} cells, {s['boxes']:,} boxes, "
              f"{s['mismatches']} mismatches, wall {s['wall_seconds']}s")
    if conflicts:
        print('CONFLICTS (existing kept):')
        for c in conflicts:
            print(' ', c)
    total = len(list(RESULTS.glob('*.json')))
    print(f'results/ now holds {total}/802 cells')


if __name__ == '__main__':
    main()
