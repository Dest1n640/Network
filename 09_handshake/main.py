import glob
import os
from collections import Counter
from statistics import median

import matplotlib
import networkx as nx

matplotlib.use("Agg")
import matplotlib.pyplot as plt

here = os.path.dirname(os.path.abspath(__file__))
files = sorted(glob.glob(f"{here}/social-networks/*.edges"), key=lambda f: int(os.path.basename(f)[:-6]))


def distribution(g):
    # unordered pairs of distinct reachable vertices: {distance: pair count}
    # ponytail: BFS from every node, O(V*E); fine up to ~10^4 nodes
    c = Counter()
    for _, dists in nx.all_pairs_shortest_path_length(g):
        c.update(d for d in dists.values() if d > 0)
    return {d: n // 2 for d, n in sorted(c.items())}  # each pair seen twice (undirected)


def stats(dist):
    # mode = most frequent distance, median over the expanded sample of pair distances
    mode = max(dist, key=dist.get)
    med = median(d for d, n in dist.items() for _ in range(n))
    return mode, med


graphs = {os.path.basename(f)[:-6]: nx.read_edgelist(f, nodetype=int) for f in files}
graphs["ALL"] = nx.compose_all(graphs.values())  # union of all 10 ego networks

fig, axes = plt.subplots(3, 4, figsize=(18, 11))
for ax, (name, g) in zip(axes.flat, graphs.items()):
    dist = distribution(g)
    mode, med = stats(dist)
    total = sum(dist.values())
    comps = nx.number_connected_components(g)
    print(f"=== {name}: nodes={g.number_of_nodes()} edges={g.number_of_edges()} components={comps} "
          f"pairs={total} diameter(max dist)={max(dist)} mode={mode} median={med}")
    for d, n in dist.items():
        print(f"  dist {d}: {n} pairs ({100 * n / total:.2f}%)")
    ax.bar(dist.keys(), dist.values())
    ax.set_title(f"{name}: mode={mode}, median={med}")
    ax.set_xlabel("shortest path length")
    ax.set_ylabel("pairs")
for ax in list(axes.flat)[len(graphs):]:
    ax.axis("off")
fig.tight_layout()
fig.savefig(f"{here}/distribution.png", dpi=110)
