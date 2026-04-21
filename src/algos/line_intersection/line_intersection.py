#runs line intersection algo on data and writes to jsonl file to be processed
from line_intersection_utils import load_segments
import json

class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y
    
    def __lt__(self, other):
        if self.x != other.x:
            return self.x < other.x
        return self.y < other.y
    
    def __eq__(self, other):
        return self.x == other.x and self.y == other.y
    
    def __repr__(self):
        return f"({self.x}, {self.y})"

class Segment:
    def __init__(self, p1, p2, seg_id):
        # make sure p1 is the left endpoint, this is a just in case thing
        if p1[0] > p2[0] or (p1[0] == p2[0] and p1[1] > p2[1]):
            p1, p2 = p2, p1
        self.p1 = Point(p1[0], p1[1])
        self.p2 = Point(p2[0], p2[1])
        self.id = seg_id
    
    def __repr__(self):
        return f"Seg{self.id}: {self.p1}-{self.p2}"
    
    #get the y coordinate of this segment at a given x coordinate
    def y_at(self, x):
        # linear interpolation
        t = (x - self.p1.x) / (self.p2.x - self.p1.x)
        return self.p1.y + t * (self.p2.y - self.p1.y)

#returns intersection point of the segs if they intersect to the right of the sweepline
def segments_intersect(seg1, seg2, x_sweep):
    epsilon = .000001
    p1, p2 = (seg1.p1.x, seg1.p1.y), (seg1.p2.x, seg1.p2.y)
    p3, p4 = (seg2.p1.x, seg2.p1.y), (seg2.p2.x, seg2.p2.y)
    
    #first check if the x coordinates even overlap, only consider x > sweep
    min_x1, max_x1 = min(p1[0], p2[0]), max(p1[0], p2[0])
    min_x2, max_x2 = min(p3[0], p4[0]), max(p3[0], p4[0])
    if max(min_x1, min_x2) > min(max_x1, max_x2):
        return None
    #parametric method of finding intersection
    x1, y1 = p1
    x2, y2 = p2
    x3, y3 = p3
    x4, y4 = p4
    
    denom = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    
    if abs(denom) < epsilon:
        return None # parallel or coincident
    
    t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / denom
    u = -((x1 - x2) * (y1 - y3) - (y1 - y2) * (x1 - x3)) / denom
    if 0 <= t <= 1 and 0 <= u <= 1:
        ix = x1 + t * (x2 - x1)
        iy = y1 + t * (y2 - y1)
        # only return intersection points to the right of current sweep line with small epsilon tolerance
        if ix > x_sweep - epsilon:
            return (ix, iy) 
    return None

#main algo
def run_line_intersection(segments, log_file):
    if not segments:
        return []
    segs = [Segment(seg[0], seg[1], i) for i, seg in enumerate(segments)]
 
    def write(record):
        log_file.write(json.dumps(record) + "\n")
 
    def active_ids():
        return [f"s{s.id}" for s in active[::-1]]

    # push events for all endpoints
    events = []
    def sort_events():
        events.sort(key=lambda e: (e[0], e[1], e[3]))

    for seg in segs:
        events.append((seg.p1.x, 0, seg, seg.p1.y))
        events.append((seg.p2.x, 2, seg, seg.p2.y))
    sort_events()
    
    active = []
    intersections = []
    
    def resort_active(x_sweep):
        active.sort(key=lambda s: s.y_at(x_sweep))
    # check if neighbors intersect and write results
    def check_pair(seg1, seg2, x_sweep):
        intersection = segments_intersect(seg1, seg2, x_sweep)
        # write neighbor check regardless of whether intersection is found
        write({
            "type": "CHECK_NEIGHBORS",
            "x": x_sweep,
            "seg1": f"s{seg1.id}",
            "seg2": f"s{seg2.id}",
            "active": active_ids(),
            "found": intersection is not None,
        })
        if intersection:
            key = tuple(sorted([seg1.id, seg2.id]))
            events.append((intersection[0], 1, (seg1, seg2), intersection[1]))
            sort_events()
            write({
                "type": "FOUND_INTERSECTION",
                "x": intersection[0],
                "y": intersection[1],
                "seg1": f"s{seg1.id}",
                "seg2": f"s{seg2.id}",
            })
            return True
        return False
    
    while events:
        x_sweep, event_type, seg, y = events.pop(0)
        
        if event_type == 0:# left endpoint
            active.append(seg)
            resort_active(x_sweep)
            pos = active.index(seg)
            write({
                "type": "LEFT_ENDPOINT",
                "x": x_sweep,
                "seg": f"s{seg.id}",
                "active": active_ids(),
            })
            if pos > 0:
                check_pair(active[pos - 1], seg, x_sweep)
            if pos < len(active) - 1:
                check_pair(seg, active[pos + 1], x_sweep)
        elif event_type == 2:# right endpoint
            if seg in active:
                pos = active.index(seg)
                left_neighbor = active[pos - 1] if pos > 0 else None
                right_neighbor = active[pos + 1] if pos < len(active) - 1 else None
                active.remove(seg)
                write({
                    "type": "RIGHT_ENDPOINT",
                    "x": x_sweep,
                    "seg": f"s{seg.id}",
                    "active": active_ids(),
                })
                if left_neighbor and right_neighbor:
                    check_pair(left_neighbor, right_neighbor, x_sweep)
        elif event_type == 1:# intersection
            seg1, seg2 = seg
            intersections.append(((x_sweep, y), (seg1.id, seg2.id)))
            if seg1 in active and seg2 in active:
                pos1 = active.index(seg1)
                pos2 = active.index(seg2)
                if pos1 > pos2:
                    pos1, pos2 = pos2, pos1
                    seg1, seg2 = seg2, seg1
                if pos2 == pos1 + 1:
                    active[pos1], active[pos2] = active[pos2], active[pos1]
                    write({
                        "type": "INTERSECTION",
                        "x": x_sweep,
                        "y": y,
                        "seg1": f"s{seg1.id}",
                        "seg2": f"s{seg2.id}",
                        "active": active_ids(),# after swap
                    })
                    if pos1 > 0:
                        check_pair(active[pos1 - 1], active[pos1], x_sweep)
                    if pos2 < len(active) - 1:
                        check_pair(active[pos2], active[pos2 + 1], x_sweep)
    return intersections
 
if __name__ == "__main__":
    segments = load_segments("line_intersection_data.txt")
    with open("sweep_log.jsonl", "w") as log_file:
        intersections = run_line_intersection(segments, log_file)
    print(f"Total intersections found: {len(intersections)}")
    for pt, seg_ids in intersections:
        print(f"Intersection at {pt} between segments {seg_ids}")
    
