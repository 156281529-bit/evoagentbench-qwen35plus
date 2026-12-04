import sys

def solve():
    data = sys.stdin.read().split()
    if not data:
        return
    N = int(data[0])
    A = [int(x) for x in data[1:N+1]]
    
    # Store positions for each value (1-indexed)
    # We only care about values that actually appear
    positions = {}
    for i, v in enumerate(A, 1):
        if v not in positions:
            positions[v] = []
        positions[v].append(i)
    
    total_subarrays = N * (N + 1) // 2
    
    # Calculate sum of distinct elements in all subarrays
    # Sum_{L,R} f(L,R) = Sum_{L,R} (distinct count) - Sum_{L,R} (consecutive pairs count)
    # Because f(L,R) = distinct(L,R) - consecutive_pairs(L,R) based on the operation logic
    
    sum_distinct = 0
    present_values = sorted(positions.keys())
    
    for v in present_values:
        pos = positions[v]
        not_containing = 0
        # Before first occurrence
        p0 = pos[0]
        not_containing += p0 * (p0 - 1) // 2
        
        # Between consecutive occurrences
        for i in range(len(pos) - 1):
            gap = pos[i+1] - pos[i] - 1
            if gap > 0:
                not_containing += gap * (gap + 1) // 2
        
        # After last occurrence
        pend = pos[-1]
        gap = N - pend
        if gap > 0:
            not_containing += gap * (gap + 1) // 2
            
        sum_distinct += total_subarrays - not_containing
    
    # Calculate sum of consecutive pairs (v, v+1) both present in subarray
    sum_consecutive = 0
    
    # We iterate through v such that both v and v+1 exist in the array
    for v in present_values:
        if (v + 1) not in positions:
            continue
        
        pos_v = positions[v]
        pos_next = positions[v+1]
        
        first_v = pos_v[0]
        last_v = pos_v[-1]
        first_next = pos_next[0]
        last_next = pos_next[-1]
        
        # For a subarray [L, R] to contain both v and v+1:
        # L <= min(last_v, last_next)
        # R >= max(first_v, first_next)
        # L <= R
        
        L_limit = min(last_v, last_next)
        R_limit = max(first_v, first_next)
        
        if L_limit < R_limit:
            # Any L in [1, L_limit] and R in [R_limit, N] satisfies L <= L_limit < R_limit <= R
            count = L_limit * (N - R_limit + 1)
            sum_consecutive += count
        else:
            # L in [1, L_limit], R in [R_limit, N]
            # Invalid cases are where L > R.
            # Since L <= L_limit and R >= R_limit, L > R implies R < L <= L_limit.
            # Also R >= R_limit. So R is in [R_limit, L_limit] (if R_limit <= L_limit)
            # And L is in [R+1, L_limit].
            
            # Total pairs without L<=R constraint: L_limit * (N - R_limit + 1)
            total_pairs = L_limit * (N - R_limit + 1)
            
            # Count invalid pairs (L, R) where R_limit <= R < L <= L_limit
            # Let k = L - R. Since R >= R_limit and L <= L_limit.
            # R ranges from R_limit to L_limit - 1.
            # For a fixed R, L ranges from R+1 to L_limit.
            # Number of L's = L_limit - R.
            # Sum_{R=R_limit}^{L_limit-1} (L_limit - R)
            # Let j = L_limit - R. As R goes from R_limit to L_limit-1, j goes from L_limit-R_limit down to 1.
            # Sum = 1 + 2 + ... + (L_limit - R_limit)
            diff = L_limit - R_limit
            invalid = diff * (diff + 1) // 2
            
            sum_consecutive += total_pairs - invalid

    print(sum_distinct - sum_consecutive)

if __name__ == '__main__':
    solve()
