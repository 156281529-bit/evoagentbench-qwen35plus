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
    
    @lru_cache(maxsize=None)
    def can_win(mask):
        available = [i for i in range(N) if (mask >> i) & 1]
        
        if len(available) < 2:
            return False
        
        n_avail = len(available)
        for i in range(n_avail):
            for j in range(i + 1, n_avail):
                u = available[i]
                v = available[j]
                
                if A[u] == A[v] or B[u] == B[v]:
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
