import sys
from collections import defaultdict
import heapq

def solve():
    input = sys.stdin.read
    data = input().split()
    
    iterator = iter(data)
    try:
        N = int(next(iterator))
        M = int(next(iterator))
    except StopIteration:
        return
    
    edges = defaultdict(list)
    
    for _ in range(M):
        l = int(next(iterator))
        d = int(next(iterator))
        k = int(next(iterator))
        c = int(next(iterator))
        A = int(next(iterator))
        B = int(next(iterator))
        edges[B].append((A, l, d, k, c))
        
    INF = 10**30
    best = [-1] * (N + 1)
    best[N] = INF
    
    pq = [(-INF, N)]
    
    while pq:
        neg_t, v = heapq.heappop(pq)
        t = -neg_t
        
        if t < best[v]:
            continue
        
        for (u, l, d, k, c) in edges[v]:
            limit = t - c
            if limit < l:
                continue
            
            max_j = (limit - l) // d
            if max_j >= k:
                max_j = k - 1
            
            dep = l + max_j * d
            
            if dep > best[u]:
                best[u] = dep
                heapq.heappush(pq, (-dep, u))
                
    results = []
    for i in range(1, N):
        if best[i] == -1:
            results.append("Unreachable")
        else:
            results.append(str(best[i]))
            
    print("\n".join(results))

if __name__ == '__main__':
    solve()
