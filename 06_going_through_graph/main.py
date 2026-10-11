import sys

n = int(input("Число вершин N: "))
print(f"Матрица смежности ({n} строк по {n} чисел):")
adj = [list(map(int, input().split())) for _ in range(n)]
k = input("Начальная вершина K (номер с 0 или буква A, B, ...): ").strip()
k = int(k) if k.isdigit() else ord(k.upper()) - ord("A")

dist = [None] * n 


def walk(v, d):
    if dist[v] is not None and dist[v] <= d:
        return
    dist[v] = d
    for u in range(n):
        if adj[v][u]:
            walk(u, d + 1)


sys.setrecursionlimit(10000)
walk(k, 0)
for v in range(n):
    print(chr(ord("A") + v), "-" if dist[v] is None else dist[v])
