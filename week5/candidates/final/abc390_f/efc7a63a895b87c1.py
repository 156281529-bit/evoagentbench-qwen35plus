import sys

def solve():
    input = sys.stdin.read
    data = input().split()
    if not data:
        return
    N = int(data[0])
    A = [int(x) for x in data[1:N+1]]
    
    # Precompute next occurrence for each position
    # next_occ[i] = index of the next occurrence of A[i] after i, or N if none
    next_occ = [N] * N
    last_pos = {}
    for i in range(N - 1, -1, -1):
        val = A[i]
        if val in last_pos:
            next_occ[i] = last_pos[val]
        last_pos[val] = i
    
    # We need to compute sum_{L,R} f(L,R)
    # f(L,R) = number of distinct values in A[L..R] - number of pairs (v, v+1) both present in A[L..R]
    # So answer = Sum(distinct) - Sum(consecutive pairs)
    
    # Part 1: Sum of distinct values over all subarrays
    # For each value v, count how many subarrays contain it.
    # Subarrays containing v = Total subarrays - Subarrays NOT containing v
    # Subarrays not containing v are those entirely within gaps between occurrences of v.
    
    positions = {}
    for i, val in enumerate(A):
        if val not in positions:
            positions[val] = []
        positions[val].append(i)
    
    total_subarrays = N * (N + 1) // 2
    sum_distinct = 0
    
    for v in range(1, N + 1):
        if v not in positions:
            continue
        pos = positions[v]
        not_containing = 0
        
        # Gap before first occurrence: indices 0 to pos[0]-1
        gap_len = pos[0]
        not_containing += gap_len * (gap_len + 1) // 2
        
        # Gaps between occurrences
        for k in range(len(pos) - 1):
            gap_len = pos[k+1] - pos[k] - 1
            if gap_len > 0:
                not_containing += gap_len * (gap_len + 1) // 2
        
        # Gap after last occurrence: indices pos[-1]+1 to N-1
        gap_len = N - 1 - pos[-1]
        if gap_len > 0:
            not_containing += gap_len * (gap_len + 1) // 2
            
        sum_distinct += (total_subarrays - not_containing)
        
    # Part 2: Sum of consecutive pairs (v, v+1) present in subarray
    # For each v from 1 to N-1, count subarrays containing both v and v+1.
    # Let S_v be the set of indices where v appears, S_{v+1} for v+1.
    # A subarray [L, R] (0-indexed) contains both if:
    # L <= min(last occurrence of v in [L,R], last occurrence of v+1 in [L,R]) -- this is tricky.
    # Actually, condition is: 
    # There exists i in S_v such that L <= i <= R
    # AND there exists j in S_{v+1} such that L <= j <= R.
    # This is equivalent to:
    # L <= min(max_index_v_in_range, max_index_v1_in_range) -- No.
    # Correct logic:
    # Let first_v = first occurrence of v, last_v = last occurrence of v.
    # But we need existence within [L,R].
    # The set of valid L for a fixed R? Or use inclusion-exclusion on ranges?
    # Standard approach: 
    # Count subarrays containing BOTH = Total - (missing v) - (missing v+1) + (missing both)
    # But "missing both" means subarray contains neither v nor v+1.
    # Alternatively, iterate over all subarrays? Too slow.
    # Better: For a fixed pair (v, v+1), let the sorted union of their positions be P.
    # Actually, simpler:
    # A subarray [L,R] contains v if L <= last_occurrence_of_v_in_[L,R] and R >= first_occurrence_of_v_in_[L,R].
    # Let's denote:
    # For value v, let its occurrences be p_1, p_2, ..., p_k.
    # For value u=v+1, let its occurrences be q_1, q_2, ..., q_m.
    # We want to count pairs (L,R) such that [L,R] intersects {p_i} and [L,R] intersects {q_j}.
    # This equals: Total subarrays - (subarrays missing v) - (subarrays missing u) + (subarrays missing both v and u).
    # We already know how to calculate "missing v" and "missing u".
    # We need "missing both": subarrays that lie entirely in gaps formed by the union of positions of v and u.
    
    sum_consecutive = 0
    for v in range(1, N):
        if v not in positions or (v+1) not in positions:
            continue
        
        pos_v = positions[v]
        pos_u = positions[v+1]
        
        # Calculate missing v
        miss_v = 0
        gap = pos_v[0]
        miss_v += gap * (gap + 1) // 2
        for k in range(len(pos_v)-1):
            g = pos_v[k+1] - pos_v[k] - 1
            if g > 0: miss_v += g * (g+1) // 2
        g = N - 1 - pos_v[-1]
        if g > 0: miss_v += g * (g+1) // 2
        
        # Calculate missing u
        miss_u = 0
        gap = pos_u[0]
        miss_u += gap * (gap + 1) // 2
        for k in range(len(pos_u)-1):
            g = pos_u[k+1] - pos_u[k] - 1
            if g > 0: miss_u += g * (g+1) // 2
        g = N - 1 - pos_u[-1]
        if g > 0: miss_u += g * (g+1) // 2
        
        # Calculate missing both (neither v nor u)
        # Merge positions of v and u
        merged = sorted(pos_v + pos_u)
        miss_both = 0
        gap = merged[0]
        miss_both += gap * (gap + 1) // 2
        for k in range(len(merged)-1):
            g = merged[k+1] - merged[k] - 1
            if g > 0: miss_both += g * (g+1) // 2
        g = N - 1 - merged[-1]
        if g > 0: miss_both += g * (g+1) // 2
        
        count_both = total_subarrays - miss_v - miss_u + miss_both
        sum_consecutive += count_both

    print(sum_distinct - sum_consecutive)

solve()
