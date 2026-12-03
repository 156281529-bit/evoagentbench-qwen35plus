import sys

def solve():
    input = sys.stdin.read
    data = input().split()
    
    if not data:
        return

    N = int(data[0])
    A = list(map(int, data[1:N+1]))
    S = data[N+1]
    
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
    
    # Precompute mex table for all combinations of (vm, ve, vx)
    # mex_table[vm][ve][vx]
    mex_table = [[[0]*3 for _ in range(3)] for _ in range(3)]
    for vm in range(3):
        for ve in range(3):
            for vx in range(3):
                present = [False] * 4
                present[vm] = True
                present[ve] = True
                present[vx] = True
                m_val = 0
                while present[m_val]:
                    m_val += 1
                mex_table[vm][ve][vx] = m_val
                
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
            cm = counts_m[vm]
            if cm == 0:
                continue
            for vx in range(3):
                cx = counts_x[vx]
                if cx == 0:
                    continue
                num_pairs = cm * cx
                mex_val = mex_table[vm][ve][vx]
                current_contrib += num_pairs * mex_val
        
        total_sum += current_contrib
        
    print(total_sum)

if __name__ == '__main__':
    solve()
