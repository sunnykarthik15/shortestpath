import pygame
import random
from queue import PriorityQueue, Queue

pygame.init()

WIDTH = 800
ROWS = 40

WIN = pygame.display.set_mode((WIDTH, WIDTH))
pygame.display.set_caption("Pathfinding Visualizer")

WHITE  = (255,255,255)
BLACK  = (0,0,0)
RED    = (255,0,0)
GREEN  = (0,255,0)
BLUE   = (0,0,255)
ORANGE = (255,165,0)
PURPLE = (128,0,128)
GREY   = (200,200,200)


class Node:

    def __init__(self, row, col, width):
        self.row = row
        self.col = col
        self.x = row * width
        self.y = col * width
        self.width = width
        self.color = WHITE
        self.neighbors = []

    def draw(self, win):
        pygame.draw.rect(
            win,
            self.color,
            (self.x, self.y, self.width, self.width)
        )

    def reset(self):
        self.color = WHITE

    def make_start(self):
        self.color = ORANGE

    def make_end(self):
        self.color = PURPLE

    def make_barrier(self):
        self.color = BLACK

    def make_open(self):
        self.color = GREEN

    def make_closed(self):
        self.color = RED

    def make_path(self):
        self.color = BLUE

    def is_barrier(self):
        return self.color == BLACK

    def update_neighbors(self, grid):
        self.neighbors = []

        if self.row < ROWS-1 and not grid[self.row+1][self.col].is_barrier():
            self.neighbors.append(grid[self.row+1][self.col])

        if self.row > 0 and not grid[self.row-1][self.col].is_barrier():
            self.neighbors.append(grid[self.row-1][self.col])

        if self.col < ROWS-1 and not grid[self.row][self.col+1].is_barrier():
            self.neighbors.append(grid[self.row][self.col+1])

        if self.col > 0 and not grid[self.row][self.col-1].is_barrier():
            self.neighbors.append(grid[self.row][self.col-1])


def make_grid():
    grid = []
    gap = WIDTH // ROWS

    for i in range(ROWS):
        grid.append([Node(i, j, gap) for j in range(ROWS)])

    return grid


def draw_grid(win, grid):

    win.fill(WHITE)

    for row in grid:
        for node in row:
            node.draw(win)

    gap = WIDTH // ROWS

    for i in range(ROWS):
        pygame.draw.line(win, GREY, (0, i*gap), (WIDTH, i*gap))
        pygame.draw.line(win, GREY, (i*gap, 0), (i*gap, WIDTH))

    pygame.display.update()


def generate_maze(grid):

    for row in grid:
        for node in row:
            if random.random() < 0.30:
                node.make_barrier()


def heuristic(a, b):
    return abs(a[0]-b[0]) + abs(a[1]-b[1])


def reconstruct_path(came, current, draw):

    while current in came:
        current = came[current]
        current.make_path()
        draw()


# BFS
def bfs(grid, start, end, draw):

    q = Queue()
    q.put(start)

    visited = {start}
    came = {}

    while not q.empty():

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()

        current = q.get()

        if current == end:
            reconstruct_path(came, end, draw)
            return True

        for n in current.neighbors:

            if n not in visited:
                visited.add(n)
                came[n] = current
                q.put(n)
                n.make_open()

        if current != start:
            current.make_closed()

        draw()
        pygame.time.delay(10)

    return False


# DFS
def dfs(grid, start, end, draw):

    stack = [start]
    visited = {start}
    came = {}

    while stack:

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()

        current = stack.pop()

        if current == end:
            reconstruct_path(came, end, draw)
            return True

        for n in current.neighbors:

            if n not in visited:
                visited.add(n)
                came[n] = current
                stack.append(n)
                n.make_open()

        if current != start:
            current.make_closed()

        draw()
        pygame.time.delay(10)

    return False


# Dijkstra
def dijkstra(grid, start, end, draw):

    pq = PriorityQueue()
    count = 0

    pq.put((0, count, start))

    dist = {start: 0}
    came = {}

    while not pq.empty():

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()

        current = pq.get()[2]

        if current == end:
            reconstruct_path(came, end, draw)
            return True

        for n in current.neighbors:

            new_cost = dist[current] + 1

            if n not in dist or new_cost < dist[n]:
                dist[n] = new_cost
                came[n] = current
                count += 1
                pq.put((new_cost, count, n))
                n.make_open()

        if current != start:
            current.make_closed()

        draw()
        pygame.time.delay(10)

    return False


# A*
def astar(grid, start, end, draw):

    pq = PriorityQueue()
    count = 0

    pq.put((0, count, start))

    g = {start: 0}
    came = {}

    while not pq.empty():

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()

        current = pq.get()[2]

        if current == end:
            reconstruct_path(came, end, draw)
            return True

        for n in current.neighbors:

            temp = g[current] + 1

            if n not in g or temp < g[n]:

                g[n] = temp
                f = temp + heuristic((n.row, n.col), (end.row, end.col))

                count += 1
                pq.put((f, count, n))

                came[n] = current
                n.make_open()

        if current != start:
            current.make_closed()

        draw()
        pygame.time.delay(10)

    return False


def get_clicked(pos):

    gap = WIDTH // ROWS
    y, x = pos

    return y // gap, x // gap


def main():

    grid = make_grid()
    start = None
    end = None

    run = True

    while run:

        draw_grid(WIN, grid)

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                run = False

            if pygame.mouse.get_pressed()[0]:

                row, col = get_clicked(pygame.mouse.get_pos())
                node = grid[row][col]

                if not start:
                    start = node
                    start.make_start()

                elif not end:
                    end = node
                    end.make_end()

                else:
                    node.make_barrier()

            if pygame.mouse.get_pressed()[2]:

                row, col = get_clicked(pygame.mouse.get_pos())
                grid[row][col].reset()

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_m:
                    generate_maze(grid)

                if event.key == pygame.K_c:
                    grid = make_grid()
                    start = None
                    end = None

                if start and end:

                    for row in grid:
                        for node in row:
                            node.update_neighbors(grid)

                    draw_fn = lambda: draw_grid(WIN, grid)

                    if event.key == pygame.K_1:
                        bfs(grid, start, end, draw_fn)

                    if event.key == pygame.K_2:
                        dfs(grid, start, end, draw_fn)

                    if event.key == pygame.K_3:
                        dijkstra(grid, start, end, draw_fn)

                    if event.key == pygame.K_4:
                        astar(grid, start, end, draw_fn)

    pygame.quit()


main()
