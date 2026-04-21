import random
import matplotlib.pyplot as plt

def generate_segments(xmin, xmax, ymin, ymax, n, filename=None, max_attempts=1000):
    """
    generate n random line segments within the given range. No vertical segments,
    all endpoint x-coordinates are unique across all segments, all endpoint y-coords unique across segments,
    no endpoint lies on another segment

    we verify that there are no 3 way intersections with the eye test on the visualizer
    file format: x1 y1 x2 y2 one segment per line
    """
    used_xs = set()
    used_ys = set()

    def point_is_unique(x, y):
        return x not in used_xs and y not in used_ys

    def point_on_segment(p, seg):
        epsilon = .000001
        #returns true if point p lies on segment seg excluding endpoints
        (px, py) = p
        (x1, y1), (x2, y2) = seg

        # p must be collinear with the segment
        cross = (px - x1) * (y2 - y1) - (py - y1) * (x2 - x1)
        if abs(cross) > epsilon:
            return False
        # p must be between the endpoints
        if min(x1, x2) < px < max(x1, x2) and min(y1, y2) <= py <= max(y1, y2):
            return True
        return False

    segments = []
    for seg_i in range(n):
        for attempt_i in range(max_attempts):
            x1 = random.randint(xmin, xmax)
            x2 = random.randint(xmin, xmax)

            if x1 == x2:
                continue

            y1 = random.randint(ymin, ymax)
            y2 = random.randint(ymin, ymax)

            if not point_is_unique(x1, y1) or not point_is_unique(x2, y2):
                continue
            new_seg = ((x1, y1), (x2, y2))

            # check 1: no endpoint of new_seg lies on an existing segment
            if any(point_on_segment((x1, y1), seg) or point_on_segment((x2, y2), seg)
                for seg in segments):
                continue

            # check 2: no existing endpoint lies on new_seg
            existing_endpoints = [p for seg in segments for p in seg]
            if any(point_on_segment(p, new_seg) for p in existing_endpoints):
                continue

            segments.append(new_seg)
            used_xs.add(x1)
            used_xs.add(x2)
            used_ys.add(y1)
            used_ys.add(y2)
            break
        else:
            raise RuntimeError(
                f"Could not place segment {len(segments)+1} after {max_attempts} attempts. "
                "Try a larger x range or fewer segments."
            )
    if filename is not None:
        with open(filename, 'w') as f:
            for (x1, y1), (x2, y2) in segments:
                f.write(f"{x1} {y1} {x2} {y2}\n")
    return segments

def visualize_segments(segments, xmin=None, xmax=None, ymin=None, ymax=None):
    fig, ax = plt.subplots(figsize=(8, 8))
    colors = plt.cm.plasma([i / len(segments) for i in range(len(segments))])
    for i, ((x1, y1), (x2, y2)) in enumerate(segments):
        ax.plot([x1, x2], [y1, y2], color=colors[i], linewidth=1.8, alpha=0.9)
        ax.plot([x1, x2], [y1, y2], 'o', color=colors[i], markersize=4)

    ax.set_title(f"{len(segments)} segments")
    ax.grid(True, color='#2a2a4a', linewidth=0.5)
    plt.tight_layout()
    plt.show()

def load_segments(filename):
    segments = []
    with open(filename, 'r') as f:
        for line in f:
            x1, y1, x2, y2 = map(int, line.split())
            segments.append(((x1, y1), (x2, y2)))
    return segments

if __name__ == "__main__":
    #segments = generate_segments(0, 400, 0, 400, 5, "line_intersection_data.txt")
    segments = load_segments("line_intersection_data.txt")
    visualize_segments(segments)