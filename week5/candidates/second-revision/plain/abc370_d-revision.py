import sys

# Increase recursion depth to handle deep DSU paths if necessary
sys.setrecursionlimit(10**6)

def solve():
    # Read all input from stdin efficiently
    input_data = sys.stdin.read().split()
    if not input_data:
        return
    
    iterator = iter(input_data)
    
    try:
        H = int(next(iterator))
        W = int(next(iterator))
        Q = int(next(iterator))
    except StopIteration:
        return

    queries = []
    for _ in range(Q):
        r = int(next(iterator))
        c = int(next(iterator))
        queries.append((r, c))

    total_walls = H * W
    destroyed_count = 0

    # Track destroyed cells
    destroyed = set()
    
    # DSU Class with min/max tracking for contiguous segments
    class DSU:
        def __init__(self, n):
            # We use 1-based indexing for logic, so size is n + 2 to handle boundaries easily if needed
            # But strictly we need indices 1 to n.
            self.parent = list(range(n + 2))
            self.min_val = list(range(n + 2))
            self.max_val = list(range(n + 2))
        
        def find(self, x):
            if self.parent[x] != x:
                self.parent[x] = self.find(self.parent[x])
            return self.parent[x]
        
        def union(self, x, y):
            rx = self.find(x)
            ry = self.find(y)
            if rx == ry:
                return
            
            new_min = min(self.min_val[rx], self.min_val[ry])
            new_max = max(self.max_val[rx], self.max_val[ry])
            
            # Union by index value to be deterministic (or could use rank/size)
            if rx < ry:
                self.parent[ry] = rx
                self.min_val[rx] = new_min
                self.max_val[rx] = new_max
            else:
                self.parent[rx] = ry
                self.min_val[ry] = new_min
                self.max_val[ry] = new_max

    # Initialize DSUs for each row (managing columns) and each column (managing rows)
    # row_dsus[r] manages the columns in row r
    row_dsus = [None] * (H + 1)
    for r in range(1, H + 1):
        row_dsus[r] = DSU(W)
        
    # col_dsus[c] manages the rows in column c
    col_dsus = [None] * (W + 1)
    for c in range(1, W + 1):
        col_dsus[c] = DSU(H)

    for r_q, c_q in queries:
        if (r_q, c_q) not in destroyed:
            # Case 1: Wall exists at (r_q, c_q) -> Destroy it
            destroyed.add((r_q, c_q))
            destroyed_count += 1
            
            # Update Row DSU for r_q
            dsu_r = row_dsus[r_q]
            if c_q > 1 and (r_q, c_q - 1) in destroyed:
                dsu_r.union(c_q - 1, c_q)
            if c_q < W and (r_q, c_q + 1) in destroyed:
                dsu_r.union(c_q, c_q + 1)
                
            # Update Col DSU for c_q
            dsu_c = col_dsus[c_q]
            if r_q > 1 and (r_q - 1, c_q) in destroyed:
                dsu_c.union(r_q - 1, r_q)
            if r_q < H and (r_q + 1, c_q) in destroyed:
                dsu_c.union(r_q, r_q + 1)
                
        else:
            # Case 2: No wall at (r_q, c_q) -> Destroy nearest walls in 4 directions
            targets = set()
            
            # Up: In column c_q, find the segment containing r_q. Nearest wall is min_val - 1
            dsu_c_up = col_dsus[c_q]
            root_up = dsu_c_up.find(r_q)
            min_r = dsu_c_up.min_val[root_up]
            if min_r > 1:
                target_r = min_r - 1
                if (target_r, c_q) not in destroyed:
                    targets.add((target_r, c_q))
            
            # Down: Nearest wall is max_val + 1
            max_r = dsu_c_up.max_val[root_up]
            if max_r < H:
                target_r = max_r + 1
                if (target_r, c_q) not in destroyed:
                    targets.add((target_r, c_q))
            
            # Left: In row r_q, find segment containing c_q. Nearest wall is min_val - 1
            dsu_r_left = row_dsus[r_q]
            root_left = dsu_r_left.find(c_q)
            min_c = dsu_r_left.min_val[root_left]
            if min_c > 1:
                target_c = min_c - 1
                if (r_q, target_c) not in destroyed:
                    targets.add((r_q, target_c))
            
            # Right: Nearest wall is max_val + 1
            max_c = dsu_r_left.max_val[root_left]
            if max_c < W:
                target_c = max_c + 1
                if (r_q, target_c) not in destroyed:
                    targets.add((r_q, target_c))
            
            # Process all unique targets
            for tr, tc in targets:
                if (tr, tc) not in destroyed:
                    destroyed.add((tr, tc))
                    destroyed_count += 1
                    
                    # Update Row DSU for row tr
                    dsu_r_new = row_dsus[tr]
                    if tc > 1 and (tr, tc - 1) in destroyed:
                        dsu_r_new.union(tc - 1, tc)
                    if tc < W and (tr, tc + 1) in destroyed:
                        dsu_r_new.union(tc, tc + 1)
                    
                    # Update Col DSU for column tc
                    dsu_c_new = col_dsus[tc]
                    if tr > 1 and (tr - 1, tc) in destroyed:
                        dsu_c_new.union(tr - 1, tr)
                    if tr < H and (tr + 1, tc) in destroyed:
                        dsu_c_new.union(tr, tr + 1)

    print(total_walls - destroyed_count)

if __name__ == '__main__':
    solve()
