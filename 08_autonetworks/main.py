import sys
from collections import defaultdict

adj = defaultdict(set)
for line in open(sys.argv[1]):
    if not line.startswith("#"):
        a, b = map(int, line.split())
        if a != b:
            adj[a].add(b)
            adj[b].add(a)

pairs = [(len(adj[a]) + len(adj[b]) - 1, a, b)
         for a in adj for b in adj[a] if a < b and adj[a] & adj[b]]
n, a, b = min(p for p in pairs if p[0] >= 10)
c = min(adj[a] & adj[b])
print(f"Слабо связанных пар в графе: {len(pairs)}")
print(f"A={a}: соседи {sorted(adj[a])}")
print(f"B={b}: соседи {sorted(adj[b])}")
print(f"Рёбер у пары: {n}")
print(f"Напрямую: {a}-{b}; в обход: {a}-{c}-{b}")
assert b in adj[a] and c in adj[a] and b in adj[c] and n >= 10
