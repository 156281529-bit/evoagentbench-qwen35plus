import sys

def solve():
    input = sys.stdin.read
    data = input().split()
    
    iterator = iter(data)
    N = int(next(iterator))
    A = [0] * (N + 1)
    for i in range(1, N + 1):
        A[i] = int(next(iterator))
    
    Q = int(next(iterator))
    queries = []
    for i in range(Q):
        l = int(next(iterator))
        r = int(next(iterator))
        queries.append((l, r, i))
    
    # Precompute for each index i, the smallest index j > i such that A[j] >= 2 * A[i]
    # Since A is sorted, we can use two pointers or binary search.
    # Two pointers is O(N).
    match_idx = [0] * (N + 1)
    right = 1
    for left in range(1, N + 1):
        target = 2 * A[left]
        if right <= left:
            right = left + 1
        while right <= N and A[right] < target:
            right += 1
        match_idx[left] = right  # If no such element, right will be N+1
    
    # We need to answer queries: max pairs in range [L, R].
    # This is equivalent to finding the maximum matching in a specific graph, but due to the sorted nature and the condition,
    # a greedy strategy works: try to pair the smallest available with the smallest valid partner.
    # However, doing this per query is too slow.
    #
    # Alternative approach:
    # The problem can be modeled as: select K pairs (i_k, j_k) such that L <= i_k < j_k <= R, all indices distinct,
    # and A[j_k] >= 2 * A[i_k]. Maximize K.
    #
    # Key observation: In the optimal solution for a range [L, R], if we sort the chosen bottoms as b_1, b_2, ..., b_K
    # and tops as t_1, t_2, ..., t_K, we can always arrange them such that b_k is paired with t_k where t_k is the 
    # smallest available valid top for b_k? Not exactly.
    #
    # Actually, a known result for this type of problem (pairing with threshold on sorted array) is that the maximum number
    # of pairs is determined by a greedy matching from the left half to the right half of the segment.
    # Specifically, split the segment [L, R] into two halves: [L, M] and [M+1, R] where M = L + K - 1? No.
    #
    # Let's consider the following greedy: 
    # To maximize pairs in [L, R], we can try to pair the smallest elements in [L, R] with the smallest possible valid partners in [L, R].
    # But we cannot simulate this for each query.
    #
    # Another perspective: 
    # Suppose we fix the number of pairs K. Can we form K pairs? 
    # The best way to form K pairs is to take the K smallest elements as bottoms and the K largest elements as tops? 
    # Not necessarily, because the condition is local (a <= b/2).
    # However, it is known that if we take the first K elements (smallest) as potential bottoms and the last K elements (largest) as potential tops,
    # and check if we can match them in order (i.e., A[L+i-1] * 2 <= A[R-K+i] for all i=1..K), then the maximum K satisfying this is the answer.
    # Why? Because if a solution exists with K pairs, then there exists a solution where the bottoms are the K smallest available and tops are the K largest available, matched in sorted order.
    #
    # So for a query [L, R], let len = R - L + 1. The maximum possible K is floor(len/2).
    # We want the maximum K in [0, floor(len/2)] such that for all i in [0, K-1]:
    #   A[L + i] * 2 <= A[R - (K - 1 - i)] 
    # Wait, let's re-index.
    # Bottoms: B_0, B_1, ..., B_{K-1} = A[L], A[L+1], ..., A[L+K-1]
    # Tops: T_0, T_1, ..., T_{K-1} = A[R-K+1], A[R-K+2], ..., A[R]
    # We pair B_i with T_i. Condition: A[L+i] * 2 <= A[R-K+1+i] for all i in [0, K-1].
    #
    # Is this condition sufficient and necessary? 
    # Yes, by a rearrangement inequality argument. If we have any K pairs, we can reassign the bottoms to be the K smallest and tops to be the K largest, and the sorted pairing will satisfy the condition if any pairing does.
    #
    # So the problem reduces to: for each query [L, R], find the maximum K (0 <= K <= (R-L+1)//2) such that:
    #   max_{i=0}^{K-1} (A[L+i] * 2 - A[R-K+1+i]) <= 0
    #
    # Note that as K increases, the set of bottoms grows (including larger values) and the set of tops shifts left (including smaller values), so the condition becomes harder to satisfy.
    # Thus, the property is monotonic: if K works, then K-1 works. So we can binary search K for each query.
    #
    # But Q and N are up to 2e5, and binary search per query with an O(K) check would be O(Q * N) worst-case, which is too slow.
    # We need an O(1) or O(log N) check.
    #
    # Let's rewrite the condition for a fixed K:
    #   For all i in [0, K-1]: A[L+i] * 2 <= A[R - K + 1 + i]
    # Let j = i, then we require: A[L+j] * 2 <= A[(R - K + 1) + j] for j=0..K-1.
    #
    # Define an array D where D[i] = A[i] * 2. Then we require D[L+j] <= A[R-K+1+j] for j=0..K-1.
    #
    # How to check this quickly?
    # Notice that the condition must hold for the "worst" j. But the worst j might change with K.
    #
    # Alternative idea: 
    # Instead of binary searching K, can we precompute something?
    # Consider the following: 
    # For each starting position i, what is the maximum length of a chain of pairs we can form starting at i? 
    # But the queries are arbitrary segments.
    #
    # Let's go back to the binary search idea. We need to check for a given K and [L,R] whether:
    #   min_{j=0}^{K-1} (A[R-K+1+j] - 2*A[L+j]) >= 0
    # This is equivalent to: 
    #   min_{j=L}^{L+K-1} (A[j + (R - L - K + 1)] - 2*A[j]) >= 0
    # Let offset = R - L - K + 1. Then we require for j from L to L+K-1: A[j+offset] - 2*A[j] >= 0.
    #
    # The offset depends on K, so it's not a fixed range minimum query.
    #
    # However, note that the total number of pairs K cannot exceed (R-L+1)//2, and also note that the condition for K implies the condition for all smaller K? 
    # Actually, no, because the pairing changes. But we argued monotonicity: if K pairs are possible, then K-1 pairs are possible (by dropping one pair). 
    # So binary search is valid.
    #
    # How to speed up the check? 
    # We cannot easily do RMQ because the window and the offset change with K.
    #
    # Let's reconsider the greedy matching strategy in a different way.
    # There is a known solution for this problem using a segment tree or a two-pointer method over the entire array, but the queries are offline? 
    # Actually, we can process the queries offline by sorting them by R (or L) and using a data structure.
    #
    # Insight from similar problems (e.g., CodeForces "Mochi" problems): 
    # The maximum number of pairs in [L, R] is equal to the maximum K such that the K-th smallest element in the first half can be paired with the K-th largest in the second half? 
    # Actually, the condition we derived (pairing the i-th smallest bottom with the i-th smallest top in the selected sets) is standard.
    #
    # Another approach: 
    # Let f(l, r) be the answer for [l, r]. 
    # We can use a recursive divide and conquer? Not efficient for many queries.
    #
    # Let me try to reframe: 
    # We want to choose K indices i_1 < i_2 < ... < i_K (bottoms) and K indices j_1 < j_2 < ... < j_K (tops) in [L, R] such that i_m < j_m for all m? Not necessarily, but we can reorder so that bottoms are the first K and tops are the last K? 
    # Actually, the optimal solution will always use the smallest K available as bottoms and the largest K available as tops. Why? 
    # Suppose we have a solution that doesn't. If we replace a bottom with a smaller unused element, the condition becomes easier (since 2*smaller <= same top). Similarly, replacing a top with a larger unused element makes the condition easier. 
    # Therefore, the optimal set of bottoms is the K smallest in [L,R] and the optimal set of tops is the K largest in [L,R]. 
    # And then we pair the smallest bottom with the smallest top (among the chosen tops), etc. 
    # So the condition is: for all t in [0, K-1], 2 * A[L+t] <= A[R-K+1+t].
    #
    # Now, how to find the maximum K quickly? 
    # Note that K is at most (R-L+1)//2. 
    # We can binary search K for each query. The check function for a fixed K is O(K), which in worst-case is O(N), leading to O(Q*N) overall. 
    # We need a faster check.
    #
    # Observation: 
    # The condition 2*A[L+t] <= A[R-K+1+t] for t=0..K-1 can be rewritten as:
    #   Let X = R - K + 1. Then we require 2*A[L+t] <= A[X+t] for t=0..K-1.
    #   => 2*A[i] <= A[i + (X-L)] for i from L to L+K-1, where shift = X-L = R - K + 1 - L.
    #
    # The shift depends on K. 
    #
    # Alternative idea: 
    # Instead of binary searching K, can we compute the maximum K by scanning? 
    # For a fixed [L,R], let's try to greedily form pairs: 
    #   Use two pointers: left_ptr = L, right_ptr = L + (R-L+1+1)//2? 
    # Actually, a common greedy for this is: 
    #   Split the segment [L,R] into two halves: [L, mid] and [mid+1, R] where mid = L + (R-L+1)//2 - 1? 
    #   Then try to match the first half with the second half. 
    #   Specifically, let left = L, right = mid+1, count=0.
    #   While left <= mid and right <= R:
    #       if 2*A[left] <= A[right]:
    #           count++, left++, right++
    #       else:
    #           right++
    #   Then count is the answer? 
    # But is this optimal? 
    # Example: [1, 2, 3, 4] -> mid = 2 (0-indexed? let's use 1-indexed: L=1,R=4, mid=2). 
    #   First half: [1,2], second half: [3,4]. 
    #   left=1, right=3: 2*1<=3 -> count=1, left=2, right=4.
    #   left=2, right=4: 2*2<=4 -> count=2. 
    #   Answer=2, which is correct.
    # Example: [2,3,4,4,7,10] (L=3,R=8 in sample, but values: 2,3,4,4,7,10). 
    #   len=6, mid = 3+2 = 5? (indices: 3,4,5,6,7,8 -> mid = 3+6//2-1 = 5? so first half [3,5] = [2,3,4], second half [6,8]=[4,7,10])
    #   left=3 (2), right=6 (4): 2*2<=4 -> count=1, left=4, right=7.
    #   left=4 (3), right=7 (7): 2*3<=7 -> count=2, left=5, right=8.
    #   left=5 (4), right=8 (10): 2*4<=8<=10 -> count=3. 
    #   Answer=3, correct.
    # Example: [7,10,11,12,20] (len=5, mid = L+5//2-1 = 7+2-1=8? so first half [7,8]=[7,10], second half [9,11]=[11,12,20])
    #   left=7 (7), right=9 (11): 14<=11? no -> right=10 (12): 14<=12? no -> right=11 (20): 14<=20 -> count=1, left=8, right=12 (out of bound). 
    #   Answer=1, correct.
    # Example: [1,1] -> first half [1], second half [1]: 2*1<=1? no -> count=0.
    #
    # So the greedy two-pointer on the split halves seems to work. 
    # Why split at the middle? Because we cannot use more than floor(len/2) pairs, so the bottoms must come from the first floor(len/2) elements? 
    # Actually, the bottoms must be among the smallest elements, and the tops among the largest. The split at the middle ensures that we have enough candidates for tops. 
    # Specifically, if we take the first M = (R-L+1)//2 elements as candidate bottoms and the rest as candidate tops, then we run the two-pointer. 
    # This greedy is known to be optimal for this problem. 
    #
    # Algorithm for a query [L,R]:
    #   len = R - L + 1
    #   M = len // 2
    #   left = L
    #   right = L + M   # start of the second half
    #   count = 0
    #   while left < L+M and right <= R:
    #       if 2 * A[left] <= A[right]:
    #           count += 1
    #           left += 1
    #           right += 1
    #       else:
    #           right += 1
    #   return count
    #
    # Complexity per query: O(M) = O(N) in worst-case, so overall O(Q*N) which is 4e10, too slow.
    #
    # We need to optimize this. 
    # Notice that the two-pointer process is deterministic. 
    # We can precompute for each starting position L, and for each possible M, the result? But M varies.
    #
    # Alternative: 
    # Let's define for each index i, the next index j such that A[j] >= 2*A[i]. We already computed match_idx[i].
    # Then the greedy matching for a fixed [L,R] with split at M = (R-L+1)//2 is:
    #   We want to match as many as possible from [L, L+M-1] to [L+M, R] such that each bottom i is matched to a top j>=match_idx[i] and j in [L+M, R], and each top used once.
    #   This is equivalent to: 
    #       count = 0
    #       j = L+M
    #       for i from L to L+M-1:
    #           j = max(j, match_idx[i])
    #           if j <= R:
    #               count++, j++
    #           else:
    #               break
    #
    # Now, the problem is: for a query [L,R], let M = (R-L+1)//2, then 
    #   count = max { k : there exist indices j_0, j_1, ..., j_{k-1} such that 
    #           j_0 >= max(L+M, match_idx[L]), 
    #           j_1 >= max(j_0+1, match_idx[L+1]), 
    #           ... 
    #           j_{k-1} >= max(j_{k-2}+1, match_idx[L+k-1]) and j_{k-1} <= R }
    #
    # This is still hard to compute fast.
    #
    # However, note that the sequence of required j's is non-decreasing. 
    # We can define a function f(i, start) = the smallest end index needed to match the segment [i, i+k-1] starting with top pointer at 'start'. 
    # But k is variable.
    #
    # Another idea: 
    # Precompute an array B where B[i] = match_idx[i]. 
    # Then for a fixed L and M, the number of pairs we can form is the maximum k such that:
    #   Let j0 = max(L+M, B[L])
    #   j1 = max(j0+1, B[L+1])
    #   ...
    #   j_{k-1} = max(j_{k-2}+1, B[L+k-1]) <= R
    #
    # We can write:
    #   j_t = max( L+M + t, max_{s=0}^{t} (B[L+s] + (t-s)) )
    # Why? Because j_t >= j_{t-1}+1 >= ... >= j_0 + t >= L+M + t, and j_t >= B[L+t], and also j_t >= B[L+t-1]+1, etc.
    # Actually, j_t = max( L+M + t, max_{s=0}^{t} (B[L+s] + (t-s)) )
    # Then we require j_{k-1} <= R.
    #
    # So for a query [L,R], let M = (R-L+1)//2.
    # We want the maximum k (0<=k<=M) such that:
    #   max( L+M + (k-1), max_{s=0}^{k-1} (B[L+s] + (k-1-s)) ) <= R   [for k>=1; for k=0, always true]
    #   => max_{s=0}^{k-1} (B[L+s] - s) + (k-1) <= R   [if the max term dominates L+M+k-1, but note L+M+k-1 might be larger?]
    # Actually, j_{k-1} = max( L+M + k-1, max_{s=0}^{k-1} (B[L+s] + k-1 - s) )
    #                 = k-1 + max( L+M, max_{s=0}^{k-1} (B[L+s] - s) )
    # So condition: k-1 + max( L+M, max_{s=0}^{k-1} (B[L+s] - s) ) <= R
    #
    # Let C[i] = B[i] - i.
    # Then condition: k-1 + max( L+M, max_{s=0}^{k-1} C[L+s] ) <= R
    #
    # Now, for a fixed L and M, as k increases, the term max_{s=0}^{k-1} C[L+s] is non-decreasing, and k-1 increases, so the whole expression is non-decreasing in k.
    # Therefore, we can binary search k for each query! 
    # The check for a given k is: 
    #   val = max( L+M, RMQ_C(L, L+k-1) ) 
    #   if (k-1 + val) <= R then k is feasible.
    #
    # Steps for a query [L,R]:
    #   len = R-L+1
    #   M = len // 2
    #   If M==0: return 0.
    #   Binary search k in [0, M]:
    #       low=0, high=M
    #       while low <= high:
    #           mid = (low+high)//2
    #           if mid==0: feasible=True
    #           else:
    #               maxC = query_segment_tree(C, L, L+mid-1)   # max of C[L] to C[L+mid-1]
    #               val = max(L+M, maxC)
    #               if (mid-1 + val) <= R: feasible=True
    #               else: feasible=False
    #           if feasible: low = mid+1
    #           else: high = mid-1
    #   return high
    #
    # We need a Range Maximum Query (RMQ) structure for array C. 
    # We can build a sparse table or a segment tree. Since the array is static, sparse table is O(1) per query after O(N log N) precomputation.
    #
    # Total complexity: 
    #   Precomputation: O(N log N) for sparse table.
    #   Per query: O(log M) = O(log N) for binary search, and O(1) for RMQ.
    #   Overall: O(N log N + Q log N), which is acceptable for N,Q<=2e5.
    #
    # Let's implement with sparse table for RMQ.

    # Step 1: Precompute match_idx (B)
    # Already done above.

    # Step 2: Build array C: C[i] = B[i] - i, for i=1..N. Note: if B[i] = N+1, then C[i] = N+1-i.
    C = [0] * (N + 1)
    for i in range(1, N + 1):
        C[i] = match_idx[i] - i

    # Step 3: Build sparse table for RMQ on C (for indices 1..N)
    # We only need range maximum query.
    import math
    LOG = math.floor(math.log2(N)) + 2
    st = [[0]*(N+1) for _ in range(LOG)]
    
    # Initialize level 0
    for i in range(1, N+1):
        st[0][i] = C[i]
    
    # Build levels
    for j in range(1, LOG):
        step = 1 << (j-1)
        for i in range(1, N - (1<<j) + 2):
            st[j][i] = max(st[j-1][i], st[j-1][i+step])
    
    def query_rmq(l, r):
        if l > r:
            return -10**18
        length = r - l + 1
        k = length.bit_length() - 1
        return max(st[k][l], st[k][r - (1<<k) + 1])

    # Step 4: Process queries
    results = [0] * Q
    for idx, (L, R, orig_i) in enumerate(queries):
        length = R - L + 1
        M = length // 2
        if M == 0:
            results[orig_i] = 0
            continue
        
        # Binary search for maximum k in [0, M]
        low, high = 0, M
        ans = 0
        while low <= high:
            mid = (low + high) // 2
            if mid == 0:
                feasible = True
            else:
                # Query max of C[L] to C[L+mid-1]
                maxC = query_rmq(L, L+mid-1)
                val = max(L + M, maxC)
                if (mid - 1 + val) <= R:
                    feasible = True
                else:
                    feasible = False
            
            if feasible:
                ans = mid
                low = mid + 1
            else:
                high = mid - 1
        
        results[orig_i] = ans

    # Output results
    for res in results:
        print(res)

solve()
