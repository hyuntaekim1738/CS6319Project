# i generatred random points and then picked an order with eye test
import random
import matplotlib.pyplot as plt

def generate_points(xmin, xmax, ymin, ymax, n, max_attempts=1000):
    used_xs = set()
    used_ys = set()
    points = []

    for p in range(n):
        for attempt_i in range(max_attempts):
            x = random.randint(xmin, xmax)
            y = random.randint(ymin, ymax)
            if x in used_xs or y in used_ys:
                continue
            points.append((x, y))
            used_xs.add(x)
            used_ys.add(y)
            break
        else:
            raise RuntimeError(
                f"Could not place point {len(points)+1} after {max_attempts} attempts. "
                "Try a larger x range or fewer points."
            )
    return points


def visualize_points_for_ordering(points):
    fig, ax = plt.subplots(figsize=(9, 9))
    for idx, (x, y) in enumerate(points):
        ax.plot(x, y, 'o', color='white', markersize=7, zorder=5)
        ax.annotate(
            str(idx),
            (x, y),
            textcoords="offset points",
            xytext=(6, 6),
            fontsize=11,
            color='black',
            fontweight='bold',
            zorder=6
        )
    ax.set_title("Points")
    ax.grid(True, color='#2a2a4a', linewidth=0.5)
    plt.tight_layout()
    plt.show()


def prompt_polygon_order(points):
    n = len(points)
    print(f"Points (index: x y):")
    for i, (x, y) in enumerate(points):
        print(f"  {i}: ({x}, {y})")

    while True:
        raw = input(f"Enter polygon order (0–{n-1}, comma-separated, all {n} indices): ")
        try:
            order = [int(x.strip()) for x in raw.split(',')]
        except ValueError:
            print("parse by commas")
            continue
        return order

def visualize_polygon(points, order):
    poly = [points[i] for i in order]
    closed = poly + [poly[0]]
    xs, ys = zip(*closed)

    fig, ax = plt.subplots(figsize=(9, 9))
    ax.plot(xs, ys, linewidth=1.8, alpha=0.85)
    ax.fill(xs[:-1], ys[:-1], alpha=0.08)

    for rank, idx in enumerate(order):
        x, y = points[idx]
        ax.plot(x, y, 'o', markersize=6, zorder=5)
        ax.annotate(
            f"{rank}",
            (x, y),
            textcoords="offset points",
            xytext=(6, 6),
            fontsize=9,
            zorder=6
        )
    for spine in ax.spines.values():
        spine.set_edgecolor('#333355')
    ax.set_title("Polygon preview — close to save or re-enter order")
    ax.grid(True, color='#2a2a4a', linewidth=0.5)
    plt.tight_layout()
    plt.show()

def save_polygon(points, order, filename):
    with open(filename, 'w') as f:
        for idx in order:
            x, y = points[idx]
            f.write(f"{x} {y}\n")
    print(f"Polygon saved to {filename}")

def make_polygon():
    points = generate_points(0, 400, 0, 400, 10)
    visualize_points_for_ordering(points)
    while True:
        order = prompt_polygon_order(points)
        visualize_polygon(points, order)
        again = input("Re-enter order? (y/n): ").strip().lower()
        if again != 'y':
            break
    save_polygon(points, order, "polygon_order.txt")

def read_polygon(filename):
    points = []
    with open(filename, 'r') as f:
        for line in f:
            x, y = map(int, line.split())
            points.append((x, y))
    return points

if __name__ == "__main__":
    points = read_polygon("polygon_order.txt")
    visualize_polygon(points, list(range(len(points))))