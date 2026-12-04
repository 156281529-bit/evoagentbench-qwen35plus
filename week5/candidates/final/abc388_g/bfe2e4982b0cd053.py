import sys

def solve():
    input = sys.stdin.read
    data = input().split()
    
    iterator = iter(data)
    try:
        N = int(next(iterator))
    except StopIteration:
        return

    A = [0] * (N + 1)
    for i in range(1, N + 1):
        A[i] = int(next(iterator))
    
    Q = int(next(iterator))
    queries = []
    for i in range(Q):
        l = int(next(iterator))
        r = int(next(iterator))
        queries.append((l, r, i))
    
    # Precompute match_idx: smallest j > i such that A[j] >= 2 * A[i]
    # Since A is sorted, we can use two pointers.
    match_idx = [0] * (N + 1)
    right = 1
    for left in range(1, N + 1):
        target = 2 * A[left]
        if right <= left:
            right = left + 1
        while right <= N and A[right] < target:
            right += 1
        match_idx[left] = right
    
    # Build array C: C[i] = match_idx[i] - i
    # This represents the "gap" needed if i is used as a bottom.
    C = [0] * (N + 1)
    for i in range(1, N + 1):
        C[i] = match_idx[i] - i

    # Build sparse table for RMQ on C (Range Maximum Query)
    if N == 0:
        LOG = 1
    else:
        LOG = (N).bit_length() + 1
    
    st = [[0] * (N + 1) for _ in range(LOG)]
    
    # Initialize level 0
    for i in range(1, N + 1):
        st[0][i] = C[i]
    
    # Build levels
    for j in range(1, LOG):
        step = 1 << (j - 1)
        limit = N - (1 << j) + 1
        if limit < 1:
            break
        for i in range(1, limit + 1):
            st[j][i] = max(st[j-1][i], st[j-1][i + step])
    
    def query_rmq(l, r):
        if l > r:
            return -10**18
        length = r - l + 1
        if length == 0:
            return -10**18
        k = length.bit_length() - 1
        return max(st[k][l], st[k][r - (1 << k) + 1])

    results = [0] * Q
    for L, R, orig_i in queries:
        length = R - L + 1
        M = length // 2
        if M == 0:
            results[orig_i] = 0
            continue
        
        # We want to find the maximum k (0 <= k <= M) such that we can form k pairs.
        # Strategy: Use the k largest available items as bottoms, and k smallest as tops.
        # Bottoms: indices from R-k+1 to R.
        # Tops: indices from L to L+k-1.
        # We pair top (L+i) with bottom (R-k+1+i) for i in 0..k-1.
        # Condition: A[L+i] * 2 <= A[R-k+1+i]
        # Let j = L+i. Then we need match_idx[j] <= R-k+1+i = R-k+1+(j-L) = R-k+1+j-L.
        # So match_idx[j] - j <= R - k + 1 - L.
        # Let gap(j) = match_idx[j] - j = C[j].
        # We need max(C[L ... L+k-1]) <= R - k + 1 - L.
        # Rearranging: k + max(C[L ... L+k-1]) <= R - L + 1.
        
        # Binary search for maximum k in [0, M]
        low, high = 0, M
        ans = 0
        while low <= high:
            mid = (low + high) // 2
            if mid == 0:
                feasible = True
            else:
                # Check condition for k = mid
                maxC = query_rmq(L, L + mid - 1)
                if mid + maxC <= R - L + 1:
                    feasible = True
                else:
                    feasible = False
            
            if feasible:
                ans = mid
                low = mid + 1
            else:
                high = mid - 1
        
        results[orig_i] = ans

    for res in results:
        print(res)

if __name__ == '__main__':
    solve()
