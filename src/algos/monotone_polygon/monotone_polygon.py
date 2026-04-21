
import json

class Vertex:
    def __init__(self, x, y, index):
        self.x = x
        self.y = y
        self.index = index
        self.kind = None# start, end, split, merge, upper, lower

    def __repr__(self):
        return f"V{self.index}({self.x},{self.y},{self.kind})"
 
class Edge: 
    def __init__(self, u, v):
        self.u = u
        self.v = v
        self.helper = None

    def y_at_x(self, x):
        dx = self.v.x - self.u.x
        if abs(dx) < .000001:
            return min(self.u.y, self.v.y)
        t = (x - self.u.x) / dx
        return self.u.y + t * (self.v.y - self.u.y)

    def __repr__(self):
        return f"E({self.u.index}->{self.v.index})"

# sweepline helpers
def sl_resort(sweep_line, x):
    eps = .000001
    sweep_line.sort(key=lambda e: (e.y_at_x(x), e.y_at_x(x + eps), e.u.index, e.v.index))

def sl_insert(sweep_line, edge, y):
    sweep_line.append(edge)
    sl_resort(sweep_line, y)

def sl_remove(sweep_line, edge):
    sweep_line[:] = [e for e in sweep_line if e is not edge]

def sl_edge_above(sweep_line, v):
    candidates = [e for e in sweep_line if e.y_at_x(v.x) > v.y and e.u is not v and e.v is not v]
    return min(candidates, key=lambda e: e.y_at_x(v.x)) if candidates else None

def sl_edge_below(sweep_line, v):
    candidates = [e for e in sweep_line if e.y_at_x(v.x) < v.y and e.u is not v and e.v is not v]
    return max(candidates, key=lambda e: e.y_at_x(v.x)) if candidates else None
 
def orient(o, a, b):
    return (a.x - o.x) * (b.y - o.y) - (a.y - o.y) * (b.x - o.x)
 
def classify_vertex(prev, v, nxt, vertices_list):
    def key(u):
        return (u.x, u.y)
    both_right = key(prev) > key(v) and key(nxt) > key(v)
    both_left = key(prev) < key(v) and key(nxt) < key(v)
    reflex = orient(prev, v, nxt) > 0

    if both_right and not reflex:
        return "start"
    if both_right and reflex:
        return "split"
    if both_left and not reflex:
        return "end"
    if both_left and reflex:
        return "merge"

    # upper lower, shoot ray up to determine if polygon interior is above the vertex
    crossings = 0
    n = len(vertices_list)
    for i in range(n):
        a = vertices_list[i]
        b = vertices_list[(i + 1) % n]
        if a is v or b is v:
            continue
        if min(a.x, b.x) < v.x <= max(a.x, b.x):
            t = (v.x - a.x) / (b.x - a.x)
            y_intersect = a.y + t * (b.y - a.y)
            if y_intersect > v.y:
                crossings += 1
    return "lower" if crossings % 2 == 1 else "upper"

#from the notes
def fix(v, edge, diagonals):
    if edge is None:
        return
    if edge.helper is not None and edge.helper.kind == "merge":
        diagonals.append((v.index, edge.helper.index))
        return (v.index, edge.helper.index)
    return None

def run_monotone_partition(vertices, log_file=None):
    n = len(vertices)

    edges = [Edge(vertices[i], vertices[(i + 1) % n]) for i in range(n)]
    inc_out = {i: edges[i] for i in range(n)} # edge leaving vertex i
    inc_in  = {i: edges[(i - 1) % n] for i in range(n)} # edge entering vertex i

    # classify all vertices
    for i in range(n):
        vertices[i].kind = classify_vertex(vertices[(i - 1) % n], vertices[i], vertices[(i + 1) % n], vertices)
    # sort events by x, then y
    events = sorted(vertices, key=lambda v: (v.x, v.y))

    sweep_line = [] 
    diagonals = []

    def write(record):
        if log_file is not None:
            log_file.write(json.dumps(record) + "\n")
    write({
        "type": "INIT",
        "boundary": [{"x": v.x, "y": v.y} for v in vertices],
        "detail": "Initialized monotone sweep with polygon boundary.",
    })

    def diagonals_as_indices():
        return [[a, b] for a, b in diagonals]

    def edge_id(edge):
        return f"e{edge.u.index}-{edge.v.index}"

    def active_edge_ids():
        return [edge_id(e) for e in sweep_line[::-1]]

    def helper_update(edge):
        if edge.helper is None:
            return f"helper({edge_id(edge)}) unchanged"
        return f"helper({edge_id(edge)}) = v{edge.helper.index}"

    def helper_updates(*edges):
        seen = set()
        parts = []
        for edge in edges:
            if edge is None:
                continue
            eid = edge_id(edge)
            if eid in seen:
                continue
            seen.add(eid)
            parts.append(helper_update(edge))
        return ", ".join(parts)

    for v in events:
        e_out = inc_out[v.index]
        e_in  = inc_in[v.index]

        if v.kind == "start":
            e_out.helper = v
            e_in.helper  = v
            sl_insert(sweep_line, e_out, v.x)
            sl_insert(sweep_line, e_in,  v.x)
            upper = e_out if e_out.v.y >= e_in.u.y else e_in
            upper.helper = v
            write({
                "type": "VERTEX_EVENT",
                "kind": v.kind,
                "x": v.x,
                "vertexIndex": v.index,
                "detail": (
                    f"Start vertex: inserted adjacent edges {e_out} and {e_in}; "
                    f"{helper_updates(e_out, e_in, upper)}."
                ),
                "diagonals": diagonals_as_indices(),
                "highlightVertexIndices": [v.index],
                "active": active_edge_ids(),
            })
        elif v.kind == "end":
            upper = e_out if e_out.u.y >= e_in.u.y else e_in
            diag = fix(v, upper, diagonals)
            if diag is not None:
                write({
                    "type": "DIAGONAL_ADDED",
                    "x": v.x,
                    "a": diag[0],
                    "b": diag[1],
                    "reason": "helper(edge) is merge",
                    "diagonals": diagonals_as_indices(),
                })
            sl_remove(sweep_line, e_out)
            sl_remove(sweep_line, e_in)
            write({
                "type": "VERTEX_EVENT",
                "kind": v.kind,
                "x": v.x,
                "vertexIndex": v.index,
                "detail": (
                    f"End vertex: fixed helper via {upper} and removed incident edges; "
                    f"{helper_update(upper)} before removal."
                ),
                "diagonals": diagonals_as_indices(),
                "highlightVertexIndices": [v.index],
                "active": active_edge_ids(),
            })
        elif v.kind == "split":
            above = sl_edge_above(sweep_line, v)
            diag_note = ""
            if above is not None:
                diagonals.append((v.index, above.helper.index))
                write({
                    "type": "DIAGONAL_ADDED",
                    "x": v.x,
                    "a": v.index,
                    "b": above.helper.index,
                    "reason": "split vertex connected to helper(above)",
                    "diagonals": diagonals_as_indices(),
                })
                diag_note = f" Diagonal added: v{v.index}->v{above.helper.index}."
                above.helper = v
            bottom_incident = e_out if e_out.v.y <= e_in.u.y else e_in
            bottom_incident.helper = v
            sl_insert(sweep_line, e_out, v.x)
            sl_insert(sweep_line, e_in,  v.x)
            write({
                "type": "VERTEX_EVENT",
                "kind": v.kind,
                "x": v.x,
                "vertexIndex": v.index,
                "detail": (
                    "Split vertex: connected to helper above and set helper of bottom incident edge; "
                    f"{helper_updates(above, bottom_incident)}.{diag_note}"
                ),
                "diagonals": diagonals_as_indices(),
                "highlightVertexIndices": [v.index],
                "active": active_edge_ids(),
            })
        elif v.kind == "merge":
            above = sl_edge_above(sweep_line, v)
            below = sl_edge_below(sweep_line, v)
            diag1 = fix(v, above, diagonals)
            if diag1 is not None:
                write({
                    "type": "DIAGONAL_ADDED",
                    "x": v.x,
                    "a": diag1[0],
                    "b": diag1[1],
                    "reason": "helper(edge) is merge",
                    "diagonals": diagonals_as_indices(),
                })
            diag2 = fix(v, below, diagonals)
            if diag2 is not None:
                write({
                    "type": "DIAGONAL_ADDED",
                    "x": v.x,
                    "a": diag2[0],
                    "b": diag2[1],
                    "reason": "helper(edge) is merge",
                    "diagonals": diagonals_as_indices(),
                })
            sl_remove(sweep_line, e_out)
            sl_remove(sweep_line, e_in)
            if above is not None:
                above.helper = v
            write({
                "type": "VERTEX_EVENT",
                "kind": v.kind,
                "x": v.x,
                "vertexIndex": v.index,
                "detail": (
                    "Merge vertex: fixed above/below helpers and removed incident edges; "
                    + (f"{helper_update(above)}." if above is not None else "no above edge.")
                ),
                "diagonals": diagonals_as_indices(),
                "highlightVertexIndices": [v.index],
                "active": active_edge_ids(),
            })
        elif v.kind == "upper":
            if e_in.u.x < v.x:
                left_edge, right_edge = e_in, e_out
            else:
                left_edge, right_edge = e_out, e_in
            diag = fix(v, left_edge, diagonals)
            if diag is not None:
                write({
                    "type": "DIAGONAL_ADDED",
                    "x": v.x,
                    "a": diag[0],
                    "b": diag[1],
                    "reason": "helper(edge) is merge",
                    "diagonals": diagonals_as_indices(),
                })
            sl_remove(sweep_line, left_edge)
            right_edge.helper = v
            sl_insert(sweep_line, right_edge, v.x)
            write({
                "type": "VERTEX_EVENT",
                "kind": v.kind,
                "x": v.x,
                "vertexIndex": v.index,
                "detail": (
                    f"Upper vertex: replaced {left_edge} with {right_edge}; "
                    f"{helper_update(right_edge)}."
                ),
                "diagonals": diagonals_as_indices(),
                "highlightVertexIndices": [v.index],
                "active": active_edge_ids(),
            })
        elif v.kind == "lower":
            # v is the lower endpoint of its left incident edge
            if e_in.u.x < v.x:
                left_edge, right_edge = e_in, e_out
            else:
                left_edge, right_edge = e_out, e_in
            above = sl_edge_above(sweep_line, v)
            diag = fix(v, above, diagonals)
            if diag is not None:
                write({
                    "type": "DIAGONAL_ADDED",
                    "x": v.x,
                    "a": diag[0],
                    "b": diag[1],
                    "reason": "helper(edge) is merge",
                    "diagonals": diagonals_as_indices(),
                })
            sl_remove(sweep_line, left_edge)
            right_edge.helper = v
            sl_insert(sweep_line, right_edge, v.x)
            if above is not None:
                above.helper = v
            write({
                "type": "VERTEX_EVENT",
                "kind": v.kind,
                "x": v.x,
                "vertexIndex": v.index,
                "detail": (
                    f"Lower vertex: checked edge above and replaced {left_edge} with {right_edge}; "
                    f"{helper_updates(right_edge, above)}."
                ),
                "diagonals": diagonals_as_indices(),
                "highlightVertexIndices": [v.index],
                "active": active_edge_ids(),
            })
    write({
        "type": "DONE",
        "detail": "All monotone partition events processed.",
        "diagonals": diagonals_as_indices(),
    })
    return diagonals

def sweep(vertices):
    return run_monotone_partition(vertices, log_file=None)

def load_polygon(path):
    vertices = []
    with open(path) as f:
        for i, line in enumerate(f):
            line = line.strip()
            if not line:
                continue
            x, y = map(float, line.split())
            vertices.append(Vertex(x, y, i))
    return vertices
 
if __name__ == "__main__":
    vertices = load_polygon("polygon_order.txt")
    print(f"Loaded {len(vertices)} vertices.")
    with open("monotone_sweep_log.jsonl", "w") as log_file:
        diagonals = run_monotone_partition(vertices, log_file)

    print("Wrote monotone_sweep_log.jsonl")