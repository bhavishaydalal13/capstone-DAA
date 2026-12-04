# Courier Route and Packing Planner

A simple Flask web application prototype for the Courier Planning Capstone project. It integrates **Merge Sort** for parcel prioritization, **0/1 Knapsack Dynamic Programming** for trip packing optimization, **Dijkstra's Algorithm** for shortest paths between delivery nodes, and **Nearest-Neighbor TSP approximation** for ordering delivery stops.

## Features

- **Parcel Prioritization (Merge Sort):** Sorts parcels by priority and delivery deadline in `O(n log n)` time.
- **Box Filling / Trip Selection (0/1 Knapsack DP):** Selects a subset of parcels that maximizes value within the vehicle weight capacity.
- **Shortest Path and Route Planning (Dijkstra + Nearest-Neighbor TSP):** Computes shortest paths across delivery graph edges and builds a visit sequence starting and ending at the depot.
- **Performance Benchmarking:** Measures runtime across small and larger synthetic datasets.

## Project Structure

```text
courier_planner/
  app.py
  requirements.txt
  README.md
  static/
    style.css
  templates/
    index.html
```

## Run Locally

1. Open a terminal or command prompt and navigate to the project folder:
   ```bash
   cd courier_planner
   ```
2. Create and activate a virtual environment (optional but recommended):
   ```bash
   python -m venv venv
   ```
   - Windows:
     ```bash
     venv\Scripts\activate
     ```
   - macOS / Linux:
     ```bash
     source venv/bin/activate
     ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Start the Flask development server:
   ```bash
   python app.py
   ```
5. Open your browser and visit `http://127.0.0.1:5000`.
