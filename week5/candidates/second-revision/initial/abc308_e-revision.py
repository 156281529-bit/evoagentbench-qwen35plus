import sys

def solve():
    input = sys.stdin.read
    data = input().split()
    
    N = int(data[0])
    A = list(map(int, data[1:N+1]))
    S = data[N+1]
    
    # We need to find sum of mex(A_i, A_j, A_k) for all i < j < k such that S[i]S[j]S[k] == "MEX"
    # A_i, A_j, A_k are in {0, 1, 2}
    # mex(x, y, z) is the smallest non-negative integer not in {x, y, z}
    # Possible values for mex: 0, 1, 2, 3
    
    # Let's precompute counts and positions for 'M', 'E', 'X'
    # Since N is up to 2*10^5, O(N^3) is too slow. We need O(N) or O(N log N).
    
    # Strategy:
    # Iterate over the middle element 'E' at index j.
    # For each j where S[j] == 'E', we need to count pairs (i, k) such that:
    #   i < j, S[i] == 'M'
    #   k > j, S[k] == 'X'
    # And add mex(A[i], A[j], A[k]) to the total sum.
    
    # Let v_m = A[i], v_e = A[j], v_x = A[k].
    # We need to sum mex(v_m, v_e, v_x) over all valid i, k for a fixed j.
    
    # Since values are only 0, 1, 2, we can group the 'M's before j by their value (0, 1, 2)
    # and the 'X's after j by their value (0, 1, 2).
    
    # Let count_M_before[j][v] = number of i < j with S[i] == 'M' and A[i] == v
    # Let count_X_after[j][v] = number of k > j with S[k] == 'X' and A[k] == v
    
    # Then for a fixed j, the contribution is:
    # sum_{vm=0..2} sum_{vx=0..2} (count_M_before[j][vm] * count_X_after[j][vx] * mex(vm, A[j], vx))
    
    # We can precompute prefix sums for 'M' counts and suffix sums for 'X' counts.
    
    # Precompute prefix counts for 'M'
    # prefix_M[i][v] = count of 'M' with value v in S[0...i-1]
    prefix_M = [[0]*3 for _ in range(N+1)]
    for i in range(N):
        for v in range(3):
            prefix_M[i+1][v] = prefix_M[i][v]
        if S[i] == 'M':
            val = A[i]
            prefix_M[i+1][val] += 1
            
    # Precompute suffix counts for 'X'
    # suffix_X[i][v] = count of 'X' with value v in S[i...N-1]
    suffix_X = [[0]*3 for _ in range(N+1)]
    for i in range(N-1, -1, -1):
        for v in range(3):
            suffix_X[i][v] = suffix_X[i+1][v]
        if S[i] == 'X':
            val = A[i]
            suffix_X[i][val] += 1
            
    total_sum = 0
    
    # Helper function for mex of three numbers in {0, 1, 2}
    def calculate_mex(a, b, c):
        present = [False] * 4
        present[a] = True
        present[b] = True
        present[c] = True
        for m in range(4):
            if not present[m]:
                return m
        return 4 # Should not happen given constraints
        
    # Precompute mex table for all combinations of (vm, ve, vx)
    mex_table = [[[0]*3 for _ in range(3)] for _ in range(3)]
    for vm in range(3):
        for ve in range(3):
            for vx in range(3):
                mex_table[vm][ve][vx] = calculate_mex(vm, ve, vx)
                
    for j in range(N):
        if S[j] != 'E':
            continue
        
        ve = A[j]
        
        # Get counts of M before j with values 0, 1, 2
        # These are stored in prefix_M[j] because prefix_M[j] covers indices 0 to j-1
        counts_m = prefix_M[j]
        
        # Get counts of X after j with values 0, 1, 2
        # These are stored in suffix_X[j+1] because suffix_X[j+1] covers indices j+1 to N-1
        counts_x = suffix_X[j+1]
        
        current_contrib = 0
        for vm in range(3):
            if counts_m[vm] == 0:
                continue
            for vx in range(3):
                if counts_x[vx] == 0:
                    continue
                num_pairs = counts_m[vm] * counts_x[vx]
                mex_val = mex_table[vm][ve][vx]
                current_contrib += num_pairs * mex_val
        
        total_sum += current_contrib
        
    print(total_sum)

if __name__ == '__main__':
    solve()
