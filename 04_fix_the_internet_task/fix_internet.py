import sys


def solve(n, edges):
    island = [0] * (n + 1)
    next_island = 1

    for a, b in edges:
        ia, ib = island[a], island[b]

        if ia == 0 and ib == 0:
            island[a] = island[b] = next_island
            next_island += 1
        elif ia == 0:
            island[a] = ib
        elif ib == 0:
            island[b] = ia
        elif ia != ib:
            old, new = max(ia, ib), min(ia, ib)
            for i in range(1, n + 1):
                if island[i] == old:
                    island[i] = new
        # ia == ib != 0 -> ребро внутри одного островка, ничего не делаем

    # оставшиеся изолированные вершины нумеруем как отдельные островки
    for i in range(1, n + 1):
        if island[i] == 0:
            island[i] = next_island
            next_island += 1

    num_islands = len(set(island[1:n + 1]))
    edges_to_add = num_islands - 1
    return island[1:n + 1], edges_to_add


def read_input(stream):
    n = int(stream.readline())
    edges = []
    for line in stream:
        line = line.strip()
        if not line:
            continue
        a, b = map(int, line.split())
        edges.append((a, b))
    return n, edges


def main():
    if len(sys.argv) > 1:
        with open(sys.argv[1], encoding="utf-8") as f:
            n, edges = read_input(f)
    else:
        n, edges = read_input(sys.stdin)

    island, answer = solve(n, edges)

    print("Массив островков:", island)
    print("Нужно добавить ребер:", answer)


if __name__ == "__main__":
    main()
