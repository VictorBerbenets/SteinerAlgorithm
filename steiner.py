import json
from collections import defaultdict
from typing import List, Tuple, Set, Optional

class Point:
    def __init__(self, pid: int, x: int, y: int, is_terminal: bool = True):
        self.id = pid
        self.x = x
        self.y = y
        self.is_terminal = is_terminal

    def __repr__(self):
        return f"Point({self.id}, {self.x}, {self.y}, term={self.is_terminal})"

    def __eq__(self, other):
        return self.id == other.id

    def __hash__(self):
        return hash(self.id)


class Edge:
    def __init__(self, eid: int, v1: int, v2: int, length: int):
        self.id = eid
        self.v1 = v1
        self.v2 = v2
        self.length = length

    def __repr__(self):
        return f"Edge({self.id}, {self.v1}-{self.v2}, len={self.length})"


class SteinerSolver:
    def __init__(self):
        self.terminals: List[Point] = []
        self.all_points: List[Point] = []
        self.edges: List[Edge] = []

    @staticmethod
    def manhattan(p1: Point, p2: Point) -> int:
        return abs(p1.x - p2.x) + abs(p1.y - p2.y)

    # ---------- MST (Prim) ----------
    @staticmethod
    def build_mst(points: List[Point]) -> Tuple[List[Point], List[Edge]]:
        n = len(points)
        if n <= 1:
            return points, []

        INF = 10**18
        selected = [False] * n
        min_dist = [INF] * n
        parent = [-1] * n

        min_dist[0] = 0
        edges = []
        for _ in range(n):
            u = -1
            best = INF
            for i in range(n):
                if not selected[i] and min_dist[i] < best:
                    best = min_dist[i]
                    u = i
            if u == -1:
                break
            selected[u] = True
            if parent[u] != -1:
                dist = SteinerSolver.manhattan(points[parent[u]], points[u])
                edges.append(Edge(0, points[parent[u]].id, points[u].id, dist))

            for v in range(n):
                if not selected[v]:
                    d = SteinerSolver.manhattan(points[u], points[v])
                    if d < min_dist[v]:
                        min_dist[v] = d
                        parent[v] = u
        return points, edges

    def total_mst_length(self, points: List[Point]) -> int:
        _, edges = self.build_mst(points)
        return sum(e.length for e in edges)

    @staticmethod
    def generate_hanan_candidates(points: List[Point]) -> List[Point]:
        xs = sorted({p.x for p in points})
        ys = sorted({p.y for p in points})
        existing = {(p.x, p.y) for p in points}
        candidates = []
        next_id = -1
        for x in xs:
            for y in ys:
                if (x, y) not in existing:
                    candidates.append(Point(next_id, x, y, is_terminal=False))
                    next_id -= 1
        return candidates

    def delta_mst(self, candidate: Point, points: List[Point]) -> float:
        old_len = self.total_mst_length(points)
        new_points = points + [candidate]
        new_len = self.total_mst_length(new_points)
        return old_len - new_len

    # ---------- Remove low-degree Steiner points ----------
    @staticmethod
    def remove_low_degree_steiner(points: List[Point], edges: List[Edge]) -> Tuple[List[Point], List[Edge]]:
        adj = defaultdict(set)
        for e in edges:
            adj[e.v1].add(e.v2)
            adj[e.v2].add(e.v1)

        changed = True
        while changed:
            changed = False
            to_remove = []
            for p in points:
                if not p.is_terminal:
                    deg = len(adj.get(p.id, []))
                    if deg <= 2:
                        to_remove.append(p.id)
            if not to_remove:
                break

            new_edges = [e for e in edges if e.v1 not in to_remove and e.v2 not in to_remove]
            edges = new_edges
            new_points = [p for p in points if p.id not in to_remove]
            points = new_points

            # Rebuild adjacency
            adj = defaultdict(set)
            for e in edges:
                adj[e.v1].add(e.v2)
                adj[e.v2].add(e.v1)

            if len(points) > 1:
                _, edges = SteinerSolver.build_mst(points)
                adj = defaultdict(set)
                for e in edges:
                    adj[e.v1].add(e.v2)
                    adj[e.v2].add(e.v1)
            changed = True
        return points, edges

    # ---------- Basic I1S algorithm ----------
    def solve(self):
        points = list(self.terminals)
        improved = True
        while improved:
            improved = False
            candidates = self.generate_hanan_candidates(points)
            if not candidates:
                break

            best_candidate = None
            best_delta = 0.0
            for cand in candidates:
                delta = self.delta_mst(cand, points)
                if delta > best_delta:
                    best_delta = delta
                    best_candidate = cand

            if best_delta > 0 and best_candidate is not None:
                new_id = max((p.id for p in points), default=0) + 1
                best_candidate.id = new_id
                best_candidate.is_terminal = False
                points.append(best_candidate)

                _, mst_edges = self.build_mst(points)
                points, mst_edges = self.remove_low_degree_steiner(points, mst_edges)
                improved = True

        _, final_edges = self.build_mst(points)
        points, final_edges = self.remove_low_degree_steiner(points, final_edges)
        self.all_points = points
        self.edges = final_edges

    # ---------- Modified algorithm ----------
    def solve_modified(self):
        points = list(self.terminals)

        min_x = min(p.x for p in self.terminals)
        max_x = max(p.x for p in self.terminals)
        min_y = min(p.y for p in self.terminals)
        max_y = max(p.y for p in self.terminals)

        improved = True
        while improved:
            improved = False
            candidates = self.generate_hanan_candidates(points)
            candidates = [c for c in candidates if min_x <= c.x <= max_x and min_y <= c.y <= max_y]
            if not candidates:
                break

            best_candidate = None
            best_delta = 0.0
            for cand in candidates:
                delta = self.delta_mst(cand, points)
                if delta > best_delta:
                    best_delta = delta
                    best_candidate = cand

            if best_delta > 0 and best_candidate is not None:
                new_id = max((p.id for p in points), default=0) + 1
                best_candidate.id = new_id
                best_candidate.is_terminal = False
                points.append(best_candidate)

                _, mst_edges = self.build_mst(points)
                points, mst_edges = self.remove_low_degree_steiner(points, mst_edges)
                improved = True

        # Post‑optimization (bounded)
        for _ in range(5):
            changed = False
            steiner_points = [p for p in points if not p.is_terminal]
            if not steiner_points:
                break

            for sp in steiner_points:
                points_without = [p for p in points if p.id != sp.id]
                candidates = self.generate_hanan_candidates(points_without)
                candidates = [c for c in candidates if min_x <= c.x <= max_x and min_y <= c.y <= max_y]
                existing_coords = {(p.x, p.y) for p in points_without}
                candidates = [c for c in candidates if (c.x, c.y) not in existing_coords]

                best_delta = 0.0
                best_cand = None
                for cand in candidates:
                    delta = self.delta_mst(cand, points_without)
                    if delta > best_delta:
                        best_delta = delta
                        best_cand = cand

                if best_delta > 0 and best_cand is not None:
                    new_id = max((p.id for p in points_without), default=0) + 1
                    best_cand.id = new_id
                    best_cand.is_terminal = False
                    points = points_without + [best_cand]
                    _, mst_edges = self.build_mst(points)
                    points, mst_edges = self.remove_low_degree_steiner(points, mst_edges)
                    changed = True
                    break

            if not changed:
                break

        _, final_edges = self.build_mst(points)
        points, final_edges = self.remove_low_degree_steiner(points, final_edges)
        self.all_points = points
        self.edges = final_edges

    def load_from_json(self, filename: str):
        with open(filename, 'r', encoding='utf-8') as f:
            data = json.load(f)
        if "node" not in data:
            raise ValueError("Input JSON must contain 'node' array")
        self.terminals = []
        for item in data["node"]:
            pid = item["id"]
            x = item["x"]
            y = item["y"]
            self.terminals.append(Point(pid, x, y, is_terminal=True))

    def save_to_json(self, filename: str):
        point_dict = {p.id: p for p in self.all_points}
        edge_id_map = {}
        next_eid = 1
        for e in self.edges:
            edge_id_map[(e.v1, e.v2)] = next_eid
            edge_id_map[(e.v2, e.v1)] = next_eid
            next_eid += 1

        nodes = []
        for p in self.all_points:
            incident = []
            for e in self.edges:
                if e.v1 == p.id or e.v2 == p.id:
                    incident.append(edge_id_map[(e.v1, e.v2)])
            node_obj = {
                "id": p.id,
                "x": p.x,
                "y": p.y,
                "type": "t" if p.is_terminal else "s",
                "edges": incident
            }
            nodes.append(node_obj)

        edges_list = []
        for e in self.edges:
            edge_obj = {
                "id": edge_id_map[(e.v1, e.v2)],
                "vertices": [e.v1, e.v2]
            }
            edges_list.append(edge_obj)

        out_data = {"node": nodes, "edge": edges_list}
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(out_data, f, indent=2, ensure_ascii=False)
