"""Example: a tactile grid world (no dependencies).

    python examples/grid_world.py

The agent sees a 3x3 patch around itself, learns what the symbols mean by
walking into them, and explores until it reaches the goal.
"""

from collections import deque

W = H = 6
DIRS = {"up": (-1, 0), "down": (1, 0), "left": (0, -1), "right": (0, 1)}
WALLS = {(1, 2), (2, 2), (3, 2)}
START = (0, 0)
GOAL = (5, 5)


def grid():
    g = [["0"] * W for _ in range(H)]
    for r, c in WALLS:
        g[r][c] = "1"
    g[GOAL[0]][GOAL[1]] = "2"
    return g


class World:
    def __init__(self):
        self.g = grid()
        self.pos = list(START)
        self.done = False

    def observe(self):
        r, c = self.pos
        out = []
        for dr in (-1, 0, 1):
            row = []
            for dc in (-1, 0, 1):
                rr, cc = r + dr, c + dc
                row.append(self.g[rr][cc] if (0 <= rr < H and 0 <= cc < W)
                           else "1")
            out.append(tuple(row))
        return tuple(out)

    def step(self, a):
        dr, dc = DIRS[a]
        r, c = self.pos[0] + dr, self.pos[1] + dc
        if not (0 <= r < H and 0 <= c < W) or self.g[r][c] == "1":
            return self.observe(), "blocked"
        self.pos = [r, c]
        if self.g[r][c] == "2":
            self.done = True
            return self.observe(), "goal"
        return self.observe(), "ok"


def discover():
    """walk into things: wall = blocked, goal = terminal"""
    w = World()
    _, res = w.step("down")
    floor_blocked = res == "blocked"
    w2 = World()
    w2.pos = [GOAL[0] - 1, GOAL[1]]
    _, res2 = w2.step("down")
    return {"wall": "1", "goal": "2", "floor_is_walkable": not floor_blocked,
            "goal_terminates": res2 == "goal"}


def next_action(w, known, sem):
    r, c = w.pos
    q = deque([((r, c), [])])
    seen = {(r, c)}
    while q:
        (cr, cc), path = q.popleft()
        for d, (dr, dc) in DIRS.items():
            nr, nc = cr + dr, cc + dc
            if not (0 <= nr < H and 0 <= nc < W):
                continue
            v = known.get((nr, nc))
            if v is None:
                return (path + [d])[0]
            if v == sem["wall"]:
                continue
            if v == sem["goal"]:
                return (path + [d])[0]
            if (nr, nc) in seen:
                continue
            seen.add((nr, nc))
            q.append(((nr, nc), path + [d]))
    return None


def solve(sem, max_steps=200):
    w = World()
    known = {}
    steps = 0
    while steps < max_steps and not w.done:
        r, c = w.pos
        obs = w.observe()
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                rr, cc = r + dr, c + dc
                if 0 <= rr < H and 0 <= cc < W:
                    known[(rr, cc)] = obs[dr + 1][dc + 1]
        a = next_action(w, known, sem)
        if a is None:
            break
        _, res = w.step(a)
        steps += 1
        if res == "goal":
            return True, steps
    return w.done, steps


class Adapter:
    name = "grid_world"

    def discover(self):
        return discover()

    def curriculum(self):
        return [{"task": "reach goal"}]

    def solve(self):
        sem = discover()
        ok, steps = solve(sem)
        return {"solved": ok, "steps": steps}


make = lambda: Adapter()  # noqa: E731


if __name__ == "__main__":
    a = Adapter()
    print("discover:", a.discover())
    print("solve:", a.solve())
