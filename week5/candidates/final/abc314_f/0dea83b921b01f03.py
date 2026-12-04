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
        
        # Expected gain for players in team A: sa / (sa + sb)
        inc_a = sa * inv_sum % MOD
        # Expected gain for players in team B: sb / (sa + sb)
        inc_b = sb * inv_sum % MOD
        
        # We want to add inc_a to all nodes in component ra
        # We want to add inc_b to all nodes in component rb
        # Then we merge ra into rb.
        #
        # Strategy:
        # 1. Add inc_b to the root rb. This adds inc_b to everyone in rb.
        # 2. Set up ra such that when it is attached to rb, its nodes get inc_a added to their current total,
        #    but do NOT inherit the inc_b we just added to rb (nor any previous history of rb that they shouldn't see? 
        #    Actually, they should inherit the history of rb ONLY if they become part of rb. But here, the match happens,
        #    they get their specific win probability added, THEN they merge.
        #
        # Let's refine the logic with potentials.
        # Value(u) = sum(d[x]) for x in path from u to root.
        #
        # Current state:
        # Nodes in Ra have value V_u (relative to ra). Root ra has d[ra].
        # Nodes in Rb have value W_v (relative to rb). Root rb has d[rb].
        #
        # Step 1: Apply inc_b to Rb.
        # d[rb] += inc_b.
        # Now nodes in Rb have value W_v + inc_b. Correct.
        #
        # Step 2: Prepare Ra to be attached to rb.
        # We will set parent[ra] = rb.
        # After attachment, a node u in Ra will have path: u -> ... -> ra -> rb -> ...
        # New Value(u) = (path sum u->ra) + d[ra]_new + d[rb]_new + (path above rb)
        # We know (path sum u->ra) + d[ra]_old = Old_Value(u).
        # We want New_Value(u) = Old_Value(u) + inc_a.
        # Note: The term d[rb]_new includes the original d[rb] plus inc_b.
        # So: Old_Value(u) + inc_a = (Old_Value(u) - d[ra]_old) + d[ra]_new + d[rb]_new
        # => inc_a = -d[ra]_old + d[ra]_new + d[rb]_new
        # => d[ra]_new = d[ra]_old + inc_a - d[rb]_new
        #
        # This ensures that nodes in Ra get exactly inc_a added, and the connection to rb doesn't add extra unwanted values
        # because we offset d[ra] specifically to cancel out the inheritance of d[rb]_new beyond what is needed to reach the target.
        # Wait, if they merge, they are in the same team. Future matches will affect the whole team.
        # The "history" of rb (d[rb] before this step) represents wins from previous matches involving rb.
        # Nodes in Ra did NOT participate in those matches, so they should NOT have that history.
        # By setting d[ra]_new = d[ra]_old + inc_a - d[rb]_new, we ensure:
        # New_Value = (Path to ra) + (d[ra]_old + inc_a - d[rb]_new) + d[rb]_new
        #           = (Path to ra) + d[ra]_old + inc_a
        #           = Old_Value + inc_a.
        # The d[rb]_new terms cancel out perfectly. This means nodes from Ra do NOT inherit the cumulative sum of Rb.
        # This is correct because they are just joining now; they don't get credit for Rb's past wins.
        # And for future matches, the whole combined tree will share the same root (rb), so they will accumulate future wins together correctly.
        
        # Update rb first
        d[rb] = (d[rb] + inc_b) % MOD
        
        # Calculate required d[ra]
        # d[ra] = d[ra] + inc_a - d[rb]
        val_rb = d[rb]
        d[ra] = (d[ra] + inc_a - val_rb) % MOD
        
        # Union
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
