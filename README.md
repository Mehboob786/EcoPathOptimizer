# EcoPathOptimizer

EcoPathOptimizer is a delivery route optimization project focused on sustainability outcomes.  
It models a road network as a weighted graph and finds efficient routes that can minimize:
- Distance
- Travel time
- Emissions (kg CO2e)

It combines algorithmic pathfinding, simulation, and interactive visualization for demos, coursework, and research prototypes.

## Key Features
- Synthetic city/road graph generation with `NetworkX`
- Pathfinding algorithms:
  - `dijkstra`
  - `astar`
- Multi-stop delivery route planning (start/end at depot)
- Objective-based optimization:
  - `distance`
  - `time`
  - `emissions`
- Baseline comparison against distance-first routing
- Interactive Streamlit dashboard
- Side-by-side Dijkstra vs A* comparison for the same scenario

## Tech Stack
- Python 3
- NetworkX
- Matplotlib
- Streamlit

## Project Structure
- `ecopath_optimizer.py`: core simulation engine + CLI
- `app.py`: Streamlit user interface
- `requirements.txt`: Python dependencies

## Setup

```bash
python3 -m pip install -r requirements.txt
```

## Run (CLI)

```bash
python3 ecopath_optimizer.py --nodes 60 --deliveries 8 --seed 42 --objective emissions --algorithm dijkstra --plot
```

### CLI Arguments
- `--nodes`: number of graph nodes/intersections
- `--deliveries`: number of delivery stops
- `--seed`: random seed for reproducible simulation
- `--algorithm`: `dijkstra` or `astar`
- `--objective`: `distance`, `time`, or `emissions`
- `--plot`: show route visualization

## Run (UI)

```bash
streamlit run app.py
```

### UI Includes
- Sliders for nodes and delivery count
- Seed input for reproducibility
- Algorithm selector (`dijkstra` / `astar`)
- Objective selector (`distance` / `time` / `emissions`)
- Primary optimized route metrics
- Baseline deltas (distance/time/emissions)
- Side-by-side algorithm comparison panel
- Route visualization on graph

## What the Results Show
- Visit order of delivery stops
- Total route distance (km)
- Total travel time (minutes)
- Total emissions (kg CO2e)
- Emissions savings versus distance-first baseline

## Why It Matters
The project connects core CS topics (graph algorithms, heuristics, simulation, and visualization) to practical green logistics goals: reducing fuel use and transportation emissions.
