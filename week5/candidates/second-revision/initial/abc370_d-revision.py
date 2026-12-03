import sys

# Increase recursion depth just in case, though we will use iterative approaches or DSU which are safe.
sys.setrecursionlimit(10**6)

def solve():
    # Read all input from stdin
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

    # Total initial walls
    total_walls = H * W
    destroyed_count = 0

    # We need to efficiently find the nearest wall in four directions.
    # Since walls are only destroyed, the "nearest wall" moves further away.
    # We can use Disjoint Set Union (DSU) to manage contiguous segments of destroyed cells.
    
    # For rows: For each row r, we maintain a DSU over columns 1..W.
    # If a cell (r, c) is destroyed, we union it with its left and right neighbors if they are also destroyed.
    # The representative of a set of destroyed cells can help us find the boundaries.
    # However, standard DSU gives the set, but we need the nearest *existing* wall outside the set.
    # A common trick: Maintain for each set in DSU the minimum and maximum index of the destroyed segment.
    # Then the nearest wall to the left is min_index - 1, and to the right is max_index + 1.
    
    # Similarly for columns: For each column c, maintain a DSU over rows 1..H.

    # Let's define DSU structures.
    # row_dsu[r] will manage the columns in row r.
    # col_dsu[c] will manage the rows in column c.
    
    # We need arrays for parent, min_bound, max_bound.
    # Since H*W <= 400,000, we can't create a full 2D array of DSU objects if H and W are both large (e.g., 2000x2000 is fine, but logic must be efficient).
    # Actually, sum of W over all rows is H*W. Sum of H over all cols is H*W.
    # So we can initialize DSU structures for each row and each column.
    
    # Row DSU: key is (r, c). But to save memory and time, we can have a list of DSUs per row.
    # row_dsus[r] = DSU structure for row r covering columns 1..W
    # col_dsus[c] = DSU structure for column c covering rows 1..H
    
    # To avoid overhead of many small objects, we can flatten or use dictionaries? 
    # Given constraints H*W <= 4e5, creating lists of size W for each row is exactly O(H*W) memory, which is acceptable.
    
    # Implementation of DSU with min/max tracking
    class DSU:
        def __init__(self, n):
            # n elements, 1-indexed logically, we'll use 0..n-1 internally or 1..n with padding
            # Let's use 1..n mapping to match problem statement easily, array size n+2 for boundaries
            self.parent = list(range(n + 2))
            self.min_val = list(range(n + 2))
            self.max_val = list(range(n + 2))
            # Active status: is this cell destroyed? Initially no.
            # But DSU structure is always there. We only union when a cell is destroyed.
            # Actually, we only care about sets of destroyed cells.
            # Initially, no cells are destroyed, so no unions happen.
            # When (r, c) is destroyed, we mark it and union with c-1 and c+1 if they are destroyed.
            # How do we know if neighbor is destroyed? We need a separate grid or set.
            
        def find(self, x):
            if self.parent[x] != x:
                self.parent[x] = self.find(self.parent[x])
            return self.parent[x]
        
        def union(self, x, y):
            rx = self.find(x)
            ry = self.find(y)
            if rx == ry:
                return
            # Merge smaller into larger or arbitrary
            # Update min and max
            new_min = min(self.min_val[rx], self.min_val[ry])
            new_max = max(self.max_val[rx], self.max_val[ry])
            
            if rx < ry: # arbitrary rule
                self.parent[ry] = rx
                self.min_val[rx] = new_min
                self.max_val[rx] = new_max
            else:
                self.parent[rx] = ry
                self.min_val[ry] = new_min
                self.max_val[ry] = new_max

    # However, initializing H DSUs of size W and W DSUs of size H might be heavy if done naively in Python?
    # Total elements = H*W + H*W = 8e5 integers per array (parent, min, max). 
    # 3 arrays * 8e5 * 4 bytes ~ 10MB. Very safe.
    # Time to initialize: O(H*W). Safe.

    # Let's create the structures.
    # row_dsus[r] handles columns 1..W. Indexing 1..W.
    # We need to know if a specific cell is destroyed to decide whether to union.
    # Let's keep a boolean grid or set. Since H*W <= 4e5, a 1D array mapped from (r,c) is good.
    # Or a set of tuples. Set lookup is O(1) avg.
    
    destroyed = set()
    
    # Pre-initialize DSUs
    # row_dsus[r] for r in 1..H
    row_dsus = [None] * (H + 1)
    for r in range(1, H + 1):
        row_dsus[r] = DSU(W)
        
    # col_dsus[c] for c in 1..W
    col_dsus = [None] * (W + 1)
    for c in range(1, W + 1):
        col_dsus[c] = DSU(H)

    for r_q, c_q in queries:
        if (r_q, c_q) not in destroyed:
            # Case 1: Wall exists at (r_q, c_q)
            # Destroy it
            destroyed.add((r_q, c_q))
            destroyed_count += 1
            
            # Update Row DSU for r_q
            dsu_r = row_dsus[r_q]
            # Union with left if destroyed
            if c_q > 1 and (r_q, c_q - 1) in destroyed:
                dsu_r.union(c_q - 1, c_q)
            # Union with right if destroyed
            if c_q < W and (r_q, c_q + 1) in destroyed:
                dsu_r.union(c_q, c_q + 1)
                
            # Update Col DSU for c_q
            dsu_c = col_dsus[c_q]
            # Union with up if destroyed
            if r_q > 1 and (r_q - 1, c_q) in destroyed:
                dsu_c.union(r_q - 1, r_q)
            # Union with down if destroyed
            if r_q < H and (r_q + 1, c_q) in destroyed:
                dsu_c.union(r_q, r_q + 1)
                
        else:
            # Case 2: No wall at (r_q, c_q). Destroy nearest walls in 4 directions.
            # Directions: Up, Down, Left, Right
            
            targets = set()
            
            # Up: Look in column c_q, find segment containing r_q (which is destroyed), get min.
            # The nearest wall above is min_val - 1.
            dsu_c_up = col_dsus[c_q]
            root_up = dsu_c_up.find(r_q)
            min_r = dsu_c_up.min_val[root_up]
            if min_r > 1:
                target_r = min_r - 1
                if (target_r, c_q) not in destroyed:
                    targets.add((target_r, c_q))
            
            # Down: max_val + 1
            max_r = dsu_c_up.max_val[root_up]
            if max_r < H:
                target_r = max_r + 1
                if (target_r, c_q) not in destroyed:
                    targets.add((target_r, c_q))
            
            # Left: Look in row r_q
            dsu_r_left = row_dsus[r_q]
            root_left = dsu_r_left.find(c_q)
            min_c = dsu_r_left.min_val[root_left]
            if min_c > 1:
                target_c = min_c - 1
                if (r_q, target_c) not in destroyed:
                    targets.add((r_q, target_c))
            
            # Right: max_val + 1
            max_c = dsu_r_left.max_val[root_left]
            if max_c < W:
                target_c = max_c + 1
                if (r_q, target_c) not in destroyed:
                    targets.add((r_q, target_c))
            
            # Destroy all targets
            for tr, tc in targets:
                if (tr, tc) not in destroyed:
                    destroyed.add((tr, tc))
                    destroyed_count += 1
                    
                    # Update DSUs for the newly destroyed cell (tr, tc)
                    # Row tr
                    dsu_r_new = row_dsus[tr]
                    if tc > 1 and (tr, tc - 1) in destroyed:
                        dsu_r_new.union(tc - 1, tc)
                    if tc < W and (tr, tc + 1) in destroyed:
                        dsu_r_new.union(tc, tc + 1)
                    
                    # Col tc
                    dsu_c_new = col_dsus[tc]
                    if tr > 1 and (tr - 1, tc) in destroyed:
                        dsu_c_new.union(tr - 1, tr)
                    if tr < H and (tr + 1, tc) in destroyed:
                        dsu_c_new.union(tr, tr + 1)

    print(total_walls - destroyed_count)

if __name__ == '__main__':
    solve()
