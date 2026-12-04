import sys
from collections import deque

def solve():
    input = sys.stdin.read
    data = input().split()
    
    iterator = iter(data)
    N1 = int(next(iterator))
    N2 = int(next(iterator))
    M = int(next(iterator))
    
    total_vertices = N1 + N2
    adj = [[] for _ in range(total_vertices + 1)]
    
    for _ in range(M):
        u = int(next(iterator))
        v = int(next(iterator))
        adj[u].append(v)
        adj[v].append(u)
    
    # BFS from vertex 1 to find distances within the first component (1..N1)
    dist1 = [-1] * (total_vertices + 1)
    queue = deque([1])
    dist1[1] = 0
    
    while queue:
        u = queue.popleft()
        for v in adj[u]:
            if dist1[v] == -1:
                dist1[v] = dist1[u] + 1
                queue.append(v)
    
    # BFS from vertex (N1+N2) to find distances within the second component (N1+1..N1+N2)
    target = total_vertices
    dist2 = [-1] * (total_vertices + 1)
    queue = deque([target])
    dist2[target] = 0
    
    while queue:
        u = queue.popleft()
        for v in adj[u]:
            if dist2[v] == -1:
                dist2[v] = dist2[u] + 1
                queue.append(v)
    
    max_d = 0
    
    # We need to maximize d = dist1[u] + 1 + dist2[v]
    # where 1 <= u <= N1 and N1+1 <= v <= N1+N2
    # This is equivalent to finding max(dist1[u]) for u in [1, N1] 
    # and max(dist2[v]) for v in [N1+1, N1+N2]
    
    max_dist1 = 0
    for u in range(1, N1 + 1):
        if dist1[u] != -1:
            if dist1[u] > max_dist1:
                max_dist1 = dist1[u]
    
    max_dist2 = 0
    for v in range(N1 + 1, total_vertices + 1):
        if dist2[v] != -1:
            if dist2[v] > max_dist2:
                max_dist2 = dist2[v]
    
    max_d = max_dist1 + 1 + max_dist2
    print(max_d)

if __name__ == '__main__':
    solve()
