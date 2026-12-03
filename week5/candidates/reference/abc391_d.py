import sys


def removal_times(width, blocks):
    columns = [[] for _ in range(width)]
    for index, (column, height) in enumerate(blocks):
        columns[column - 1].append((height, index))
    full_layers = min(map(len, columns))
    layer_times = [0] * full_layers
    ranks = [0] * len(blocks)
    for column in columns:
        column.sort()
        for rank, (height, index) in enumerate(column):
            ranks[index] = rank
            if rank < full_layers:
                layer_times[rank] = max(layer_times[rank], height)
    return [layer_times[rank] if rank < full_layers else None for rank in ranks]


def solve():
    tokens = iter(map(int, sys.stdin.buffer.read().split()))
    count, width = next(tokens), next(tokens)
    blocks = [(next(tokens), next(tokens)) for _ in range(count)]
    ends = removal_times(width, blocks)
    answers = []
    for _ in range(next(tokens)):
        time, block = next(tokens), next(tokens) - 1
        deleted_at = ends[block]
        answers.append("Yes" if deleted_at is None or time < deleted_at else "No")
    sys.stdout.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    solve()
