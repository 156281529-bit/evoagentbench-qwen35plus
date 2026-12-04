"""DSU potentials. A root stores a team total; each nonroot stores a relative offset."""
import sys


def solve():
    tokens = iter(map(int, sys.stdin.buffer.read().split()))
    n = next(tokens)
    mod = 998244353
    inv = [0, 1] + [0] * (n - 1)
    for k in range(2, n + 1):
        inv[k] = -((mod // k) * inv[mod % k]) % mod
    parent = list(range(n + 1))
    size = [1] * (n + 1)
    d = [0] * (n + 1)

    def find(i):
        path = []
        while parent[i] != i:
            path.append(i)
            i = parent[i]
        offset = 0
        for node in reversed(path):
            offset = (offset + d[node]) % mod
            d[node] = offset
            parent[node] = i
        return i

    for _ in range(n - 1):
        a, b = find(next(tokens)), find(next(tokens))
        scale = inv[size[a] + size[b]]
        d[b] = (d[b] + size[b] * scale) % mod
        d[a] = (d[a] + size[a] * scale - d[b]) % mod
        parent[a] = b
        size[b] += size[a]
    import json
    history=[]
    for k in range(3):
        history.append([parent[3], d[3], d[parent[3]]])
        if k<2:
            find(3)
    print(json.dumps(history,separators=(',',':')))
    return
    result = []
    for node in range(1, n + 1):
        root = find(node)
        result.append(d[root] if root == node else (d[node] + d[root]) % mod)
    print(*result)


if __name__ == '__main__':
    solve()
