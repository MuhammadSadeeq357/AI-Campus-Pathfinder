from itertools import permutations

import numpy as np
import pytest

from campus.graph import CampusGraph
from campus.search import AStar, Dijkstra

graph = CampusGraph.from_csv()


@pytest.mark.parametrize("congestion", [0, 0.5, 1])
@pytest.mark.parametrize("step_free", [False, True])
def test_astar_matches_dijkstra_on_all_pairs(congestion, step_free):
    for s, t in permutations(graph.ids, 2):
        a = AStar(graph).search(s, t, congestion=congestion, step_free=step_free)
        d = Dijkstra(graph).search(s, t, congestion=congestion, step_free=step_free)
        assert a.found == d.found
        if a.found:
            assert a.cost == pytest.approx(d.cost)


def test_matches_floyd_warshall():
    m = graph.adjacency_matrix(congestion=1)
    for k in range(len(graph.ids)):
        m = np.minimum(m, m[:, [k]] + m[[k], :])
    for s, t in permutations(graph.ids, 2):
        r = AStar(graph).search(s, t, congestion=1)
        assert r.cost == pytest.approx(m[graph.index[s], graph.index[t]])


def test_blocked_path_is_avoided():
    r = AStar(graph).search("GATE", "PARK", blocked=[("GATE", "PARK")])
    assert r.route[:2] != ["GATE", "PARK"] and r.found


def test_indoor_unreachable_when_step_free():
    assert not AStar(graph).search("GATE", "CS_LAB", step_free=True).found


def test_same_start_and_goal():
    r = AStar(graph).search("LIB", "LIB")
    assert r.route == ["LIB"] and r.cost == 0


def test_bad_congestion_rejected():
    with pytest.raises(ValueError):
        graph.adjacency_matrix(congestion=2)
