import sys


def has_c4(n, edges):
    adj = [set() for _ in range(n + 1)]
    for a, b in edges:
        if a != b:
            adj[a].add(b)
            adj[b].add(a)
    for u in range(1, n + 1):
        seen = set()
        for v in adj[u]:
            for w in adj[v]:
                if w != u:
                    if w in seen:
                        return True
                    seen.add(w)
    return False


def solve(text):
    t = list(map(int, text.split()))
    k, p, out = t[0], 1, []
    for _ in range(k):
        n, m = t[p], t[p + 1]
        p += 2
        edges = [(t[p + 2 * i], t[p + 2 * i + 1]) for i in range(m)]
        p += 2 * m
        out.append(1 if has_c4(n, edges) else -1)
    return out


if __name__ == "__main__":
    sample = "2\n4 5\n3 4\n4 2\n3 2\n3 1\n1 2\n\n4 4\n1 2\n3 4\n2 4\n4 1\n"
    assert solve(sample) == [1, -1]
    res = solve(open(sys.argv[1] if len(sys.argv) > 1 else "square_graph_dataset.txt").read())
    open("output.txt", "w").write(" ".join(map(str, res)) + "\n")
    print(*res)
