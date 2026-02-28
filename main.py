import pygame
import math
from queue import PriorityQueue
import random
import time
import sys

pygame.init()

# ----------------- Configuration & Constants -----------------
WIDTH = 1000
HEIGHT = 800
GRID_WIDTH = 800
UI_WIDTH = 200
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Dynamic Pathfinding Agent")

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)           # Visited
GREEN = (0, 255, 0)         # Path
BLUE = (0, 0, 255)          
YELLOW = (255, 255, 0)      # Frontier
ORANGE = (255, 165, 0)      # Start
TURQUOISE = (64, 224, 208)  # End
GREY = (128, 128, 128)
DARK_GREY = (50, 50, 50)
LIGHT_GREY = (200, 200, 200)
AGENT_COLOR = (128, 0, 128) # Agent moving

font = pygame.font.SysFont("Arial", 16)
large_font = pygame.font.SysFont("Arial", 20, bold=True)

# ----------------- Data Structures -----------------
class Node:
    def __init__(self, row, col, cell_w, cell_h, total_rows, total_cols):
        self.row = row
        self.col = col
        self.x = col * cell_w
        self.y = row * cell_h
        self.color = WHITE
        self.neighbors = []
        self.cell_w = cell_w
        self.cell_h = cell_h
        self.total_rows = total_rows
        self.total_cols = total_cols
        self.is_agent = False

    def get_pos(self):
        return self.row, self.col

    def is_closed(self):
        return self.color == RED

    def is_open(self):
        return self.color == YELLOW

    def is_barrier(self):
        return self.color == BLACK

    def is_start(self):
        return self.color == ORANGE

    def is_end(self):
        return self.color == TURQUOISE

    def reset(self):
        self.color = WHITE
        self.is_agent = False

    def make_start(self):
        self.color = ORANGE

    def make_closed(self):
        self.color = RED

    def make_open(self):
        self.color = YELLOW

    def make_barrier(self):
        self.color = BLACK

    def make_end(self):
        self.color = TURQUOISE

    def make_path(self):
        self.color = GREEN

    def draw(self, win):
        pygame.draw.rect(win, self.color, (self.x, self.y, self.cell_w, self.cell_h))
        if self.is_agent:
            pygame.draw.circle(win, AGENT_COLOR, (self.x + self.cell_w//2, self.y + self.cell_h//2), min(self.cell_w, self.cell_h)//2 - 2)

    def update_neighbors(self, grid):
        self.neighbors = []
        # DOWN
        if self.row < self.total_rows - 1 and not grid[self.row + 1][self.col].is_barrier():
            self.neighbors.append(grid[self.row + 1][self.col])
        # UP
        if self.row > 0 and not grid[self.row - 1][self.col].is_barrier():
            self.neighbors.append(grid[self.row - 1][self.col])
        # RIGHT
        if self.col < self.total_cols - 1 and not grid[self.row][self.col + 1].is_barrier():
            self.neighbors.append(grid[self.row][self.col + 1])
        # LEFT
        if self.col > 0 and not grid[self.row][self.col - 1].is_barrier():
            self.neighbors.append(grid[self.row][self.col - 1])

# ----------------- Grid Methods -----------------
def make_grid(rows, cols):
    grid = []
    cell_w = GRID_WIDTH / cols
    cell_h = HEIGHT / rows
    for i in range(rows):
        grid.append([])
        for j in range(cols):
            node = Node(i, j, cell_w, cell_h, rows, cols)
            grid[i].append(node)
    return grid

def draw_grid_lines(win, rows, cols):
    cell_w = GRID_WIDTH / cols
    cell_h = HEIGHT / rows
    for i in range(rows):
        pygame.draw.line(win, GREY, (0, i * cell_h), (GRID_WIDTH, i * cell_h))
    for j in range(cols):
        pygame.draw.line(win, GREY, (j * cell_w, 0), (j * cell_w, HEIGHT))

def draw(win, grid, rows, cols, ui_state, buttons):
    win.fill(WHITE)
    
    # Draw Nodes
    for row in grid:
        for node in row:
            node.draw(win)
            
    draw_grid_lines(win, rows, cols)
    
    # Draw UI Panel
    pygame.draw.rect(win, DARK_GREY, (GRID_WIDTH, 0, UI_WIDTH, HEIGHT))
    
    # Draw buttons
    for btn in buttons.values():
        pygame.draw.rect(win, btn["color"], btn["rect"])
        pygame.draw.rect(win, BLACK, btn["rect"], 2) # Border
        text_surf = font.render(btn["text"], True, BLACK)
        win.blit(text_surf, (btn["rect"].x + (btn["rect"].width - text_surf.get_width()) // 2, 
                             btn["rect"].y + (btn["rect"].height - text_surf.get_height()) // 2))

    # Draw Stats text
    y_offset = 550
    stats = [
        ("Nodes Visited:", str(ui_state["nodes_visited"])),
        ("Path Cost:", str(ui_state["path_cost"])),
        ("Exec Time (ms):", f"{ui_state['exec_time']:.2f}")
    ]
    
    for label, val in stats:
        lbl_surf = font.render(label, True, WHITE)
        val_surf = font.render(val, True, YELLOW)
        win.blit(lbl_surf, (GRID_WIDTH + 10, y_offset))
        win.blit(val_surf, (GRID_WIDTH + 10, y_offset + 20))
        y_offset += 50
        
    pygame.display.update()

def get_clicked_pos(pos, rows, cols):
    x, y = pos
    if x >= GRID_WIDTH:
        return -1, -1 # Clicked in UI
    cell_w = GRID_WIDTH / cols
    cell_h = HEIGHT / rows
    row = int(y // cell_h)
    col = int(x // cell_w)
    return row, col

def generate_random_maze(grid, density=0.3):
    start_node, end_node = None, None
    for row in grid:
        for node in row:
            if node.is_start():
                start_node = node
            elif node.is_end():
                end_node = node
            if not node.is_start() and not node.is_end():
                node.reset()
                
    for row in grid:
        for node in row:
            if node != start_node and node != end_node:
                if random.random() < density:
                    node.make_barrier()

# ----------------- Pathfinding Algorithms -----------------

def h(p1, p2, heuristic_type):
    x1, y1 = p1
    x2, y2 = p2
    if heuristic_type == "Manhattan":
        return abs(x1 - x2) + abs(y1 - y2)
    elif heuristic_type == "Euclidean":
        return math.sqrt((x1 - x2)**2 + (y1 - y2)**2)
    return 0

def reconstruct_path(came_from, current, draw_func):
    path = []
    while current in came_from:
        path.append(current)
        current = came_from[current]
        if not current.is_start():
            current.make_path()
        draw_func()
    path.reverse()
    return path

def algorithm(draw_func, grid, start, end, alg_type, heuristic_type, ui_state):
    nodes_visited = 0
    start_time = time.time()
    
    count = 0
    open_set = PriorityQueue()
    open_set.put((0, count, start))
    came_from = {}
    
    g_score = {node: float("inf") for row in grid for node in row}
    g_score[start] = 0
    
    f_score = {node: float("inf") for row in grid for node in row}
    f_score[start] = h(start.get_pos(), end.get_pos(), heuristic_type) if alg_type == "A*" else 0

    open_set_hash = {start}

    while not open_set.empty():
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        current = open_set.get()[2]
        open_set_hash.remove(current)

        if current == end:
            ui_state["exec_time"] = (time.time() - start_time) * 1000
            ui_state["nodes_visited"] = nodes_visited
            path = reconstruct_path(came_from, end, draw_func)
            ui_state["path_cost"] = len(path)
            return True, path

        for neighbor in current.neighbors:
            nodes_visited += 1
            temp_g_score = g_score[current] + 1

            if alg_type == "GBFS":
                # In GBFS, we only care about h(n).
                # But to prevent loops, we track if we visited this neighbor.
                # Actually, standard GBFS doesn't use g_score, but we can use it to prevent revisiting.
                if temp_g_score < g_score[neighbor]:
                    came_from[neighbor] = current
                    g_score[neighbor] = temp_g_score
                    f = h(neighbor.get_pos(), end.get_pos(), heuristic_type)
                    if neighbor not in open_set_hash:
                        count += 1
                        open_set.put((f, count, neighbor))
                        open_set_hash.add(neighbor)
                        if neighbor != end:
                            neighbor.make_open()
            
            elif alg_type == "A*":
                if temp_g_score < g_score[neighbor]:
                    came_from[neighbor] = current
                    g_score[neighbor] = temp_g_score
                    f_score[neighbor] = temp_g_score + h(neighbor.get_pos(), end.get_pos(), heuristic_type)
                    if neighbor not in open_set_hash:
                        count += 1
                        open_set.put((f_score[neighbor], count, neighbor))
                        open_set_hash.add(neighbor)
                        if neighbor != end:
                            neighbor.make_open()

        draw_func()

        if current != start:
            current.make_closed()

    ui_state["exec_time"] = (time.time() - start_time) * 1000
    ui_state["nodes_visited"] = nodes_visited
    ui_state["path_cost"] = 0
    return False, []

# ----------------- Dynamic Movement -----------------
def spawn_random_obstacle(grid, start, end, agent_pos):
    # Find free cells
    free_cells = []
    for row in grid:
        for node in row:
            if not node.is_start() and not node.is_end() and not node.is_barrier() and node.get_pos() != agent_pos:
                free_cells.append(node)
                
    if free_cells:
        obstacle = random.choice(free_cells)
        obstacle.make_barrier()
        # Ensure neighbors are updated since grid changed
        for r in grid:
            for n in r:
                n.update_neighbors(grid)
        return obstacle
    return None


# ----------------- Main Loop -----------------
def main():
    rows = 50
    cols = 50
    grid = make_grid(rows, cols)

    start_node = None
    end_node = None

    run = True
    
    ui_state = {
        "algorithm": "A*",
        "heuristic": "Manhattan",
        "dynamic_mode": "OFF",
        "nodes_visited": 0,
        "path_cost": 0,
        "exec_time": 0.0
    }
    
    def create_buttons():
        b = {}
        top = 20
        h = 35
        gap = 10
        # Algorithm Toggle
        b["alg"] = {"rect": pygame.Rect(GRID_WIDTH + 10, top, 180, h), "text": f"Alg: {ui_state['algorithm']}", "color": LIGHT_GREY}
        top += h + gap
        # Heuristic Toggle
        b["heu"] = {"rect": pygame.Rect(GRID_WIDTH + 10, top, 180, h), "text": f"Heu: {ui_state['heuristic']}", "color": LIGHT_GREY}
        top += h + gap
        # Dynamic Mode Toggle
        b["dynamic"] = {"rect": pygame.Rect(GRID_WIDTH + 10, top, 180, h), "text": f"Dynamic: {ui_state['dynamic_mode']}", "color": (150, 200, 150) if ui_state['dynamic_mode'] == "ON" else (200, 150, 150)}
        top += h + gap
        
        # Grid Size controls
        b["rows_minus"] = {"rect": pygame.Rect(GRID_WIDTH + 10, top, 30, h), "text": "-", "color": LIGHT_GREY}
        b["rows_label"] = {"rect": pygame.Rect(GRID_WIDTH + 45, top, 110, h), "text": f"Rows: {rows}", "color": WHITE}
        b["rows_plus"] = {"rect": pygame.Rect(GRID_WIDTH + 160, top, 30, h), "text": "+", "color": LIGHT_GREY}
        top += h + gap
        
        b["cols_minus"] = {"rect": pygame.Rect(GRID_WIDTH + 10, top, 30, h), "text": "-", "color": LIGHT_GREY}
        b["cols_label"] = {"rect": pygame.Rect(GRID_WIDTH + 45, top, 110, h), "text": f"Cols: {cols}", "color": WHITE}
        b["cols_plus"] = {"rect": pygame.Rect(GRID_WIDTH + 160, top, 30, h), "text": "+", "color": LIGHT_GREY}
        top += h + gap
        
        b["apply_size"] = {"rect": pygame.Rect(GRID_WIDTH + 10, top, 180, h), "text": "Apply Size/Clear", "color": (200, 200, 200)}
        top += h + gap
        
        # Actions
        b["start"] = {"rect": pygame.Rect(GRID_WIDTH + 10, top, 180, 45), "text": "START SEARCH", "color": (100, 200, 100)}
        top += 45 + gap
        b["clear_path"] = {"rect": pygame.Rect(GRID_WIDTH + 10, top, 180, h), "text": "Clear Path", "color": (200, 200, 100)}
        top += h + gap
        b["clear_all"] = {"rect": pygame.Rect(GRID_WIDTH + 10, top, 180, h), "text": "Clear All", "color": (200, 100, 100)}
        top += h + gap
        b["rand_maze"] = {"rect": pygame.Rect(GRID_WIDTH + 10, top, 180, h), "text": "Rand Maze (30%)", "color": (150, 150, 200)}
        return b

    buttons = create_buttons()

    # Agent state for Dynamic Mode
    is_agent_moving = False
    agent_path = []
    agent_current_node = None

    while run:
        draw(WIN, grid, rows, cols, ui_state, buttons)

        if is_agent_moving and len(agent_path) > 0:
            pygame.time.delay(100) # Agent speed
            
            # Spawn random obstacle according to small probability (e.g. 10%)
            if random.random() < 0.10:
                spawned = spawn_random_obstacle(grid, start_node, end_node, agent_current_node.get_pos())
                if spawned and spawned in agent_path:
                    print("Collision detected! Re-planning...")
                    # Replan from current pos
                    start_node.is_agent = False
                    start_node = agent_current_node
                    start_node.make_start()
                    
                    # Clear old path/visited states to visually see replan
                    for r in grid:
                        for n in r:
                            if not n.is_barrier() and not n.is_start() and not n.is_end():
                                n.reset()
                    
                    for r in grid:
                        for n in r:
                            n.update_neighbors(grid)
                            
                    found, new_path = algorithm(lambda: draw(WIN, grid, rows, cols, ui_state, buttons), grid, start_node, end_node, ui_state["algorithm"], ui_state["heuristic"], ui_state)
                    
                    if found:
                        agent_path = new_path
                    else:
                        print("No path available anymore.")
                        is_agent_moving = False
                        agent_path = []
            
            if is_agent_moving and len(agent_path) > 0:
                # Move agent
                next_node = agent_path.pop(0)
                agent_current_node.is_agent = False
                agent_current_node = next_node
                agent_current_node.is_agent = True
                
                if agent_current_node == end_node:
                    print("Reached Goal!")
                    agent_current_node.is_agent = False
                    is_agent_moving = False

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False

            if is_agent_moving:
                continue # ignore inputs while strictly observing agent

            # Left Click
            if pygame.mouse.get_pressed()[0]:
                pos = pygame.mouse.get_pos()
                row, col = get_clicked_pos(pos, rows, cols)
                
                if row == -1: # Clicked UI
                    for key, btn in buttons.items():
                        if btn["rect"].collidepoint(pos):
                            if key == "alg":
                                ui_state["algorithm"] = "GBFS" if ui_state["algorithm"] == "A*" else "A*"
                            elif key == "heu":
                                ui_state["heuristic"] = "Euclidean" if ui_state["heuristic"] == "Manhattan" else "Manhattan"
                            elif key == "dynamic":
                                ui_state["dynamic_mode"] = "ON" if ui_state["dynamic_mode"] == "OFF" else "OFF"
                            
                            elif key == "rows_plus":
                                rows = min(100, rows + 5)
                            elif key == "rows_minus":
                                rows = max(10, rows - 5)
                            elif key == "cols_plus":
                                cols = min(100, cols + 5)
                            elif key == "cols_minus":
                                cols = max(10, cols - 5)
                                
                            elif key == "apply_size":
                                grid = make_grid(rows, cols)
                                start_node, end_node = None, None
                            
                            elif key == "clear_all":
                                grid = make_grid(rows, cols)
                                start_node, end_node = None, None
                                ui_state["nodes_visited"] = 0
                                ui_state["path_cost"] = 0
                                ui_state["exec_time"] = 0.0
                                
                            elif key == "clear_path":
                                for r in grid:
                                    for n in r:
                                        if not n.is_barrier() and not n.is_start() and not n.is_end():
                                            n.reset()
                                        n.is_agent = False
                                ui_state["nodes_visited"] = 0
                                ui_state["path_cost"] = 0
                                ui_state["exec_time"] = 0.0
                                
                            elif key == "rand_maze":
                                generate_random_maze(grid, 0.3)
                                
                            elif key == "start":
                                if start_node and end_node:
                                    for r in grid:
                                        for n in r:
                                            n.update_neighbors(grid)
                                            # clear previous visual paths but keep barriers
                                            if not n.is_barrier() and not n.is_start() and not n.is_end():
                                                n.reset()
                                                
                                    found, path = algorithm(lambda: draw(WIN, grid, rows, cols, ui_state, buttons), grid, start_node, end_node, ui_state["algorithm"], ui_state["heuristic"], ui_state)
                                    if found and ui_state["dynamic_mode"] == "ON":
                                        is_agent_moving = True
                                        agent_path = path
                                        agent_current_node = start_node
                                        agent_current_node.is_agent = True
                            
                            buttons = create_buttons() # refresh text
                            # Small delay to prevent rapid clicking
                            pygame.time.delay(100)
                else:
                    node = grid[row][col]
                    if not start_node and node != end_node:
                        start_node = node
                        start_node.make_start()
                    elif not end_node and node != start_node:
                        end_node = node
                        end_node.make_end()
                    elif node != end_node and node != start_node:
                        node.make_barrier()

            # Right Click
            elif pygame.mouse.get_pressed()[2]:
                pos = pygame.mouse.get_pos()
                row, col = get_clicked_pos(pos, rows, cols)
                if row != -1:
                    node = grid[row][col]
                    node.reset()
                    if node == start_node:
                        start_node = None
                    elif node == end_node:
                        end_node = None

    pygame.quit()

if __name__ == "__main__":
    main()
