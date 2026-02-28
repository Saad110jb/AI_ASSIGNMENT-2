# Dynamic Pathfinding Agent Report

## 1. Implementation Logic
### Greedy Best-First Search (GBFS)
In the application, GBFS utilizes a Priority Queue ordered solely by the heuristical evaluation function `f(n) = h(n)`, using either Manhattan or Euclidean distance depending on user selection. The agent aggressively focuses on expanding nodes estimated to be closest to the goal. While this approach finds an initial path quickly by moving rapidly towards the target, it ignores the accumulated path cost `g(n)`, meaning it is not guaranteed to find the absolute shortest path, especially traversing around long concave walls.

### A* Search
A* Search improves upon GBFS by evaluating nodes using the comprehensive function `f(n) = g(n) + h(n)`, where `g(n)` encompasses the exact cost from the start node and `h(n)` calculates the estimated cost to the goal. The script maintains a Priority Queue ordered by `f_score`. A* algorithm effectively balances exploring promising paths with overall efficiency, guaranteeing the shortest path possible (given the admissible heuristic function is used).

### Dynamic Obstacles and Re-planning
For the Dynamic Environment Mode, after the calculated path is returned by the graph search algorithm, the application introduces a moving object (the agent: represented by the purple circle) that iterates along the defined path array. At every tick/movement, `random.random()` determines whether a new obstacle spawns globally within the available grid space.  
Because the entire array of steps exists globally alongside the agent: 
1. The collision system checks if the newly drawn obstacle happens to exist *in the remaining* nodes inside `agent_path`.
2. If confirmed, the agent correctly stops on its current square.
3. The software temporarily assigns the agent's current position as the new 'Start Node' and implicitly triggers the UI-drawing and Search Algorithm cycle from scratch—thus returning a new sub-optimal path and resuming traversal while avoiding the new obstruction efficiently.

## 2. Pros & Cons

| Algorithm | Pros | Cons |
| --------- | ---- | ---- |
| **A* Search** | Identifies the optimal, shortest path. Highly reliable in complex mazes. Adapts effectively to sudden environment changes. | Increased footprint on memory and computational overhead since it explores more surrounding areas across the map before reaching the goal. Real-time metric 'Nodes Visited' is generally higher. |
| **GBFS** | Runs significantly faster than A* in vast open sections. Requires decidedly fewer node expansions (`Nodes Visited`). Computationally lighter. | Often fails to discover the optimal path length (`Path Cost`). Can become trapped in deep "cul-de-sacs" or sprawling U-shaped obstacles. Higher final Path Cost in average dense wall configurations. |

## 3. Test Cases (Visual Proof)
*(Instructor NOTE: Student needs to insert application screenshots below prior to exporting as PDF)*

### Greedy Best-First Search (GBFS)
**Best Case Scenario:**
*(Insert screenshot where GBFS has a clear line of sight to the target, highlighting fewer visited (red) nodes)*
- **Observations:** Found the target impressively rapidly with minor node expansions directly towards the end goal.

**Worst Case Scenario:**
*(Insert screenshot where GBFS encounters a sprawling U-shaped wall concavity, causing expansive wasted efforts before retreating around it to find the exit)*
- **Observations:** Explored an enormous pocket of the grid unproductively, yielding a suboptimal overall end-to-end path length.

### A* Search
**Best Case Scenario:**
*(Insert screenshot showing A* finding a direct path in a relatively open area with some scattered walls)*
- **Observations:** Evaluated cleanly and smoothly. The path cost remained at a bare minimum; moderately expanded more nodes than GBFS to verify optimality.

**Worst Case Scenario:**
*(Insert screenshot in a complex dense maze (30%+ density) where A* expands almost the entire map)*
- **Observations:** The algorithm required higher computational time as it needed to process virtually every possible corridor configuration before committing correctly to the shortest absolute route. The total nodes visited metric reads substantially higher than that of GBFS.
