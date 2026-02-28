# Dynamic Pathfinding Agent

This project implements a grid-based pathfinding agent with a Graphical User Interface using Pygame.
The agent navigates using **Informed Search Algorithms** namely A* Search and Greedy Best-First Search (GBFS), utilizing Manhattan or Euclidean distances. It also features a **Dynamic Mode**, where new obstacles appear dynamically and the agent re-plans its route in real-time.

## Features
- **Algorithms:** A* Search, Greedy Best-First Search (GBFS)
- **Heuristics:** Manhattan Distance, Euclidean Distance
- **Dynamic Grid Sizing:** Adjust rows and columns dynamically via the UI panel.
- **Interactive Grid Editing:** 
  - Left-Click to place Start, Goal, and Obstacles (Walls).
  - Right-Click to erase.
- **Random Maze Generation:** Generates a maze with randomized wall scattering (approx. 30% density).
- **Dynamic Mode & Re-planning:** Enable Dynamic mode before starting a search. Once the path is initially computed, the agent (purple circle) will travel along the path. As it moves, there is a probability that walls spawn randomly. If a wall collides with the pre-calculated path, the agent detects it and re-calculates an optimal path from its current location.
- **Real-Time Metrics:** Dashboard display of Execution Time, Nodes Visited, and Path Cost.

## Installation & Dependencies

1. **Python:** Ensure you have Python 3.8+ installed.
2. **Pygame:** Install the required library `pygame` using pip.

```bash
pip install pygame
```

## How To Run
Execute the main application script:

```bash
python main.py
```

## Usage Instructions

1. **Placing Nodes**:
   - The primary left-click places your **Start Node (Orange)**.
   - The second left-click places your **Goal Node (Turquoise)**.
   - Further left-clicks place **Barriers/Walls (Black)**.
   - Right-click erases nodes.
2. **Setup Maze**:
   - Use the "Rand Maze (30%)" button to scatter random obstacles.
   - Press the "+/-" buttons next to Rows and Cols and press "Apply Size/Clear" to modify the grid resolution.
3. **Configuration**:
   - Toggle the Algorithm (A* / GBFS).
   - Toggle the Heuristic (Manhattan / Euclidean).
   - Toggle Dynamic Mode (ON / OFF).
4. **Execution**:
   - Click **START SEARCH** to watch the algorithm explore and trace the optimal path.
   - Nodes in the frontier queue become **Yellow**.
   - Visited nodes become **Red**.
   - The final path becomes **Green**.
5. **Dynamic Agent Movement**:
   - If Dynamic Mode is set to ON, after path calculation, the agent will move. You may see obstacles spawn in real-time. If blocked, you will see a rapid re-planning visualization.
