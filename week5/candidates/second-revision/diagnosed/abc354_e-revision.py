import sys
from functools import lru_cache

def solve():
    input_data = sys.stdin.read().split()
    
    if not input_data:
        return
    
    iterator = iter(input_data)
    N = int(next(iterator))
    
    A = []
    B = []
    
    for _ in range(N):
        A.append(int(next(iterator)))
        B.append(int(next(iterator)))
    
    # Precompute compatibility matrix to speed up inner loop
    # compatible[i][j] is True if card i and card j can be removed together
    compatible = [[False] * N for _ in range(N)]
    for i in range(N):
        for j in range(i + 1, N):
            if A[i] == A[j] or B[i] == B[j]:
                compatible[i][j] = True
                compatible[j][i] = True

    @lru_cache(maxsize=None)
    def can_win(mask):
        # Generate list of available indices from the mask
        available = []
        temp = mask
        idx = 0
        while temp > 0:
            if temp & 1:
                available.append(idx)
            temp >>= 1
            idx += 1
        
        if len(available) < 2:
            return False
        
        # Try all valid pairs
        n_avail = len(available)
        for i in range(n_avail):
            u = available[i]
            for j in range(i + 1, n_avail):
                v = available[j]
                
                if compatible[u][v]:
                    new_mask = mask ^ (1 << u) ^ (1 << v)
                    if not can_win(new_mask):
                        return True
        
        return False
    
    full_mask = (1 << N) - 1
    
    if can_win(full_mask):
        print("Takahashi")
    else:
        print("Aoki")

if __name__ == '__main__':
    solve()
