import sys

def solve():
    input = sys.stdin.read
    data = input().split()
    
    if not data:
        return
    
    iterator = iter(data)
    N = int(next(iterator))
    M = int(next(iterator))
    
    A = [int(next(iterator)) for _ in range(N)]
    B = [int(next(iterator)) for _ in range(N)]
    
    # If M == 2, the only good sequences are alternating 0,1,0,1... or 1,0,1,0...
    # Since A and B are given as good sequences, they must be one of these two patterns.
    # If the pattern of A is different from B, it's impossible because we can't swap values without breaking adjacency.
    # Actually, with M=2, any change to an element makes it equal to its neighbor (since neighbors are different).
    # So no moves are possible at all unless A == B initially.
    if M == 2:
        if A == B:
            print(0)
        else:
            print(-1)
        return

    # For M >= 3, we can always move.
    # We need to determine the "direction" of movement for each element.
    # Let d_i be the net number of +1 operations minus -1 operations for index i.
    # Then B_i = (A_i + d_i) % M.
    # The cost is sum(|d_i|) but we can choose d_i such that it satisfies the congruence.
    # However, the constraint is that at every step, adjacent elements must be different.
    # This implies we cannot pass through a state where A_i == A_{i+1}.
    #
    # Key insight:
    # Consider the difference between adjacent elements.
    # Let D_i = (A_{i+1} - A_i) % M. Since A is good, D_i != 0.
    # Similarly, let E_i = (B_{i+1} - B_i) % M. E_i != 0.
    #
    # When we increment A_i, D_{i-1} increases by 1 (mod M) and D_i decreases by 1 (mod M).
    # When we decrement A_i, D_{i-1} decreases by 1 and D_i increases by 1.
    #
    # Actually, a simpler approach exists for this specific problem type on cycles/modular arithmetic with adjacency constraints.
    # We can model the total displacement.
    # Let x_i be the integer displacement for A_i to reach B_i.
    # B_i = (A_i + x_i) mod M.
    # We want to minimize sum(|x_i|).
    # But x_i is not unique; x_i can be k*M + base_diff.
    #
    # Constraint propagation:
    # If we move A_i, we must ensure A_i != A_{i-1} and A_i != A_{i+1}.
    # With M >= 3, we can always "squeeze" past if we coordinate moves?
    # Actually, the known solution for this problem (ARC182 D) relies on the parity of the number of times we wrap around.
    #
    # Let's define the minimal non-negative distance forward: fwd[i] = (B[i] - A[i]) % M
    # And backward: bwd[i] = (A[i] - B[i]) % M
    # Cost if we go forward: fwd[i], if backward: bwd[i].
    # But we might need to wrap around multiple times? No, usually minimal is within one wrap.
    # However, the constraint is about intermediate states.
    #
    # Critical observation from similar problems:
    # The relative order or the "winding number" matters.
    # Let's consider the sequence of differences.
    # Actually, let's look at the constraints on the *total* shift.
    # Suppose we decide for each i whether to go "clockwise" (positive) or "counter-clockwise" (negative).
    # Let s_i be +1 if we choose the clockwise path (distance d_cw = (B-A)%M), and -1 if counter-clockwise (distance d_ccw = -(A-B)%M).
    # Wait, the distances are fixed magnitudes, but the sign determines the path.
    # Let val_cw = (B[i] - A[i]) % M
    # Let val_ccw = val_cw - M  (which is negative)
    # We choose x_i to be either val_cw or val_ccw?
    # Not necessarily. We could go val_cw + M, etc. But that would be suboptimal unless forced.
    # Given the constraints and typical CP logic, we likely only consider the two shortest paths: direct forward or direct backward.
    #
    # The condition for validity is related to the adjacent elements not colliding.
    # If we move A_i and A_{i+1} in ways that make them meet, it's bad.
    # Specifically, if A_i moves towards A_{i+1} and A_{i+1} moves towards A_i, they might collide.
    #
    # Let's reframe:
    # We assign a direction d_i ∈ {+1, -1} for each i.
    # If d_i = +1, we move A_i forward by (B_i - A_i) % M steps.
    # If d_i = -1, we move A_i backward by (A_i - B_i) % M steps.
    # Let cost_i(+1) = (B_i - A_i) % M
    # Let cost_i(-1) = (A_i - B_i) % M  (which is M - cost_i(+1) if not 0)
    #
    # Is it always possible to execute the moves if we pick directions?
    # With M >= 3, if adjacent elements move in the same direction, they maintain their relative distance mod M?
    # No, if A_i moves +1 and A_{i+1} moves +1, the difference (A_{i+1} - A_i) remains constant.
    # If they move in opposite directions, the difference changes by 2 or -2.
    # The danger is when the difference becomes 0 mod M.
    # Initial diff D = (A_{i+1} - A_i) % M != 0.
    # Final diff E = (B_{i+1} - B_i) % M != 0.
    # If we move A_i by x_i and A_{i+1} by x_{i+1}, the change in difference is x_{i+1} - x_i.
    # We need to ensure that during the process, the difference never hits 0 mod M.
    # Since we move one step at a time, the difference changes by ±1 or 0 at each global step (depending on which index we pick).
    # Actually, we pick one index and move it. So diff changes by ±1.
    # We must avoid 0.
    # This looks like we cannot cross the "barrier" of 0.
    # The difference starts at D and ends at E.
    # If we view the difference on the circle of size M, we have two arcs from D to E: one passing through 0, one not.
    # We must take the arc that does NOT pass through 0.
    # The length of the arc not passing through 0 is determined by the directions chosen for i and i+1.
    #
    # Let's formalize:
    # Let x_i be the signed displacement.
    # Change in diff between i and i+1 is x_{i+1} - x_i.
    # The set of values taken by (current_diff) must not include 0 mod M.
    # Since we move discretely, if we go from D to E without hitting 0, the net change (E - D) mod M must correspond to the short way around avoiding 0?
    # Actually, the path of the difference value is continuous in steps of 1.
    # If D and E are such that the shortest path on the circle between them passes through 0, then we MUST take the long way?
    # Or rather, the choice of x_i and x_{i+1} dictates the net change.
    # Net change = x_{i+1} - x_i.
    # We require that the interval [min(D, E), max(D, E)] (considering the wrap) does not contain 0?
    # More precisely, if we traverse from D to E by adding (x_{i+1} - x_i), we must not cross 0.
    # This implies that (x_{i+1} - x_i) must be congruent to (E - D) mod M, AND the specific integer value of (x_{i+1} - x_i) must represent a path that doesn't cross 0.
    #
    # Let's simplify. There are only two choices for each i: go CW or CCW.
    # Let choice c_i = 0 (CW) or 1 (CCW).
    # Displacement x_i = dist_cw if c_i=0 else -dist_ccw.
    # Note: dist_cw = (B-A)%M, dist_ccw = (A-B)%M = M - dist_cw (if dist_cw != 0).
    # If dist_cw == 0, x_i = 0 regardless.
    #
    # For each adjacent pair (i, i+1):
    # Current diff D = (A[i+1] - A[i]) % M.
    # Target diff E = (B[i+1] - B[i]) % M.
    # Net change required in terms of modular arithmetic: delta = (E - D) % M.
    # Actual net change = x_{i+1} - x_i.
    # We must have (x_{i+1} - x_i) % M == delta.
    # Additionally, the path from D to E via steps of 1 (induced by sequential moves) must not hit 0.
    # Since we can interleave moves arbitrarily, the only hard constraint is that the total displacement of the difference (x_{i+1} - x_i) must not force a crossing of 0 if there's no other way.
    # Actually, if (x_{i+1} - x_i) corresponds to the "long" way around the circle (crossing 0), then at some point the difference must be 0?
    # Yes, if you change a value continuously (step by step) from D to E, and the path you take (determined by the sign of the total change) crosses 0, then you hit 0.
    # Can we avoid it by moving other elements? No, the difference between i and i+1 ONLY depends on moves of i and i+1.
    # So for the pair (i, i+1), the quantity (A_{i+1} - A_i) evolves from D to E by adding +1 or -1 at each step (when i or i+1 is moved).
    # The total sum of these +1/-1 steps is exactly x_{i+1} - x_i.
    # If the integer value V = x_{i+1} - x_i is such that traversing from D to D+V passes through a multiple of M, then it's invalid.
    # Since D, E in [1, M-1], the multiples of M are 0, M, -M, etc.
    # We need the path from D to E (length V) to not contain 0 mod M.
    # This means V must be the "short" difference that doesn't cross 0?
    # Let's check the values.
    # D, E in [1, M-1].
    # Option 1: Go from D to E directly without wrapping across 0.
    #   If E >= D: V = E - D. Path: D, D+1, ..., E. Does not hit 0.
    #   If E < D: V = E - D (negative). Path: D, D-1, ..., E. Does not hit 0.
    #   In both cases, |V| < M. And the segment (min(D,E), max(D,E)) does not contain 0? 
    #   Wait, if D=1, E=M-1, and we go backwards: 1, 0 (bad). So if E < D, going down hits 0 if we cross it.
    #   Actually, the circle is 0..M-1. 0 is the forbidden point.
    #   The interval [1, M-1] is safe.
    #   If we stay within [1, M-1], we are safe.
    #   So if D and E are in [1, M-1], we can go from D to E without hitting 0 IF AND ONLY IF we don't cross the boundary 0/M.
    #   Crossing 0 happens if we go from 1 down to 0, or from M-1 up to 0 (which is M).
    #   So if we choose a V such that the path leaves [1, M-1], it's invalid.
    #   Therefore, we must have the path entirely within [1, M-1].
    #   This implies:
    #     If we move "forward" (increasing diff), we need E >= D? No.
    #     Let's trace:
    #       Case A: Move D -> E by increasing. Steps: D, D+1, ..., E. Valid if E >= D. If E < D, we would wrap: D, ..., M-1, 0 (invalid), 1, ..., E.
    #       Case B: Move D -> E by decreasing. Steps: D, D-1, ..., E. Valid if E <= D. If E > D, we wrap: D, ..., 1, 0 (invalid), M-1, ..., E.
    #   So, for the transition to be valid, the integer difference V = x_{i+1} - x_i must satisfy:
    #     If V > 0, then we must have E >= D and V = E - D.
    #     If V < 0, then we must have E <= D and V = E - D.
    #     If V = 0, then D must equal E.
    #   Essentially, V must be exactly E - D (as integers, not mod M), provided that the straight line between D and E doesn't cross 0.
    #   But D and E are in [1, M-1]. The straight line between them in integers crosses 0 only if we go the wrong way?
    #   No, D and E are positive. E - D is between -(M-2) and (M-2).
    #   The path D -> E via steps of 1 stays in [min(D,E), max(D,E)].
    #   Since min(D,E) >= 1 and max(D,E) <= M-1, the path NEVER hits 0.
    #   WAIT. My previous reasoning about wrapping was assuming we force a wrap.
    #   But x_i and x_{i+1} are fixed displacements.
    #   V = x_{i+1} - x_i.
    #   We know (B_{i+1} - B_i) ≡ (A_{i+1} - A_i) + V (mod M).
    #   So V ≡ E - D (mod M).
    #   Possible values for V: (E-D), (E-D)+M, (E-D)-M, etc.
    #   If we choose V = E - D, the path is direct and safe (since 1 <= D, E <= M-1).
    #   If we choose V = E - D + M, then we are effectively going the long way around (crossing 0).
    #     Example: D=1, E=2. E-D = 1. Safe.
    #     V = 1 + M. Path: 1 -> ... -> M-1 -> 0 (bad) -> 1 -> 2.
    #   If we choose V = E - D - M.
    #     Example: D=2, E=1. E-D = -1. Safe.
    #     V = -1 - M. Path: 2 -> ... -> 1 -> 0 (bad) -> M-1 ...
    #   Conclusion: For the pair (i, i+1) to be valid, we MUST have x_{i+1} - x_i = E - D (the simple integer difference).
    #   Any other multiple of M added would force a crossing of 0.
    #
    # So the condition is: x_{i+1} - x_i = (B_{i+1} - B_i) - (A_{i+1} - A_i).
    # Let target_diff_i = (B_{i+1} - B_i) - (A_{i+1} - A_i).
    # We need x_{i+1} - x_i = target_diff_i.
    #
    # Now, recall x_i has two candidates:
    #   cand0[i] = (B[i] - A[i]) % M   (Forward distance, non-negative)
    #   cand1[i] = cand0[i] - M        (Backward distance, negative or zero)
    #   Note: If B[i] == A[i], cand0=0, cand1=-M. But moving -M is clearly suboptimal and forces crossing 0 locally? 
    #   Actually if B[i]==A[i], we prefer 0. If we choose -M, we do a full loop. That would affect neighbors.
    #   But let's stick to the two main candidates.
    #
    # We need to select c_i ∈ {0, 1} for each i such that:
    #   x_i = (cand0[i] if c_i==0 else cand1[i])
    #   x_{i+1} - x_i = target_diff_i   for all i=0..N-2.
    #
    # This is a constraint satisfaction problem that propagates linearly.
    # x_1 - x_0 = T_0
    # x_2 - x_1 = T_1
    # ...
    # Once x_0 is chosen (2 options), all subsequent x_i are determined.
    # We just check if the determined x_i matches one of the two candidates for that i.
    #
    # Algorithm:
    # 1. Compute cand0[i] and cand1[i] for all i.
    # 2. Compute T[i] = (B[i+1] - B[i]) - (A[i+1] - A[i]) for i=0..N-2.
    # 3. Try setting x_0 = cand0[0].
    #    Compute x_1 = x_0 + T[0], x_2 = x_1 + T[1], etc.
    #    Check if each computed x_i is equal to cand0[i] or cand1[i].
    #    If valid, calculate total cost = sum(|x_i|).
    # 4. Try setting x_0 = cand1[0].
    #    Same propagation and check.
    # 5. Take the minimum cost of valid scenarios. If neither valid, output -1.
    #
    # Edge case: What if cand0[i] == cand1[i]? (Only if M=0? No, M>=2. If dist=0, cand0=0, cand1=-M. Distinct.)
    # So exactly two distinct candidates unless M is huge? No, always distinct.
    #
    # Complexity: O(N).
    
    cand0 = [(B[i] - A[i]) % M for i in range(N)]
    cand1 = [c - M for c in cand0]
    
    # Precompute T
    # T[i] = (B[i+1] - B[i]) - (A[i+1] - A[i])
    # Note: Use standard integer arithmetic, not mod.
    T = []
    for i in range(N-1):
        val = (B[i+1] - B[i]) - (A[i+1] - A[i])
        T.append(val)
    
    def try_start(start_val):
        x = [0] * N
        x[0] = start_val
        for i in range(N-1):
            next_val = x[i] + T[i]
            x[i+1] = next_val
        
        # Validate
        total_cost = 0
        for i in range(N):
            if x[i] == cand0[i]:
                total_cost += abs(x[i])
            elif x[i] == cand1[i]:
                total_cost += abs(x[i])
            else:
                return None # Invalid
        return total_cost

    ans = float('inf')
    
    res1 = try_start(cand0[0])
    if res1 is not None:
        ans = min(ans, res1)
        
    res2 = try_start(cand1[0])
    if res2 is not None:
        ans = min(ans, res2)
        
    if ans == float('inf'):
        print(-1)
    else:
        print(ans)

solve()
