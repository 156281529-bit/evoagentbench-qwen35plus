import sys

# Set recursion depth just in case, though we will use an iterative approach or manage it carefully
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

    # We need to process matches. The problem gives them in order 1 to N-1.
    # However, the probability of a team winning depends on its current size.
    # The structure of merges forms a tree (or forest that becomes a tree).
    # Since each match combines two teams into one, and we start with N teams and have N-1 matches,
    # eventually all players form one team.
    # The key observation for expected value:
    # Let E_i be the expected number of wins for player i.
    # When a match occurs between team A (size a) and team B (size b):
    # If A wins (prob a/(a+b)), every player in A gets +1 win count.
    # If B wins (prob b/(a+b)), every player in B gets +1 win count.
    # The expected additional wins for a player in A is: (a/(a+b)) * 1 + (b/(a+b)) * 0 = a/(a+b).
    # The expected additional wins for a player in B is: (a/(a+b)) * 0 + (b/(a+b)) * 1 = b/(a+b).
    # Notice that for ANY player in the union of A and B, the expected increase is:
    # If in A: a/(a+b)
    # If in B: b/(a+b)
    # This looks dependent on which team they are in.
    
    # Let's re-evaluate.
    # Consider the contribution of each match to the total expected wins of a specific player p.
    # Player p participates in a match only if their current team is one of the two competing teams.
    # Suppose at step k, team T1 (containing p) plays against T2.
    # Size of T1 is s1, size of T2 is s2.
    # Prob(T1 wins) = s1 / (s1 + s2).
    # If T1 wins, p gets 1 win. If T2 wins, p gets 0 wins.
    # Expected gain for p in this match = s1 / (s1 + s2).
    
    # Wait, the sample explanation says:
    # Match 1: {1} vs {2}. P(1 wins) = 1/2. E[win for 1] += 1/2. E[win for 2] += 1/2?
    # No. If 2 wins, 2 gets 1 win. If 1 wins, 2 gets 0.
    # So E[win for 2] in match 1 = P(2 wins) * 1 = 1/2.
    # Correct.
    # Match 3: {5} vs {3,4}. Sizes 1 and 2.
    # P({5} wins) = 1/3. P({3,4} wins) = 2/3.
    # For player 5: Exp = 1/3.
    # For player 3: Exp = 2/3.
    # For player 4: Exp = 2/3.
    
    # So for a match between team A (size a) and team B (size b):
    # Every player in A gains expected value a/(a+b).
    # Every player in B gains expected value b/(a+b).
    
    # We need to sum these up for each player over all matches where their team participates.
    # Since N is up to 2*10^5, we cannot simulate by updating every player in the team (O(N^2)).
    # We need a data structure to handle range updates or tree updates.
    # The merging process defines a tree structure. Each match creates a new node representing the merged team.
    # The leaves are the initial players.
    # Actually, we can view this as:
    # We have a set of disjoint sets (DSU). Each set has a current "expected value accumulator" for its members?
    # No, the term added depends on the size of the opponent relative to the total.
    # Term for player in A: a / (a+b).
    # Term for player in B: b / (a+b).
    # Note that a/(a+b) = 1 - b/(a+b).
    
    # Let's maintain the total expected value for each player.
    # We can use a DSU to track teams. Each component in DSU will represent a team.
    # We also need to know the size of each team.
    # When merging A and B:
    # For all u in A: ans[u] += size[A] / (size[A] + size[B])
    # For all u in B: ans[u] += size[B] / (size[A] + size[B])
    # This is still slow if we iterate.
    
    # Optimization:
    # Instead of adding to each element, we can maintain a lazy value for the whole component?
    # But components merge. If we add X to all elements in A, and later A merges with C,
    # the future additions to the new combined team should apply to original A members too.
    # This suggests we can store an additive tag per component.
    # Let `add[tag[root]]` be the value added to all members of the component rooted at `root` since some point?
    # Actually, standard DSU with path compression doesn't easily support "add value to all nodes in set".
    # However, we can use a technique where each node stores `val[node]`, and the actual answer for a node is
    # `val[node] + global_add[find(node)]`.
    # When we merge A and B into new root R:
    # We want to add `inc_A` to all nodes in A, and `inc_B` to all nodes in B.
    # If we maintain `global_add[root]` such that answer(u) = local_val[u] + global_add[find(u)],
    # then to add `inc_A` to all u in A:
    # We can just do `global_add[root_A] += inc_A`.
    # Similarly `global_add[root_B] += inc_B`.
    # Then we merge A and B. Say we make B the parent of A (or vice versa).
    # If we make B the new root:
    # The nodes in A now have find(u) = B.
    # Their answer should be `local_val[u] + global_add[B]`.
    # Previously it was `local_val[u] + global_add[A]`.
    # We added `inc_A` to `global_add[A]`.
    # Now we need the effective value to include that `inc_A`.
    # But `global_add[B]` is for nodes originally in B (plus any new additions to the merged team).
    # The nodes from A need to see `old_global_add[A] + inc_A` effectively.
    # But after linking A to B, `find(u)` returns B. So they will read `global_add[B]`.
    # We need to adjust `local_val[u]` for all u in A? No, that's O(size).
    # Instead, we can adjust the `global_add` of the child root relative to the parent?
    # Standard trick: Maintain `diff[root]` = `global_add[root] - global_add[parent[root]]`.
    # Then `total_add(u) = sum(diff[v])` for v on path from u to root.
    # With path compression, we can update `diff` easily.
    # Let's refine this.
    
    # Structure:
    # parent[i]: parent of i in DSU tree.
    # diff[i]: The value that needs to be added to the subtree of i (relative to parent's accumulated value)?
    # Actually, let's define `acc[i]` as the total value added to the component rooted at i specifically for this component's lifetime?
    # Better definition:
    # Let `base[u]` be a value stored at node u.
    # Let `G[r]` be a value associated with the root r of the component.
    # Answer for u = `base[u] + G[find(u)]`.
    # Operation: Add v to all elements in component with root r.
    # -> `G[r] += v`.
    # Operation: Merge roots ra and rb. New root is rb.
    # We have added `v_a` to `G[ra]` and `v_b` to `G[rb]` for this step.
    # Now ra becomes child of rb.
    # For u in ra's tree: find(u) becomes rb.
    # Old answer: `base[u] + G[ra]`.
    # New answer required: `base[u] + G[ra]` (since the addition was already done to G[ra] before merge? 
    # Wait, the addition happens *at the moment of match*.
    # Sequence:
    # 1. Identify roots ra, rb.
    # 2. Calculate inc_a = size[ra] / (size[ra]+size[rb]), inc_b = ...
    # 3. Update G[ra] += inc_a, G[rb] += inc_b.
    # 4. Merge ra into rb (parent[ra] = rb).
    # Now for u in ra, find(u) = rb.
    # Current formula gives: `base[u] + G[rb]`.
    # But we want `base[u] + (original_G[ra] + inc_a)`.
    # The `G[rb]` contains `original_G[rb] + inc_b`. It does NOT contain `inc_a`.
    # So we lost `inc_a` for nodes in ra if we just switch root.
    # To fix this, we need to preserve the value of `G[ra]` relative to `G[rb]`.
    # We can store an offset in `base[u]`? No, too many u.
    # We can store an offset in `ra`?
    # Let's change the definition.
    # Answer(u) = `base[u] + query(find(u))`, where `query(r)` sums up values along the path to the ultimate root?
    # No, DSU with path compression flattens the tree.
    # Let's use the standard "DSU with weights" or "DSU with potentials".
    # Let `val[i]` be the potential difference between i and parent[i].
    # Specifically, let `total_val[i]` be the sum of `val[x]` for x on path from i to root.
    # We want `Answer[u] = total_val[u]`.
    # Initially, `val[i] = 0` for all i. Roots have no parent.
    # When we add `x` to all nodes in component with root `r`:
    # We can't easily add to all nodes without iterating unless `r` is the only place storing it.
    # If we store the addition at the root `r` itself?
    # Suppose we maintain `extra[r]`. And `Answer[u] = base[u] + extra[find(u)]`.
    # Problem arises when merging.
    # Alternative approach:
    # The operations are:
    # 1. Add w to all nodes in set S.
    # 2. Union sets S1, S2.
    # This is exactly solvable by maintaining a value `tag[root]` and adjusting during union.
    # Let `ans[u]` be the answer. We don't store it directly.
    # We maintain `delta[root]`. The invariant is: for any u in component root r,
    # `current_total_add[u] = path_sum(u) + delta[r]`? No.
    
    # Let's go with this:
    # Each node i has a value `d[i]`.
    # The value contributed to node i from its component history is `sum(d[j])` for j in path from i to root.
    # Initially d[i] = 0.
    # When adding `w` to component with root `r`:
    # We simply do `d[r] += w`.
    # Because for any u in the component, the path to root goes through r (if r is root).
    # Wait, if r is root, path is u -> ... -> r. Sum includes d[r]. Correct.
    # Now Union(ra, rb). Suppose we attach ra to rb.
    # New root is rb.
    # For u in ra's subtree: path was u -> ... -> ra. Sum included d[ra].
    # New path: u -> ... -> ra -> rb. Sum includes d[ra] + d[rb].
    # But we don't want to add d[rb] to the existing sum for u.
    # The value `d[rb]` represents additions made to the component rb *after* or *during* the merge?
    # Actually, `d[r]` accumulates all additions performed when `r` was the root.
    # When we merge, we perform additions `inc_a` to ra and `inc_b` to rb.
    # So `d[ra] += inc_a`, `d[rb] += inc_b`.
    # Then we link ra -> rb.
    # Now for u in ra, the path sum becomes `old_path_sum(u) + d[ra] (updated) + d[rb] (updated)`.
    # But `old_path_sum(u)` already included the old `d[ra]`.
    # The `d[ra]` we added `inc_a` to is correct.
    # But now `d[rb]` is also included. `d[rb]` contains `inc_b` plus previous history of rb.
    # Nodes in ra should NOT inherit the history of rb (previous additions to rb).
    # They should only share future additions.
    # So we need to cancel out the current `d[rb]` for the nodes coming from ra.
    # We can do this by setting `d[ra]` appropriately?
    # No, `d[ra]` is part of the path. We can't change `d[ra]` arbitrarily because it affects nodes in ra correctly for their own history.
    # We need to introduce a correction.
    # Let's redefine: `value(u) = sum(d[x] for x in path from u to root)`.
    # Before merge:
    #   u in Ra: value = S_u + d[ra] (where S_u is sum above ra? No, ra is root, so just sum to ra).
    #   Actually, if ra is root, path ends at ra. Sum includes d[ra].
    # After merge (ra -> rb):
    #   Path ends at rb. Sum = S_u + d[ra] + d[rb].
    # We want Value_new(u) = Value_old(u) + inc_a. (Since we added inc_a to Ra).
    # Wait, the operation is:
    # 1. Add inc_a to Ra. (d[ra] += inc_a)
    # 2. Add inc_b to Rb. (d[rb] += inc_b)
    # 3. Merge.
    # Desired for u in Ra: NewVal = OldVal_before_step1 + inc_a.
    # Note: OldVal_before_step1 = S_u + d[ra]_old.
    # After step 1: Val = S_u + d[ra]_old + inc_a.
    # After merge: Val = S_u + d[ra]_new + d[rb]_new.
    # Where d[ra]_new = d[ra]_old + inc_a.
    # d[rb]_new = d[rb]_old + inc_b.
    # So NewVal = S_u + d[ra]_old + inc_a + d[rb]_old + inc_b.
    # This is too much. We added d[rb]_old + inc_b incorrectly.
    # We need to subtract (d[rb]_old + inc_b) from the path for nodes in Ra.
    # We can do this by adjusting `d[ra]`.
    # Set `d[ra] = d[ra]_old + inc_a - (d[rb]_old + inc_b)`.
    # Then NewVal = S_u + (d[ra]_old + inc_a - d[rb]_new) + d[rb]_new = S_u + d[ra]_old + inc_a.
    # This works!
    # But wait, `d[ra]` is stored at node `ra`. When we do path compression later, we sum up.
    # The logic holds.
    # Algorithm:
    # Initialize parent[i] = i, d[i] = 0, size[i] = 1.
    # For each match (p, q):
    #   ra = find(p), rb = find(q).
    #   sz_a = size[ra], sz_b = size[rb].
    #   inv_sum = modular_inverse(sz_a + sz_b).
    #   inc_a = sz_a * inv_sum % MOD.
    #   inc_b = sz_b * inv_sum % MOD.
    #   # We want to add inc_a to component ra, inc_b to component rb.
    #   # Then merge.
    #   # To merge ra into rb:
    #   # Adjust d[ra] so that the path sum for ra's nodes doesn't include d[rb]'s current value.
    #   # Current d[ra] includes history of ra. We add inc_a.
    #   # We subtract (d[rb] + inc_b) to cancel the contribution of rb's path.
    #   # Wait, d[rb] currently holds the accumulated value for rb.
    #   # After merge, any node in ra will traverse ra -> rb.
    #   # Sum = (path to ra) + d[ra] + d[rb].
    #   # We want Sum = (path to ra) + old_d[ra] + inc_a.
    #   # So we set new_d[ra] such that: new_d[ra] + d[rb]_new = old_d[ra] + inc_a.
    #   # d[rb]_new = d[rb] + inc_b.
    #   # new_d[ra] = old_d[ra] + inc_a - (d[rb] + inc_b).
    #   # Then update parent[ra] = rb.
    #   # Update size[rb] += size[ra].
    #   # Note: d[ra] is updated in place.
    
    # One detail: find() with path compression.
    # Standard weighted DSU find:
    # def find(i):
    #   if parent[i] == i: return i
    #   root = find(parent[i])
    #   d[i] = (d[i] + d[parent[i]]) % MOD  # Accumulate parent's value
    #   parent[i] = root
    #   return root
    # This works if d[i] represents the difference between i and parent[i].
    # In our formulation, `value(u) = sum(d[x])` on path.
    # If we compress path u -> p -> root to u -> root.
    # Old sum: d[u] + d[p] + ...
    # New sum: d'[u] + ...
    # We need d'[u] = d[u] + d[p].
    # Yes, the standard accumulation works.
    
    # Steps recap:
    # 1. Parse N.
    # 2. Initialize DSU arrays: parent, d, size.
    # 3. Precompute modular inverses? Or compute on fly. N up to 2e5, sums up to N.
    #    We can precompute inverses for 1..N.
    # 4. Process matches.
    # 5. After all matches, for each i from 1 to N:
    #    find(i) to ensure path compression and final d[i] calculation.
    #    The answer for i is the total sum from i to root.
    #    Wait, after all merges, there is one root.
    #    The value for i is `sum(d[x])` from i to root.
    #    Our `find` function usually returns root and updates d[i] to be the sum from i to root?
    #    Let's verify the `find` implementation.
    #    If `d[i]` stores value relative to parent, then after `find`, `d[i]` should store value relative to root?
    #    Or `d[i]` accumulates the sum.
    #    Implementation:
    #      if parent[i] != i:
    #         orig_parent = parent[i]
    #         root = find(orig_parent)
    #         d[i] = (d[i] + d[orig_parent]) % MOD
    #         parent[i] = root
    #    Then `d[i]` becomes the sum of weights from i to root.
    #    So the answer is simply `d[i]` after calling `find(i)`.
    
    MOD = 998244353
    
    # Precompute inverses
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
        d[i] = (d[i] + d[parent[i]]) % MOD
        parent[i] = root
        return root
    
    # Read matches
    # There are N-1 lines
    for _ in range(N - 1):
        p = int(next(iterator))
        q = int(next(iterator))
        
        ra = find(p)
        rb = find(q)
        
        if ra == rb:
            continue # Should not happen based on constraints
        
        sa = sz[ra]
        sb = sz[rb]
        s_sum = sa + sb
        
        inv_sum = inv[s_sum]
        
        inc_a = sa * inv_sum % MOD
        inc_b = sb * inv_sum % MOD
        
        # We merge ra into rb.
        # Update d[ra] before linking.
        # Formula: new_d[ra] = old_d[ra] + inc_a - (d[rb] + inc_b)
        # Note: d[rb] here is the current accumulated value at root rb.
        # Since rb is a root, d[rb] represents the total added to component rb so far.
        # Wait, in our logic, d[root] is part of the sum.
        # Yes.
        
        val_rb_current = d[rb]
        
        # Calculate adjustment
        # We want: d[ra] (new) + d[rb] (new) = d[ra] (old) + inc_a
        # d[rb] (new) = d[rb] (old) + inc_b
        # => d[ra] (new) = d[ra] (old) + inc_a - d[rb] (new)
        
        term = (val_rb_current + inc_b) % MOD
        d[ra] = (d[ra] + inc_a - term) % MOD
        
        parent[ra] = rb
        sz[rb] += sa
        
    # Collect results
    result = []
    for i in range(1, N + 1):
        find(i) # Ensure path compression and final value update
        result.append(d[i] % MOD)
    
    print(*(result))

solve()
