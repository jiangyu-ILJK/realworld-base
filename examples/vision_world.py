"""Example: a tiny vision world (requires numpy).

    pip install realworld-base[examples]
    python examples/vision_world.py

The agent is given a handful of primitive functions and must decide, per task,
which one passes the gate: train-perfect and >= 90% held-out.
"""

import numpy as np

S = 8
RNG = np.random.default_rng(0)


def blank():
    return np.zeros((S, S), dtype=np.uint8)


def add_square(img, r, c, sz=2):
    img[r:r + sz, c:c + sz] = 255


def count_image(k):
    img = blank()
    slots = [(1, 1), (1, 5), (4, 1), (4, 5)][:k]
    for (r, c) in slots:
        add_square(img, r, c)
    return img, k


def sym_image(sym):
    img = blank()
    half = (RNG.integers(0, 2, size=(S, S // 2)) * 255).astype(np.uint8)
    img[:, :S // 2] = half
    if sym:
        img[:, S // 2:] = half[:, ::-1]
    else:
        img[:, S // 2:] = RNG.integers(0, 2, size=(S, S - S // 2)) * 255
    return img, bool(sym)


def ink(img):
    return int((img > 0).sum())


def blobs(img):
    m = img > 0
    seen = np.zeros_like(m)
    n = 0
    for i in range(S):
        for j in range(S):
            if m[i, j] and not seen[i, j]:
                n += 1
                stack = [(i, j)]
                seen[i, j] = True
                while stack:
                    r, c = stack.pop()
                    for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        rr, cc = r + dr, c + dc
                        if 0 <= rr < S and 0 <= cc < S and m[rr, cc] and \
                                not seen[rr, cc]:
                            seen[rr, cc] = True
                            stack.append((rr, cc))
    return n


def hsym(img):
    return bool(np.array_equal(img, img[:, ::-1]))


PRIMS = {"ink": ink, "blobs": blobs, "hsym": hsym}
TASKS = {
    "count": (lambda: count_image(int(RNG.integers(1, 5)))),
    "sym": (lambda: sym_image(bool(RNG.integers(0, 2)))),
}


def dataset(task, n):
    return [TASKS[task]() for _ in range(n)]


def predict(name, img):
    v = PRIMS[name](img)
    if isinstance(v, bool):
        return int(v)
    return v


def select(task):
    train = dataset(task, 20)
    held = dataset(task, 20)
    best = None
    for name in PRIMS:
        tr = sum(1 for img, lab in train if predict(name, img) == lab) / 20
        if tr < 1.0:
            continue
        te = sum(1 for img, lab in held if predict(name, img) == lab) / 20
        if te >= 0.9 and (best is None or te > best[1]):
            best = (name, te)
    return best


class Adapter:
    name = "vision_world"

    def discover(self):
        return {"primitives": sorted(PRIMS)}

    def curriculum(self):
        return [{"task": t} for t in TASKS]

    def solve(self):
        out = {}
        for t in TASKS:
            best = select(t)
            out[t] = {"primitive": best[0] if best else None,
                      "heldout": best[1] if best else 0.0}
        return out


make = lambda: Adapter()  # noqa: E731


if __name__ == "__main__":
    a = Adapter()
    print("discover:", a.discover())
    print("solve:", a.solve())
