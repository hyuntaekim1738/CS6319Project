import json
from triangulation import read_polygon

raw_boundary = read_polygon("polygon_order.txt")

def format_boundary(raw):
    lines = []
    for (x, y) in raw:
        lines.append(f"\t\t{{ x: {x}, y: {y} }},")
    return lines

with open("triangulation_sweep_log.jsonl") as f:
    records = [json.loads(line) for line in f]

def to_point(i):
    x, y = raw_boundary[i]
    return {"x": x, "y": y}

def diagonals_to_ts(diagonals):
    out = []
    for a, b in diagonals:
        out.append([to_point(a), to_point(b)])
    return json.dumps(out)

def stack_to_ts(stack):
    out = [f"v{i}" for i in stack]
    return json.dumps(out)

def render_step(s):
    lines = ["\t\t{"]
    lines.append(f"\t\t\tevent: {json.dumps(s['event'])},")
    lines.append(f"\t\t\tdetail: {json.dumps(s['detail'])},")

    if s.get('sweepX') is not None:
        lines.append(f"\t\t\tsweepX: {round(s['sweepX'],6)},")

    lines.append(f"\t\t\tdiagonals: {diagonals_to_ts(s.get('diagonals', []))},")

    if s.get('stack') is not None:
        lines.append(f"\t\t\tstackPoints: {stack_to_ts(s['stack'])},")

    lines.append("\t\t},")
    return "\n".join(lines)

steps = []
vertex_events = [r for r in records if r.get('type') == 'VERTEX_EVENT']

if vertex_events:
    first_x = min(r.get('sweepX', r.get('x', 0)) for r in vertex_events)
else:
    first_x = min(x for x, _ in raw_boundary)

# main steps
for r in vertex_events:
    # it kept failing randomlly without using get, not sure yetwhy
    steps.append({
        'event': r.get('event', r.get('kind', 'Vertex')),
        'detail': r.get('detail', ''),
        'sweepX': r.get('sweepX', r.get('x', 0)),
        'diagonals': r.get('diagonals', []),
        'stack': r.get('stack', []),
    })

done = next((r for r in records if r.get('type') == 'DONE'), None)

if done:
    last_x = max(r.get('sweepX', r.get('x', 0)) for r in vertex_events) if vertex_events else 0

    steps.append({
        'event': "Sweep complete",
        'detail': done.get('detail', ''),
        'sweepX': last_x + 4,
        'diagonals': done.get('diagonals', []),
        'stack': [],
    })

out = []

out.append("import type { TriangulationScenario } from '../types'")
out.append("")
out.append("export const triangulationScenario: TriangulationScenario = {")
out.append("\ttitle: 'Monotone polygon triangulation (sweep)',")
out.append("\tboundary: [")
out.extend(format_boundary(raw_boundary))
out.append("\t],")

out.append("\tsteps: [")
for s in steps:
    out.append(render_step(s))
out.append("\t],")
out.append("}")

ts = "\n".join(out)
with open("../../data/triangulation.ts", "w") as f:
    f.write(ts)
print(f"Wrote ../../data/triangulation.ts ({len(steps)} steps)")
