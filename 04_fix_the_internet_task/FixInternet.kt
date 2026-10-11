import java.io.BufferedReader
import java.io.File
import java.io.InputStreamReader

fun solve(n: Int, edges: List<Pair<Int, Int>>): Pair<List<Int>, Int> {
    val island = IntArray(n + 1)
    var nextIsland = 1

    for ((a, b) in edges) {
        val ia = island[a]
        val ib = island[b]

        if (ia == 0 && ib == 0) {
            island[a] = nextIsland
            island[b] = nextIsland
            nextIsland += 1
        } else if (ia == 0) {
            island[a] = ib
        } else if (ib == 0) {
            island[b] = ia
        } else if (ia != ib) {
            val old = maxOf(ia, ib)
            val new = minOf(ia, ib)
            for (i in 1..n) {
                if (island[i] == old) {
                    island[i] = new
                }
            }
        }
        // ia == ib != 0 -> ребро внутри одного островка, ничего не делаем
    }

    // оставшиеся изолированные вершины нумеруем как отдельные островки
    for (i in 1..n) {
        if (island[i] == 0) {
            island[i] = nextIsland
            nextIsland += 1
        }
    }

    val result = island.slice(1..n)
    val numIslands = result.toSet().size
    val edgesToAdd = numIslands - 1
    return Pair(result, edgesToAdd)
}

fun readInput(reader: BufferedReader): Pair<Int, List<Pair<Int, Int>>> {
    val n = reader.readLine().trim().toInt()
    val edges = mutableListOf<Pair<Int, Int>>()
    var line: String?
    while (reader.readLine().also { line = it } != null) {
        val trimmed = line!!.trim()
        if (trimmed.isEmpty()) continue
        val (a, b) = trimmed.split(Regex("\\s+")).map { it.toInt() }
        edges.add(Pair(a, b))
    }
    return Pair(n, edges)
}

fun main(args: Array<String>) {
    val reader = if (args.isNotEmpty()) {
        File(args[0]).bufferedReader(Charsets.UTF_8)
    } else {
        BufferedReader(InputStreamReader(System.`in`))
    }

    val (n, edges) = readInput(reader)
    val (island, answer) = solve(n, edges)

    println("Массив островков: $island")
    println("Нужно добавить ребер: $answer")
}
