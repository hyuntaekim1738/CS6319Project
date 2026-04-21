import json

class Vertex:
    def __init__(self, x: float, y: float, index: int):
        self.x = x
        self.y = y
        self.index = index
        self.chain = None# top or bottom chain

    def __repr__(self):
        return f"V{self.index}({self.x},{self.y},{self.chain})"

# follows exact same logic as montone.py
def orient(o, a, b):
    return (a.x - o.x) * (b.y - o.y) - (a.y - o.y) * (b.x - o.x)

def label_chains(vertices):
    n = len(vertices)
    left  = min(range(n), key=lambda i: (vertices[i].x, vertices[i].y))
    right = max(range(n), key=lambda i: (vertices[i].x, vertices[i].y))
    # walk from left to right going forward = top chain
    top = set()
    i = left
    while i != right:
        top.add(i)
        i = (i + 1) % n
    top.add(right)

    for v in vertices:
        if v.index in top:
            v.chain = "top"
        else:
            v.chain = "bottom"
    vertices[left].chain  = "top"
    vertices[right].chain = "top"

def different_chains(v1, v2):
    return v1.chain != v2.chain

def triangulate_monotone_polygon(vertices, log_file=None):
    n = len(vertices)
  
    events = sorted(vertices, key=lambda v: (v.x, v.y))
    S = []
    diagonals = []

    def write(record):
        if log_file is not None:
            log_file.write(json.dumps(record) + "\n")

    write({
        "type": "INIT",
        "boundary": [{"x": v.x, "y": v.y} for v in vertices],
        "detail": "Initialized triangulation sweep with polygon boundary.",
    })

    S.append(events[0])
    S.append(events[1])

    # initial sweep start record after first two vertices pushed
    first_x = events[1].x if len(events) > 1 else (min(v.x for v in events) if events else 0)
    write({
        "type": "VERTEX_EVENT",
        "event": "Start sweep",
        "detail": "Sweep starts after the first two vertices are pushed; stack initialisation.",
        "sweepX": first_x,
        "diagonals": [],
        "stack": [events[0].index, events[1].index] if len(events) > 1 else ([events[0].index] if events else []),
        "vertexIndex": events[1].index if len(events) > 1 else (events[0].index if events else None),
        "highlightVertexIndices": [events[1].index] if len(events) > 1 else ([events[0].index] if events else []),
    })
    for j in range(2, n-1):
        print(j)
        vj = events[j]
        if different_chains(vj, S[-1]):
            # pop all vertices from S
            popped = []
            while len(S) > 0:
                u = S.pop()
                popped.append(u.index)
                if len(S) != 0:# don't add diagonal to the last popped vertex
                    diagonals.append((vj.index, u.index))
            write({
                "type": "VERTEX_EVENT",
                "event": "Opposite chain",
                "detail": "Reached opposite chain. Drained stack and added diagonals.",
                "sweepX": vj.x,
                "diagonals": [[a, b] for a, b in diagonals],
                "stack": [events[j-1].index, vj.index],
                "vertexIndex": vj.index,
                "highlightVertexIndices": [vj.index],
            })
            last = events[j-1]
            # push vj-1 and vj
            S.append(last) 
            S.append(vj)
        else:
            before_count = len(diagonals)
            while len(S) >= 2:
                top = S[-1]
                second_top = S[-2]
                if (vj.chain == "bottom" and orient(second_top, top, vj) > 0) or \
                   (vj.chain == "top" and orient(second_top, top, vj) < 0):
                    S.pop()
                    u = S[-1]
                    diagonals.append((vj.index, u.index))
                else:
                    break
            S.append(vj)
            added_any = len(diagonals) > before_count
            write({
                "type": "VERTEX_EVENT",
                "event": "Push chain",
                "detail": "Consecutive vertices on same chain are pushed onto the stack." if added_any else "Vertex pushed: no diagonals were added (vertex just added to chain).",
                "sweepX": vj.x,
                "diagonals": [[a, b] for a, b in diagonals],
                "stack": [v.index for v in S],
                "vertexIndex": vj.index,
                "highlightVertexIndices": [vj.index],
            })
    write({
        "type": "VERTEX_EVENT",
        "event": "End vertex",
        "detail": "All vertices popped from S.",
        "sweepX": events[-1].x,
        "diagonals": [[a, b] for a, b in diagonals],
        "stack": [],
        "vertexIndex": events[-1].index,
        "highlightVertexIndices": [],
    })
    print("Final Diagonals")
    if diagonals:
        for a, b in diagonals:
            print(f"V{a}--V{b}")
    else:
        print("No diagonals added")
        write({
            "type": "VERTEX_EVENT",
            "event": "No diagonals added",
            "detail": "No diagonals were produced; vertices were only pushed onto chains per the algorithm.",
            "sweepX": first_x,
            "diagonals": [],
            "stack": [v.index for v in S],
            "vertexIndex": events[-1].index if events else None,
            "highlightVertexIndices": [v.index for v in S],
        })
    write({
        "type": "DONE",
        "detail": "All events processed.",
        "diagonals": [[a, b] for a, b in diagonals],
    })
    return diagonals

def read_polygon(filename):
    points = []
    with open(filename, 'r') as f:
        for line in f:
            x, y = map(int, line.split())
            points.append((x, y))
    return points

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

def save_diagonals(diagonals, filename):
    with open(filename, 'w') as f:
        for d1, d2 in diagonals:
            f.write(f"{d1} {d2}\n")

if __name__ == "__main__":
    vertices = load_polygon("polygon_order.txt")
    label_chains(vertices)
    with open("triangulation_sweep_log.jsonl", "w") as log_file:
        diagonals = triangulate_monotone_polygon(vertices, log_file=log_file)
    save_diagonals(diagonals, "diagonals.txt")
    print("Wrote triangulation_sweep_log.jsonl")