import sys

def solve():
    input = sys.stdin.read
    data = input().split()
    
    if not data:
        return
    
    n = int(data[0])
    a = [int(x) for x in data[1:n+1]]
    
    # Maximum possible value for D_i:
    # A_i <= 500,000
    # R_i <= i <= 500,000
    # i + 1 <= 500,001
    # Max D_i approx 1,500,001. We set buffer to 2,000,000.
    MAX_VAL = 2000000
    fenw = [0] * (MAX_VAL + 2)  # 1-indexed Fenwick tree covering 0 to MAX_VAL

    def fenw_update(idx, delta):
        # Map 0-based index to 1-based for Fenwick tree
        i = idx + 1
        while i <= MAX_VAL + 1:
            fenw[i] += delta
            i += i & -i

    def fenw_query(idx):
        # Query sum from 0 to idx (inclusive)
        if idx < 0:
            return 0
        if idx > MAX_VAL:
            idx = MAX_VAL
        i = idx + 1
        s = 0
        while i > 0:
            s += fenw[i]
            i -= i & -i
        return s

    R = [0] * n
    
    for i in range(n):
        # Calculate R_i: number of k < i such that D_k > i
        # Total elements inserted so far is i
        # Count of D_k <= i is fenw_query(i)
        count_le = fenw_query(i)
        r_i = i - count_le
        R[i] = r_i
        
        # Calculate D_i
        d_i = a[i] + r_i + i + 1
        
        # Update Fenwick tree with D_i
        if d_i > MAX_VAL:
            d_i = MAX_VAL  # Cap at max just in case, though logic suggests it fits
        fenw_update(d_i, 1)

    result = []
    for i in range(n):
        total_stones = a[i] + R[i]
        # Number of opportunities to give stones:
        # Alien i becomes adult at year i+1 (1-based) or step i (0-based logic)
        # They can give at steps corresponding to aliens i+1, ..., n-1 becoming adults.
        # Count = (n-1) - (i+1) + 1 = n - i - 1
        opportunities = n - i - 1
        if opportunities < 0:
            opportunities = 0
            
        given = min(total_stones, opportunities)
        final_stones = total_stones - given
        result.append(str(final_stones))
    
    print(" ".join(result))

if __name__ == '__main__':
    solve()
