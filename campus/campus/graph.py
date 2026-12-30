"""Campus map: loads the CSV files into Pandas and builds NumPy adjacency matrices."""
from pathlib import Path

import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


class CampusGraph:
    def __init__(self, locations: pd.DataFrame, paths: pd.DataFrame):
        self.locations = locations.reset_index(drop=True)
        self.paths = paths.reset_index(drop=True)
        self._validate()
        self.ids = list(self.locations["id"])
        self.index = {node: i for i, node in enumerate(self.ids)}
        self.coords = self.locations[["x", "y"]].to_numpy(dtype=float)

    @classmethod
    def from_csv(cls, data_dir=DATA_DIR):
        data_dir = Path(data_dir)
        return cls(pd.read_csv(data_dir / "locations.csv"),
                   pd.read_csv(data_dir / "paths.csv"))

    def _validate(self):
        if self.locations["id"].duplicated().any():
            raise ValueError("Location ids must be unique")
        xy = self.locations.set_index("id")[["x", "y"]]
        for p in self.paths.itertuples():
            if p.source not in xy.index or p.target not in xy.index:
                raise ValueError(f"Unknown location in path {p.source}-{p.target}")
            straight = np.linalg.norm(xy.loc[p.source] - xy.loc[p.target])
            # A* is only guaranteed optimal if these two rules hold
            if p.distance < straight:
                raise ValueError(f"{p.source}-{p.target}: distance is shorter than a straight line")
            if p.peak_multiplier < 1:
                raise ValueError(f"{p.source}-{p.target}: multiplier must be at least 1")

    def name(self, node):
        return self.locations.at[self.index[node], "name"]

    def adjacency_matrix(self, congestion=0.0, step_free=False, blocked=()):
        """Cost matrix in weighted metres; np.inf means no usable path.

        congestion: 0 (empty campus) to 1 (peak hour)
        step_free : skip paths that have stairs
        blocked   : (source, target) pairs closed, e.g. for construction
        """
        if not 0 <= congestion <= 1:
            raise ValueError("congestion must be between 0 and 1")
        n = len(self.ids)
        matrix = np.full((n, n), np.inf)
        np.fill_diagonal(matrix, 0)
        closed = {frozenset(pair) for pair in blocked}
        for p in self.paths.itertuples():
            if frozenset((p.source, p.target)) in closed or (step_free and p.stairs):
                continue
            cost = p.distance * (1 + (p.peak_multiplier - 1) * congestion)
            i, j = self.index[p.source], self.index[p.target]
            matrix[i, j] = matrix[j, i] = cost
        return matrix

    def real_distance(self, route):
        lookup = {frozenset((p.source, p.target)): p.distance for p in self.paths.itertuples()}
        return float(sum(lookup[frozenset(step)] for step in zip(route, route[1:])))
