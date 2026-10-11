import sys
from collections import defaultdict

adj = defaultdict(set)
for line in open(sys.argv[1]):
    if not line.startswith("#"):
        a, b = map(int, line.split())
        if a != b:
            adj[a].add(b)
            adj[b].add(a)

for a in sorted(adj):
    for b in sorted(adj[a]):
        common = adj[a] & adj[b]
        if a < b and common and len(adj[a]) + len(adj[b]) - 1 >= 10:
            print(f"A={a} (deg {len(adj[a])}), B={b} (deg {len(adj[b])})")
            print(f"edges: {len(adj[a]) + len(adj[b]) - 1}, direct: {a}-{b}, detour via: {sorted(common)[0]}")
            sys.exit()
print("not found")
