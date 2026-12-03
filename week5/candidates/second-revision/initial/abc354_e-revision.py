import sys
from functools import lru_cache

def solve():
    input = sys.stdin.read
    data = input().split()
    
    if not data:
        return
    
    N = int(data[0])
    A = []
    B = []
    
    idx = 1
    for i in range(N):
        A.append(int(data[idx]))
        B.append(int(data[idx+1]))
        idx += 2
    
    # Precompute valid moves for each state represented by a bitmask
    # Since N <= 18, we can use recursion with memoization on the bitmask.
    # However, generating moves on the fly might be faster than precomputing all.
    # Let's define a recursive function that returns True if the current player can win.
    
    @lru_cache(maxsize=None)
    def can_win(mask):
        # Count set bits to know how many cards are left
        # If no moves are possible, current player loses (returns False)
        
        # Generate list of available indices
        available = [i for i in range(N) if (mask >> i) & 1]
        
        if len(available) < 2:
            return False
        
        # Try all pairs
        n_avail = len(available)
        for i in range(n_avail):
            for j in range(i + 1, n_avail):
                u = available[i]
                v = available[j]
                
                # Check condition: same front or same back
                if A[u] == A[v] or B[u] == B[v]:
                    # Make move: remove u and v
                    new_mask = mask ^ (1 << u) ^ (1 << v)
                    
                    # If the opponent cannot win from the new state, then current player wins
                    if not can_win(new_mask):
                        return True
        
        # If no winning move found
        return False
    
    full_mask = (1 << N) - 1
    
    if can_win(full_mask):
        print("Takahashi")
    else:
        print("Aoki")

if __name__ == '__main__':
    solve()
