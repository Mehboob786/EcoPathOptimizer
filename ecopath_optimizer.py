#!/usr/bin/env python3
"""EcoPathOptimizer: sustainable route optimization demo."""

from __future__ import annotations

import argparse
import math
import random
from dataclasses import dataclass
from typing import List, Tuple

import matplotlib.pyplot as plt
import networkx as nx


@dataclass
class RouteMetrics:
    distance_km: float = 0.0
    time_min: float = 0.0
    emissions_kg: float = 0.0


@dataclass
class SimulationResult:
    graph: nx.Graph
    depot: int
    stops: List[int]
    selected_route: List[int]
    selected_order: List[int]
    selected_metrics: RouteMetrics
    baseline_route: List[int]
    baseline_order: List[int]
    baseline_metrics: RouteMetrics
    objective: str
    algorithm: str


def build_city_graph(nodes: int, seed: int, radius: float = 0.28) -> nx.Graph:
    rng = random.Random(seed)
    g = nx.random_geometric_graph(nodes, radius, seed=seed)

    # Ensure connectivity so routes always exist in demos.
    if not nx.is_connected(g):
        components = [list(c) for c in nx.connected_components(g)]
        for i in range(len(components) - 1):
            u = rng.choice(components[i])
            v = rng.choice(components[i + 1])
            g.add_edge(u, v)

    pos = nx.get_node_attributes(g, "pos")

    for u, v in g.edges():
        x1, y1 = pos[u]
        x2, y2 = pos[v]
        euclid = math.dist((x1, y1), (x2, y2))

        distance_km = max(0.2, euclid * 16.0)
        speed_kmph = rng.uniform(25.0, 55.0)
        traffic_factor = rng.uniform(0.8, 1.6)
        slope_factor = rng.uniform(0.95, 1.2)

        time_min = (distance_km / speed_kmph) * 60.0 * traffic_factor
        emissions_kg = distance_km * 0.18 * traffic_factor * slope_factor

        g[u][v].update(
            distance_km=distance_km,
            time_min=time_min,
            emissions_kg=emissions_kg,
        )

    return g


def objective_to_weight(objective: str) -> str:
    mapping = {
        "distance": "distance_km",
        "time": "time_min",
        "emissions": "emissions_kg",
    }
    return mapping[objective]


def astar_heuristic_factory(g: nx.Graph, weight: str):
    pos = nx.get_node_attributes(g, "pos")

    if weight == "distance_km":
        # Admissible under Euclidean geometry.
        return lambda a, b: math.dist(pos[a], pos[b]) * 16.0

    # Conservative zero heuristic for non-distance objectives.
    return lambda _a, _b: 0.0


def shortest_path(
    g: nx.Graph,
    source: int,
    target: int,
    algorithm: str,
    weight: str,
) -> List[int]:
    if algorithm == "dijkstra":
        return nx.dijkstra_path(g, source=source, target=target, weight=weight)

    heuristic = astar_heuristic_factory(g, weight)
    return nx.astar_path(g, source=source, target=target, heuristic=heuristic, weight=weight)


def path_metrics(g: nx.Graph, path: List[int]) -> RouteMetrics:
    metrics = RouteMetrics()
    for u, v in zip(path, path[1:]):
        edge = g[u][v]
        metrics.distance_km += edge["distance_km"]
        metrics.time_min += edge["time_min"]
        metrics.emissions_kg += edge["emissions_kg"]
    return metrics


def plan_multi_stop_route(
    g: nx.Graph,
    depot: int,
    stops: List[int],
    algorithm: str,
    objective: str,
) -> Tuple[List[int], RouteMetrics, List[int]]:
    weight = objective_to_weight(objective)
    unvisited = set(stops)
    order = []

    full_route = [depot]
    totals = RouteMetrics()
    current = depot

    while unvisited:
        best_stop = None
        best_path = None
        best_cost = float("inf")

        for candidate in unvisited:
            p = shortest_path(g, current, candidate, algorithm=algorithm, weight=weight)
            cost = nx.path_weight(g, p, weight=weight)
            if cost < best_cost:
                best_cost = cost
                best_stop = candidate
                best_path = p

        assert best_stop is not None and best_path is not None
        leg = path_metrics(g, best_path)
        totals.distance_km += leg.distance_km
        totals.time_min += leg.time_min
        totals.emissions_kg += leg.emissions_kg

        full_route.extend(best_path[1:])
        order.append(best_stop)
        unvisited.remove(best_stop)
        current = best_stop

    # Return to depot.
    return_leg = shortest_path(g, current, depot, algorithm=algorithm, weight=weight)
    leg_metrics = path_metrics(g, return_leg)
    totals.distance_km += leg_metrics.distance_km
    totals.time_min += leg_metrics.time_min
    totals.emissions_kg += leg_metrics.emissions_kg
    full_route.extend(return_leg[1:])

    return full_route, totals, order


def pick_delivery_stops(g: nx.Graph, depot: int, deliveries: int, seed: int) -> List[int]:
    rng = random.Random(seed + 100)
    candidates = [n for n in g.nodes if n != depot]
    return rng.sample(candidates, min(deliveries, len(candidates)))


def print_report(title: str, order: List[int], metrics: RouteMetrics) -> None:
    print(f"\\n{title}")
    print("-" * len(title))
    print(f"Visit order: {order}")
    print(f"Total distance:  {metrics.distance_km:.2f} km")
    print(f"Total time:      {metrics.time_min:.2f} min")
    print(f"Total emissions: {metrics.emissions_kg:.2f} kg CO2e")


def plot_route(
    g: nx.Graph,
    route: List[int],
    depot: int,
    stops: List[int],
    title: str,
) -> plt.Figure:
    pos = nx.get_node_attributes(g, "pos")

    fig, ax = plt.subplots(figsize=(10, 8))
    nx.draw_networkx_nodes(g, pos, node_size=35, node_color="#b0bec5", alpha=0.9)
    nx.draw_networkx_edges(g, pos, width=1.0, edge_color="#cfd8dc", alpha=0.9)

    nx.draw_networkx_nodes(g, pos, nodelist=[depot], node_size=180, node_color="#00796b", label="Depot")
    nx.draw_networkx_nodes(g, pos, nodelist=stops, node_size=120, node_color="#ef6c00", label="Delivery stops")

    route_edges = list(zip(route, route[1:]))
    nx.draw_networkx_edges(g, pos, edgelist=route_edges, width=2.4, edge_color="#263238")

    ax.set_title(title)
    ax.legend()
    ax.axis("off")
    fig.tight_layout()
    return fig


def run_simulation(
    nodes: int,
    deliveries: int,
    seed: int,
    algorithm: str,
    objective: str,
) -> SimulationResult:
    g = build_city_graph(nodes=nodes, seed=seed)
    depot = 0
    stops = pick_delivery_stops(g, depot=depot, deliveries=deliveries, seed=seed)

    selected_route, selected_metrics, selected_order = plan_multi_stop_route(
        g,
        depot=depot,
        stops=stops,
        algorithm=algorithm,
        objective=objective,
    )

    baseline_route, baseline_metrics, baseline_order = plan_multi_stop_route(
        g,
        depot=depot,
        stops=stops,
        algorithm=algorithm,
        objective="distance",
    )

    return SimulationResult(
        graph=g,
        depot=depot,
        stops=stops,
        selected_route=selected_route,
        selected_order=selected_order,
        selected_metrics=selected_metrics,
        baseline_route=baseline_route,
        baseline_order=baseline_order,
        baseline_metrics=baseline_metrics,
        objective=objective,
        algorithm=algorithm,
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="EcoPathOptimizer")
    parser.add_argument("--nodes", type=int, default=60, help="Number of graph nodes")
    parser.add_argument("--deliveries", type=int, default=8, help="Number of delivery stops")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    parser.add_argument("--algorithm", choices=["dijkstra", "astar"], default="dijkstra")
    parser.add_argument("--objective", choices=["distance", "time", "emissions"], default="emissions")
    parser.add_argument("--plot", action="store_true", help="Show route plot")
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    result = run_simulation(
        nodes=args.nodes,
        deliveries=args.deliveries,
        seed=args.seed,
        algorithm=args.algorithm,
        objective=args.objective,
    )

    print_report(
        f"Optimized by {args.objective} ({args.algorithm})",
        result.selected_order,
        result.selected_metrics,
    )
    print_report("Baseline distance-first", result.baseline_order, result.baseline_metrics)

    delta_emissions = result.baseline_metrics.emissions_kg - result.selected_metrics.emissions_kg
    delta_percent = (
        (delta_emissions / result.baseline_metrics.emissions_kg * 100.0)
        if result.baseline_metrics.emissions_kg
        else 0.0
    )
    print(f"\\nEmission savings vs baseline: {delta_emissions:.2f} kg CO2e ({delta_percent:.1f}%)")

    if args.plot:
        fig = plot_route(
            result.graph,
            result.selected_route,
            depot=result.depot,
            stops=result.stops,
            title=f"EcoPathOptimizer Route ({args.objective}, {args.algorithm})",
        )
        plt.show()
        plt.close(fig)


if __name__ == "__main__":
    main()
