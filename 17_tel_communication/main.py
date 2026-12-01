from sys import stdin


TIME_LIMIT = 10_000


def earliest_peak(calls):
    changes = [0] * (2 * TIME_LIMIT + 1)
    for start, end in calls:
        changes[start + TIME_LIMIT] += 1
        changes[end + TIME_LIMIT] -= 1

    active = peak = peak_time = 0
    for time, change in enumerate(changes, start=-TIME_LIMIT):
        active += change
        if active > peak:
            peak = active
            peak_time = time
    return peak_time


def main():
    count = int(stdin.buffer.readline())
    calls = (map(int, stdin.buffer.readline().split()) for _ in range(count))
    print(earliest_peak(calls))


if __name__ == "__main__":
    main()
