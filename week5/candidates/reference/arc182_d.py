import sys


def minimum_moves(start, goal, modulus):
    if modulus == 2:
        return 0 if start == goal else -1
    # Lift both paths to integers with all adjacent gaps in [1, modulus-1].
    # Alignments of the goal then differ only by a shared multiple of modulus.
    delta = goal[0] - start[0]
    shifts = [delta]
    for i in range(1, len(start)):
        delta += (goal[i] - goal[i - 1]) % modulus
        delta -= (start[i] - start[i - 1]) % modulus
        shifts.append(delta)
    median = sorted(shifts)[len(shifts) // 2]
    lower = median // modulus * modulus
    return min(sum(abs(value - offset) for value in shifts)
               for offset in (lower, lower + modulus))


if __name__ == "__main__":
    values = list(map(int, sys.stdin.read().split()))
    size, modulus = values[:2]
    print(minimum_moves(values[2:2 + size], values[2 + size:], modulus))
