"""Exact minimum spanning tree weight, built for speed in pure Python.

The input format is fixed: plain decimal integers separated by one space,
one edge per line, every line ending in LF.  That lets the whole file be
turned into a JSON array by translating the separators to commas, so the
standard library's C JSON scanner parses every integer (weights up to
2**62 - 1 stay exact) far faster than splitting and converting token by
token in Python.  Edges are then sorted by weight only and fed to
Kruskal's algorithm with union by size.
"""

from operator import itemgetter
from os import environ, listdir

# Translating both separators (space and LF) to commas turns the input
# text into the body of a JSON array of integers.
_SEPARATORS = bytes.maketrans(b" \n", b",,")


def solve(data):
    """Return the MST total weight for one graph, or -1 if disconnected."""
    # The header alone settles two cases without parsing every edge:
    # a single vertex is connected with weight 0, and fewer than n - 1
    # edges can never join n vertices.
    head = data.split(b"\n", 1)[0].split()
    n = int(head[0])
    if n == 1:
        return 0
    if int(head[1]) < n - 1:
        return -1
    # Deferred so the early exits above never pay for importing json.
    from json import loads

    # Drop the final LF, translate separators, and wrap as a JSON array.
    if data[-1:] == b"\n":
        data = data[:-1]
    a = loads(b"[" + data.translate(_SEPARATORS) + b"]")
    # a is [n, m, u0, v0, w0, u1, v1, w1, ...]; strided slices (built in
    # C) split it into weight / endpoint columns, and zip pairs them
    # into (weight, u, v) tuples.  Sorting by the weight column only
    # keeps ties cheap: equal weights never compare endpoints.
    edges = list(zip(a[4::3], a[2::3], a[3::3]))
    del a, data
    edges.sort(key=itemgetter(0))
    # Kruskal with union by size.  parent[x] is x itself for a root,
    # otherwise the next vertex towards the root; size[root] is the
    # component's vertex count, which keeps every tree shallow.
    parent = list(range(n))
    size = [1] * n
    total = 0
    need = n - 1  # tree edges still missing
    for w, u, v in edges:
        pu = parent[u]
        pv = parent[v]
        # Same parent (and not a root paired with itself) means u and v
        # are already in one component: this edge would close a cycle.
        # Loops land here too whenever their vertex is not a root.
        if pu == pv and pu != u:
            continue
        # Find each root, then point u and v straight at it.  Union by
        # size bounds the walk, so no recursion and no deep chains.
        ru = pu
        if ru != u:
            while parent[ru] != ru:
                ru = parent[ru]
            parent[u] = ru
        rv = pv
        if rv != v:
            while parent[rv] != rv:
                rv = parent[rv]
            parent[v] = rv
        if ru != rv:
            # Attach the smaller component under the larger one's root.
            if size[ru] < size[rv]:
                ru, rv = rv, ru
            parent[rv] = ru
            size[ru] += size[rv]
            total += w
            need -= 1
            if not need:
                break
    # Anything still missing means the graph has several components.
    return total if not need else -1


def main():
    # In grading the case is the only file in /input and the answer goes
    # to /output/<id>.out; the MAKEFUN_*_DIR variables stand in for those
    # mounts when the harness runs outside a container.
    in_dir = environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = listdir(in_dir)[0]
    with open(in_dir + "/" + name, "rb") as f:
        data = f.read()
    answer = solve(data)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(out_dir + "/" + out_name, "w") as f:
        f.write(str(answer) + "\n")


main()
