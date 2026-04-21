#reads sweep_log.jsonl and converts to typescript for the web app to use
import json
from line_intersection_utils import load_segments

raw_segments = load_segments("line_intersection_data.txt")

def format_segments(raw):
    lines = []
    for i, ((x1, y1), (x2, y2)) in enumerate(raw):
        lines.append(f"\t\t{{ id: 's{i}', p0: {{ x: {x1}, y: {y1} }}, p1: {{ x: {x2}, y: {y2} }} }},")
    return lines

with open("sweep_log.jsonl") as f:
    records = [json.loads(line) for line in f]

steps = []

# helper func to add a step
def push(event, detail, sweep_x, highlight_ids, status_order=None, candidate_pair=None, show_intersection=None):
    s = {
        "event": event,
        "detail": detail,
        "sweepX": round(sweep_x, 6),
        "highlightIds": highlight_ids,
    }
    if status_order is not None:
        s["statusOrder"] = status_order
    if candidate_pair is not None:
        s["candidatePair"] = candidate_pair
    if show_intersection is not None:
        s["showIntersection"] = show_intersection
    steps.append(s)

# start step
first_x = min(r["x"] for r in records if r["type"] == "LEFT_ENDPOINT")
push(
    event="Start",
    detail="Sweep begins before the leftmost endpoint. No segments in the active set yet.",
    sweep_x=first_x - 4,
    highlight_ids=[],
    status_order=[],
)

# add the subsequent steps
for rec in records:
    t = rec["type"]
    if t == "LEFT_ENDPOINT":
        push(
            event="Site - left endpoint",
            detail=f"{rec['seg']} enters the active set at x={rec['x']}.",
            sweep_x=rec["x"],
            highlight_ids=[rec["seg"]],
            status_order=rec["active"],
        )
    elif t == "RIGHT_ENDPOINT":
        push(
            event="Site - right endpoint",
            detail=f"{rec['seg']} leaves the active set at x={rec['x']}. Former neighbors are now adjacent.",
            sweep_x=rec["x"],
            highlight_ids=[rec["seg"]],
            status_order=rec["active"],
        )
    elif t == "CHECK_NEIGHBORS":
        found_str = "An intersection was queued." if rec["found"] else "No intersection found."
        push(
            event="Check neighbors",
            detail=f"Testing {rec['seg1']} and {rec['seg2']} for intersection to the right of x={round(rec['x'], 2)}. {found_str}",
            sweep_x=rec["x"],
            highlight_ids=[rec["seg1"], rec["seg2"]],
            status_order=rec["active"],
            candidate_pair=[rec["seg1"], rec["seg2"]],
        )
    elif t == "INTERSECTION":
        push(
            event="Intersection event",
            detail=(
                f"{rec['seg1']} and {rec['seg2']} intersect at "
                f"({round(rec['x'], 2)}, {round(rec['y'], 2)}). "
                "Their order in the active set is swapped."
            ),
            sweep_x=rec["x"],
            highlight_ids=[rec["seg1"], rec["seg2"]],
            status_order=rec["active"],
            candidate_pair=[rec["seg1"], rec["seg2"]],
            show_intersection={"x": round(rec["x"], 6), "y": round(rec["y"], 6)},
        )
last_x = max(r["x"] for r in records if r["type"] == "RIGHT_ENDPOINT")
push(
    event="Sweep complete",
    detail="All events processed.",
    sweep_x=last_x + 4,
    highlight_ids=[],
    status_order=[],
)

def render_step(s):
    lines = ["\t\t{"]
    lines.append(f"\t\t\tevent: {json.dumps(s['event'])},")
    lines.append(f"\t\t\tdetail: {json.dumps(s['detail'])},")
    lines.append(f"\t\t\tsweepX: {s['sweepX']},")
    lines.append(f"\t\t\thighlightIds: {json.dumps(s['highlightIds'])},")
    if "statusOrder" in s:
        lines.append(f"\t\t\tstatusOrder: {json.dumps(s['statusOrder'])},")
    if "candidatePair" in s:
        lines.append(f"\t\t\tcandidatePair: {json.dumps(s['candidatePair'])},")
    if "showIntersection" in s:
        si = s["showIntersection"]
        lines.append(f"\t\t\tshowIntersection: {{ x: {si['x']}, y: {si['y']} }},")
    lines.append("\t\t},")
    return "\n".join(lines)

#final construction of typescript file
out = []
out.append("import type { LineIntersectionScenario } from '../types'")
out.append("")
out.append("export const lineIntersectionScenario: LineIntersectionScenario = {")
out.append("\ttitle: 'Line segment intersection',")
out.append("\tsegments: [")
out.extend(format_segments(raw_segments))
out.append("\t],")
out.append("\tsteps: [")
for s in steps:
    out.append(render_step(s))
out.append("\t],")
out.append("}")
ts = "\n".join(out)

with open("lineIntersectionScenario.ts", "w") as f:
    f.write(ts)
print(f"Wrote lineIntersection.ts ({len(steps)} steps)")