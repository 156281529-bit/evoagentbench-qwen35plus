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
    # Since max team size is N, we need inverses up to N.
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
        # Accumulate the value from the parent
        d[i] = (d[i] + d[parent[i]]) % MOD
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
        
        # Expected gain for players in team A (first team): sa / (sa + sb)
        inc_a = sa * inv_sum % MOD
        # Expected gain for players in team B (second team): sb / (sa + sb)
        inc_b = sb * inv_sum % MOD
        
        # We will merge ra into rb.
        # Before merging, we conceptually add inc_a to all nodes in ra's component
        # and inc_b to all nodes in rb's component.
        # In our DSU structure with potential differences:
        # The value of a node u is sum(d[x]) along the path to the root.
        # Adding X to a component with root R is done by d[R] += X.
        #
        # So we update:
        # d[ra] += inc_a
        # d[rb] += inc_b
        #
        # Then we link ra -> rb.
        # After linking, for any node u in ra's original tree:
        # Path becomes u -> ... -> ra -> rb.
        # New Value = (old path sum to ra) + d[ra]_new + d[rb]_new.
        # We want New Value = (old path sum to ra) + d[ra]_old + inc_a.
        # (Because nodes in ra should only get the inc_a bonus, not inherit rb's history or inc_b).
        #
        # Let d[ra]_new be the value we set at ra before linking.
        # Let d[rb]_new = d[rb]_old + inc_b.
        # Equation: d[ra]_new + d[rb]_new = d[ra]_old + inc_a
        # => d[ra]_new = d[ra]_old + inc_a - d[rb]_new
        # => d[ra]_new = d[ra]_old + inc_a - (d[rb]_old + inc_b)
        
        current_d_rb = d[rb]
        term = (current_d_rb + inc_b) % MOD
        
        d[ra] = (d[ra] + inc_a - term) % MOD
        
        # Perform union
        parent[ra] = rb
        sz[rb] += sa
        
    # Collect results
    result = []
    for i in range(1, N + 1):
        find(i) # Ensure path compression and final value accumulation
        result.append(d[i] % MOD)
    
    print(*(result))

if __name__ == '__main__':
    solve()
