import sys

# Increase recursion depth for deep DSU trees if necessary
sys.setrecursionlimit(300000)

def solve():
    # Read all input from stdin
    input_data = sys.stdin.read().split()
    
    if not input_data:
        return

    iterator = iter(input_data)
    
    try:
        N = int(next(iterator))
    except StopIteration:
        return

    MOD = 998244353
    
    # Precompute modular inverses for 1 to N
    max_val = N + 5
    inv = [1] * max_val
    for i in range(2, max_val):
        inv[i] = (MOD - (MOD // i) * inv[MOD % i] % MOD) % MOD
    
    parent = list(range(N + 1))
    d = [0] * (N + 1)
    sz = [1] * (N + 1)
    
    def find(i):
        if parent[i] == i:
            return i
        root = find(parent[i])
        # Accumulate the value from the parent ONLY ONCE during the compression step.
        # Since we recurse first, parent[i] is now pointing directly to root (or an intermediate that points to root),
        # but d[parent[i]] in the array still holds the delta between old_parent and root?
        # No, standard weighted DSU logic:
        # When find(parent[i]) returns, parent[parent[i]] is set to root, and d[parent[i]] is updated to be the sum from old_parent to root.
        # So we just add d[parent[i]] (which is now the path sum from old parent to root) to d[i].
        # Then set parent[i] = root.
        
        # Correction: The standard implementation is:
        # root = find(parent[i])
        # d[i] = (d[i] + d[parent[i]]) % MOD
        # parent[i] = root
        # This works because after the recursive call, d[parent[i]] contains the sum of weights from the original parent of i up to the root.
        # d[i] originally contains the weight from i to its original parent.
        # So adding them gives the total weight from i to root.
        
        p = parent[i]
        root = find(p)
        d[i] = (d[i] + d[p]) % MOD
        parent[i] = root
        return root
    
    # Process N-1 matches
    for _ in range(N - 1):
        p = int(next(iterator))
        q = int(next(iterator))
        
        ra = find(p)
        rb = find(q)
        
        if ra == rb:
            continue
        
        sa = sz[ra]
        sb = sz[rb]
        s_sum = sa + sb
        
        inv_sum = inv[s_sum]
        
        # Expected gain for players in team A: sa / (sa + sb)
        inc_a = sa * inv_sum % MOD
        # Expected gain for players in team B: sb / (sa + sb)
        inc_b = sb * inv_sum % MOD
        
        # Update rb first: add inc_b to the root rb.
        # This adds inc_b to everyone in rb immediately (via path compression later or logical inclusion).
        d[rb] = (d[rb] + inc_b) % MOD
        
        # Prepare Ra to be attached to rb.
        # We want nodes in Ra to gain inc_a, but NOT inherit the current cumulative sum of rb (which includes past wins of rb).
        # Current d[rb] includes the new inc_b and all previous history.
        # Formula derived: d[ra]_new = d[ra]_old + inc_a - d[rb]_current
        val_rb = d[rb]
        d[ra] = (d[ra] + inc_a - val_rb) % MOD
        
        # Union: attach ra to rb
        parent[ra] = rb
        sz[rb] += sa
        
    # Collect results
    import json
    history=[]
    for k in range(3):
        history.append([parent[3], d[3], d[parent[3]]])
        if k<2:
            find(3)
    print(json.dumps(history,separators=(',',':')))
    return
    result = []
    for i in range(1, N + 1):
        find(i) # Ensure path compression and final value accumulation
        result.append(d[i] % MOD)
    
    print(*(result))

if __name__ == '__main__':
    solve()
