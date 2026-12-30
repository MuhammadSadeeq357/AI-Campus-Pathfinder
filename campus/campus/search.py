"""Object-oriented Dijkstra and A* search."""
import heapq
from dataclasses import dataclass

import numpy as np


@dataclass
class SearchResult:
    route: list      # location ids from start to goal, empty if unreachable
    cost: float      # weighted metres (includes congestion)
    explored: list   # ids in the order they were expanded

    @property
    def found(self):
        return bool(self.route)


class Dijkstra:
    name = "Dijkstra"

    def __init__(self, graph):
        self.graph = graph

    def heuristic(self, node, goal):
        return 0.0

    def search(self, start, goal, **conditions):
        g = self.graph
        matrix = g.adjacency_matrix(**conditions)
        s, t = g.index[start], g.index[goal]
        best, parent, done, explored = {s: 0.0}, {}, set(), []
        queue = [(self.heuristic(s, t), s)]
        while queue:
            _, node = heapq.heappop(queue)
            if node in done:
                continue
            done.add(node)
            explored.append(g.ids[node])
            if node == t:
                route = [node]
                while route[-1] != s:
                    route.append(parent[route[-1]])
                return SearchResult([g.ids[i] for i in reversed(route)], best[t], explored)
            for nxt in np.flatnonzero(np.isfinite(matrix[node])):
                nxt = int(nxt)
                cost = best[node] + matrix[node, nxt]
                if nxt not in done and cost < best.get(nxt, np.inf):
                    best[nxt], parent[nxt] = cost, node
                    heapq.heappush(queue, (cost + self.heuristic(nxt, t), nxt))
        return SearchResult([], np.inf, explored)


class AStar(Dijkstra):
    """Dijkstra plus a straight-line-distance estimate to the goal."""
    name = "A*"

    def heuristic(self, node, goal):
        return float(np.linalg.norm(self.graph.coords[node] - self.graph.coords[goal]))


def walking_minutes(cost_metres, speed_m_per_s=1.3):
    return cost_metres / speed_m_per_s / 60
