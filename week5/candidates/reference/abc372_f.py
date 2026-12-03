import sys


def count_walks(size, steps, edges):
    modulus = 998244353
    # In rotating coordinates an ordinary cycle step leaves the slot unchanged.
    slots = [0] * size
    slots[0] = 1
    for step in range(steps):
        offset = step % size
        # Read all sources before changing any destination for the next layer.
        additions = [slots[start - offset] for start, _ in edges]
        for (_, end), count in zip(edges, additions):
            index = end - offset - 1
            total = slots[index] + count
            slots[index] = total - modulus if total >= modulus else total
    return sum(slots) % modulus


if __name__ == "__main__":
    data = iter(map(int, sys.stdin.read().split()))
    size, extra, steps = next(data), next(data), next(data)
    edges = [(next(data) - 1, next(data) - 1) for _ in range(extra)]
    print(count_walks(size, steps, edges))
