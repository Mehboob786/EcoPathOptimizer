#!/usr/bin/env python3
"""Streamlit UI for EcoPathOptimizer."""

from __future__ import annotations

import streamlit as st

from ecopath_optimizer import plot_route, run_simulation


def render_metric_row(selected, baseline) -> None:
    delta_distance = baseline.distance_km - selected.distance_km
    delta_time = baseline.time_min - selected.time_min
    delta_emissions = baseline.emissions_kg - selected.emissions_kg

    col1, col2, col3 = st.columns(3)
    col1.metric("Distance (km)", f"{selected.distance_km:.2f}", f"{delta_distance:+.2f} vs baseline")
    col2.metric("Time (min)", f"{selected.time_min:.2f}", f"{delta_time:+.2f} vs baseline")
    col3.metric("Emissions (kg CO2e)", f"{selected.emissions_kg:.2f}", f"{delta_emissions:+.2f} vs baseline")


def render_algorithm_comparison(primary_result, secondary_result) -> None:
    st.subheader("Algorithm Comparison")

    left, right = st.columns(2)
    with left:
        st.markdown(f"**{primary_result.algorithm.upper()}**")
        st.write(f"Visit order: `{primary_result.selected_order}`")
        st.write(f"Distance: `{primary_result.selected_metrics.distance_km:.2f} km`")
        st.write(f"Time: `{primary_result.selected_metrics.time_min:.2f} min`")
        st.write(f"Emissions: `{primary_result.selected_metrics.emissions_kg:.2f} kg CO2e`")

    with right:
        st.markdown(f"**{secondary_result.algorithm.upper()}**")
        st.write(f"Visit order: `{secondary_result.selected_order}`")
        st.write(f"Distance: `{secondary_result.selected_metrics.distance_km:.2f} km`")
        st.write(f"Time: `{secondary_result.selected_metrics.time_min:.2f} min`")
        st.write(f"Emissions: `{secondary_result.selected_metrics.emissions_kg:.2f} kg CO2e`")

    delta_distance = secondary_result.selected_metrics.distance_km - primary_result.selected_metrics.distance_km
    delta_time = secondary_result.selected_metrics.time_min - primary_result.selected_metrics.time_min
    delta_emissions = secondary_result.selected_metrics.emissions_kg - primary_result.selected_metrics.emissions_kg
    st.caption(
        "Delta ("
        f"{secondary_result.algorithm.upper()} - {primary_result.algorithm.upper()}): "
        f"distance {delta_distance:+.2f} km, "
        f"time {delta_time:+.2f} min, "
        f"emissions {delta_emissions:+.2f} kg CO2e"
    )


def main() -> None:
    st.set_page_config(page_title="EcoPathOptimizer", page_icon="🚚", layout="wide")
    st.title("EcoPathOptimizer")
    st.caption("Efficient delivery route planning with sustainability-aware optimization")

    with st.sidebar:
        st.header("Simulation Settings")
        nodes = st.slider("Number of nodes", min_value=20, max_value=150, value=60, step=5)
        deliveries = st.slider("Delivery stops", min_value=2, max_value=25, value=8, step=1)
        seed = st.number_input("Random seed", min_value=0, max_value=10000, value=42, step=1)
        algorithm = st.selectbox("Algorithm", options=["dijkstra", "astar"], index=0)
        objective = st.selectbox("Objective", options=["distance", "time", "emissions"], index=2)
        run_clicked = st.button("Run Optimization", type="primary", use_container_width=True)

    if run_clicked or "simulation_results" not in st.session_state:
        primary_result = run_simulation(
            nodes=nodes,
            deliveries=deliveries,
            seed=int(seed),
            algorithm=algorithm,
            objective=objective,
        )
        alternate_algorithm = "astar" if algorithm == "dijkstra" else "dijkstra"
        secondary_result = run_simulation(
            nodes=nodes,
            deliveries=deliveries,
            seed=int(seed),
            algorithm=alternate_algorithm,
            objective=objective,
        )
        st.session_state.simulation_results = {
            primary_result.algorithm: primary_result,
            secondary_result.algorithm: secondary_result,
        }
        st.session_state.selected_algorithm = algorithm

    result = st.session_state.simulation_results[st.session_state.selected_algorithm]
    comparison_result = st.session_state.simulation_results[
        "astar" if st.session_state.selected_algorithm == "dijkstra" else "dijkstra"
    ]

    st.subheader(f"Optimized by {result.objective} ({result.algorithm})")
    render_metric_row(result.selected_metrics, result.baseline_metrics)
    render_algorithm_comparison(result, comparison_result)

    with st.expander("Route Details", expanded=True):
        st.write(f"Depot: `{result.depot}`")
        st.write(f"Delivery stops: `{result.stops}`")
        st.write(f"Visit order: `{result.selected_order}`")
        st.write(f"Baseline order: `{result.baseline_order}`")

    fig = plot_route(
        result.graph,
        route=result.selected_route,
        depot=result.depot,
        stops=result.stops,
        title=f"EcoPathOptimizer Route ({result.objective}, {result.algorithm})",
    )
    st.pyplot(fig, use_container_width=True)


if __name__ == "__main__":
    main()
