"""Matplotlib drawing of the campus map and route."""
from matplotlib.figure import Figure


def draw_map(graph, route=(), blocked=(), steps=None):
    """Draw the map. `steps` limits how many route segments show (for animation)."""
    fig = Figure(figsize=(9, 7.5))
    ax = fig.subplots()
    pos = {n: graph.coords[i] for n, i in graph.index.items()}
    closed = {frozenset(p) for p in blocked}
    for p in graph.paths.itertuples():
        a, b = pos[p.source], pos[p.target]
        shut = frozenset((p.source, p.target)) in closed
        ax.plot([a[0], b[0]], [a[1], b[1]], color="red" if shut else "#c8c8c8",
                linestyle="--" if shut else "-", linewidth=1.5, zorder=1)
    shown = list(route) if steps is None else list(route)[:steps + 1]
    if shown:
        xs, ys = zip(*(pos[n] for n in shown))
        ax.plot(xs, ys, color="#1f77b4", linewidth=4, zorder=2)
        ax.scatter(xs[-1], ys[-1], s=220, color="#ff7f0e", zorder=4)
    for row in graph.locations.itertuples():
        colour = "#2ca02c" if route and row.id == route[0] else \
                 "#d62728" if route and row.id == route[-1] else "#555555"
        ax.scatter(row.x, row.y, s=60, color=colour,
                   marker="s" if row.type == "indoor" else "o", zorder=3)
        ax.annotate(row.name.replace(" (indoor)", ""), (row.x, row.y), fontsize=8,
                    xytext=(4, 6 if row.type == "indoor" else -11), textcoords="offset points")
    ax.set_xlabel("metres (east)")
    ax.set_ylabel("metres (north)")
    ax.set_aspect("equal")
    ax.margins(0.1)
    fig.tight_layout()
    return fig
