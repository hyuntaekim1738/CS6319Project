#reads sweep_log.jsonl and converts to typescript for the web app to use
import json
from monotone_polygon_utils import read_polygon

raw_boundary = read_polygon("polygon_order.txt")

def format_boundary(raw):
    lines = []
    for (x, y) in raw:
        lines.append(f"\t\t{{ x: {x}, y: {y} }},")
    return lines

with open("monotone_sweep_log.jsonl") as f:
    records = [json.loads(line) for line in f]

steps = []

def to_point(idx):
    x, y = raw_boundary[idx]
    return {"x": x, "y": y}

def diagonals_to_points(diagonals):
    out = []
    for a, b in diagonals:
        out.append([to_point(a), to_point(b)])
    return out

# helper func to add a step
def push(event, detail, sweep_x, diagonals, highlight_vertex_indices=None, status_order=None):
    s = {
        "event": event,
        "detail": detail,
        "sweepX": round(sweep_x, 6),
        "diagonals": diagonals_to_points(diagonals),
    }
    if highlight_vertex_indices is not None:
        s["highlightIds"] = [f"v{idx}" for idx in highlight_vertex_indices]
    if status_order is not None:
        s["statusOrder"] = status_order
    steps.append(s)

vertex_events = [r for r in records if r["type"] == "VERTEX_EVENT"]
done_record = next((r for r in records if r["type"] == "DONE"), {"diagonals": []})

# start step
if vertex_events:
    first_x = min(r["x"] for r in vertex_events)
else:
    first_x = min(x for x, _ in raw_boundary)

push(
    event="Start",
    detail="Sweep begins before the leftmost vertex. No diagonals yet.",
    sweep_x=first_x - 4,
    diagonals=[],
    highlight_vertex_indices=[],
)

# add the subsequent steps
for rec in records:
    t = rec["type"]

    if t == "VERTEX_EVENT":
        kind_label = rec["kind"].capitalize()
        push(
            event=f"{kind_label} vertex",
            detail=rec["detail"],
            sweep_x=rec["x"],
            diagonals=rec["diagonals"],
            highlight_vertex_indices=rec.get("highlightVertexIndices", []),
            status_order=rec.get("active", []),
        )

# end step
if vertex_events:
    last_x = max(r["x"] for r in vertex_events)
else:
    last_x = max(x for x, _ in raw_boundary)
push(
    event="Sweep complete",
    detail="All events processed.",
    sweep_x=last_x + 4,
    diagonals=done_record["diagonals"],
    highlight_vertex_indices=[],
)

def render_step(s):
    lines = ["\t\t{"]
    lines.append(f"\t\t\tevent: {json.dumps(s['event'])},")
    lines.append(f"\t\t\tdetail: {json.dumps(s['detail'])},")
    lines.append(f"\t\t\tsweepX: {s['sweepX']},")
    lines.append(f"\t\t\tdiagonals: {json.dumps(s['diagonals'])},")
    if "highlightIds" in s:
        lines.append(f"\t\t\thighlightIds: {json.dumps(s['highlightIds'])},")
    if "statusOrder" in s:
        lines.append(f"\t\t\tstatusOrder: {json.dumps(s['statusOrder'])},")
    lines.append("\t\t},")
    return "\n".join(lines)

#final construction of typescript file
out = []
out.append("import type { MonotoneScenario } from '../types'")
out.append("")
out.append("export const monotoneScenario: MonotoneScenario = {")
out.append("\ttitle: 'Monotone subdivision (sweep)',")
out.append("\tboundary: [")
out.extend(format_boundary(raw_boundary))
out.append("\t],")
out.append("\tsteps: [")
for s in steps:
    out.append(render_step(s))
out.append("\t],")
out.append("}")

ts = "\n".join(out)
with open("../../data/monotonePolygon.ts", "w") as f:
    f.write(ts)
print(f"Wrote ../../data/monotonePolygon.ts ({len(steps)} steps)")
