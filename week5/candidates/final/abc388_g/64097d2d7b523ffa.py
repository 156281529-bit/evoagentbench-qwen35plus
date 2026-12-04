import sys
import math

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
    C = [0] * (N + 1)
    for i in range(1, N + 1):
        C[i] = match_idx[i] - i

    # Build sparse table for RMQ on C (Range Maximum Query)
    if N == 0:
        LOG = 1
    else:
        LOG = math.floor(math.log2(N)) + 2
    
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
        
        # Binary search for maximum k in [0, M]
        low, high = 0, M
        ans = 0
        while low <= high:
            mid = (low + high) // 2
            if mid == 0:
                feasible = True
            else:
                # We need to check if we can form 'mid' pairs.
                # The condition derived is:
                # (mid - 1) + max(L + M, max(C[L ... L+mid-1])) <= R
                # Note: The previous code incorrectly used L+M inside the max without considering
                # that the offset M depends on the total available pairs in the range, 
                # but the logic for checking feasibility of 'mid' pairs requires comparing
                # the required end position against R.
                # The correct condition for 'mid' pairs using the greedy strategy (smallest mid with largest mid):
                # We pair A[L]...A[L+mid-1] with A[R-mid+1]...A[R].
                # However, the optimal strategy for a fixed count K in a sorted array is usually:
                # Pair the smallest K with the largest K? No.
                # The standard greedy for this problem:
                # To check if K pairs are possible:
                # We need to find K indices i_1 < i_2 < ... < i_K in [L, R-K] such that
                # match_idx[i_j] <= R - (K - j).
                # Actually, a simpler necessary and sufficient condition for sorted arrays:
                # We can form K pairs if and only if for all j in 0..K-1:
                # A[L+j] * 2 <= A[R-K+1+j] is NOT generally true.
                #
                # Let's re-evaluate the condition used in the previous code which seemed to be based on:
                # "Can we pick K items from the first part and match them?"
                # The known solution for this specific problem (AtCoder ABC 372 F or similar variants)
                # often uses the condition:
                # Is it possible to form K pairs?
                # Yes if: For the chosen K smallest as bottoms, their required tops fit in the remaining.
                # Greedy approach: Try to pair the smallest available bottom with the smallest valid top.
                # But for range queries, we need an O(1) or O(log N) check.
                #
                # Correct Logic for Check(K):
                # We want to choose K bottoms from [L, R] and K tops from [L, R].
                # Optimal strategy: Pick the K smallest available mochi as bottoms?
                # Actually, to maximize the chance, we should pick the K smallest mochi in the range [L, R-K] as bottoms?
                # No. The standard greedy for "max pairs" in a sorted array is:
                # Split the array into two halves? No.
                #
                # Let's look at the condition derived in competitive programming literature for this specific constraint (a <= b/2):
                # If we sort the subarray (it is already sorted), we can form K pairs if and only if:
                # A[L+i] * 2 <= A[L+M+i] for all 0 <= i < K? No, M is total possible.
                #
                # Let's stick to the logic that was attempted but fix the index calculation.
                # The condition `max(L + M, maxC)` suggests the author was trying to calculate the minimum ending index required.
                # If we select `mid` pairs, the best way is to take the `mid` smallest elements as bottoms: L, L+1, ..., L+mid-1.
                # Their partners must be at least match_idx[L], match_idx[L+1], ..., match_idx[L+mid-1].
                # We need to fit these `mid` partners into the range [L, R] such that they are distinct and larger than bottoms.
                # Since the array is sorted, if we use bottoms L..L+mid-1, the optimal tops are the smallest valid ones.
                # But we are constrained by the right boundary R.
                # If we use the `mid` smallest as bottoms, we need `mid` tops. The tightest packing is to assign the smallest valid top to the smallest bottom?
                # Actually, if we fix the set of bottoms to be the first `mid` elements (L to L+mid-1), then the j-th bottom (L+j) needs a top >= match_idx[L+j].
                # To minimize the maximum index used, we should map the bottoms to the earliest possible tops.
                # However, since match_idx is non-decreasing, the constraint is dominated by the latest requirements?
                #
                # Alternative Check(K):
                # Can we form K pairs?
                # Condition: A[L+i] * 2 <= A[R-K+1+i] for all 0 <= i < K?
                # Let's test this hypothesis on Sample 1, Query 2: (2, 3, 4, 4, 7, 10), K=3.
                # L=3 (val 2), R=8 (val 10). Range len 6. K=3.
                # i=0: A[3]=2, A[8-3+1+0]=A[6]=4. 2*2<=4 OK.
                # i=1: A[4]=3, A[7]=7. 3*2<=7 OK.
                # i=2: A[5]=4, A[8]=10. 4*2<=10 OK.
                # This works.
                # Test Sample 1, Query 1: (1, 2, 3, 4), K=2.
                # L=2 (1), R=5 (4).
                # i=0: A[2]=1, A[5-2+1]=A[4]=3. 1*2<=3 OK.
                # i=1: A[3]=2, A[5]=4. 2*2<=4 OK.
                # Works.
                #
                # So the condition is: For a fixed K, is A[L+i] * 2 <= A[R-K+1+i] for all 0 <= i < K?
                # This is equivalent to: match_idx[L+i] <= R-K+1+i for all 0 <= i < K.
                # Rearranging: match_idx[L+i] - (L+i) <= R - K + 1 + i - L - i = R - K + 1 - L.
                # Let C[x] = match_idx[x] - x.
                # Condition: C[L+i] <= R - K + 1 - L for all 0 <= i < K.
                # Which means: max(C[L], ..., C[L+K-1]) <= R - K + 1 - L.
                # Or: K + max(C[L...L+K-1]) <= R - L + 1.
                # Wait, R - K + 1 - L = (R - L + 1) - K.
                # So: max_C + K <= (R - L + 1) - K + K? No.
                # Inequality: max_C <= (R - L + 1) - K.
                # => K + max_C <= R - L + 1.
                #
                # Let's re-verify with Sample 1, Query 2:
                # L=3, R=8. Len=6. K=3.
                # Check i=0,1,2 (indices 3,4,5).
                # A: 2, 3, 4, 4, 7, 10
                # match_idx:
                # 3 (2) -> 5 (4) (2*2=4<=4). C[3]=5-3=2.
                # 4 (3) -> 7 (7) (3*2=6<=7). C[4]=7-4=3.
                # 5 (4) -> 8 (10) (4*2=8<=10). C[5]=8-5=3.
                # max_C = 3.
                # Condition: 3 + 3 <= 6? 6<=6. True.
                #
                # Test Failed Case B:
                # 13 items: 1 2 2 3 5 6 6 8 8 9 11 12 13
                # Query 3 12 (indices 3 to 12).
                # Values: 2, 3, 5, 6, 6, 8, 8, 9, 11, 12 (Len 10).
                # Expected 4. Previous got 5.
                # Let's check K=5.
                # Bottoms: indices 3,4,5,6,7 (vals 2,3,5,6,6).
                # Tops needed at: R-K+1+i = 12-5+1+i = 8+i.
                # i=0: Bot 2 (idx 3), Top idx 8 (val 8). 2*2<=8 OK.
                # i=1: Bot 3 (idx 4), Top idx 9 (val 8). 3*2=6<=8 OK.
                # i=2: Bot 5 (idx 5), Top idx 10 (val 9). 5*2=10>9 FAIL.
                # So K=5 should fail.
                #
                # Let's compute C for these indices:
                # A: ... 2(3), 3(4), 5(5), 6(6), 6(7), 8(8), 8(9), 9(10), 11(11), 12(12), 13(13)
                # match_idx:
                # 3 (2) -> 5 (5)? 2*2=4<=5. Yes. C[3]=2.
                # 4 (3) -> 6 (6)? 3*2=6<=6. Yes. C[4]=2.
                # 5 (5) -> 8 (8)? 5*2=10>8. -> 9 (9)? 10>9. -> 10 (11)? 10<=11. Yes. C[5]=10-5=5.
                # 6 (6) -> 10 (11)? 12>11. -> 11 (12)? 12<=12. Yes. C[6]=11-6=5.
                # 7 (6) -> 11 (12)? 12<=12. Yes. C[7]=11-7=4.
                #
                # For K=5, we need max(C[3]..C[7]) <= 10 - 5 = 5.
                # C values: 2, 2, 5, 5, 4. Max is 5.
                # 5 <= 5. True?
                # But we saw manually that i=2 failed (5 vs 9).
                # Why did the formula pass?
                # Formula: match_idx[L+i] <= R-K+1+i
                # For i=2 (L+2=5): match_idx[5] = 10.
                # RHS: 12-5+1+2 = 10.
                # 10 <= 10. It holds!
                # Wait, my manual check said A[10]=9.
                # Let's re-index carefully.
                # Input: 1 2 2 3 5 6 6 8 8 9 11 12 13
                # Idx:   1 2 3 4 5 6 7 8 9 10 11 12 13
                # Query 3 12: Indices 3 to 12.
                # Vals: A[3]=2, A[4]=3, A[5]=5, A[6]=6, A[7]=6, A[8]=8, A[9]=8, A[10]=9, A[11]=11, A[12]=12.
                # K=5.
                # Pairs: (3, 8), (4, 9), (5, 10), (6, 11), (7, 12).
                # Check (5, 10): A[5]=5, A[10]=9. 5*2=10 > 9. Fail.
                #
                # Where is the error in match_idx calculation?
                # A[5]=5. Target 10.
                # A[8]=8 (<10). A[9]=8 (<10). A[10]=9 (<10). A[11]=11 (>=10).
                # So match_idx[5] should be 11.
                # My manual trace above said 10 because I misread A[10] as 11? No, A[10] is 9.
                # So match_idx[5] = 11.
                # Then C[5] = 11 - 5 = 6.
                # Max C in [3..7] would be at least 6.
                # Condition: 6 <= 10 - 5 = 5. False.
                # So K=5 fails correctly.
                #
                # So the condition is indeed: K + max(C[L ... L+K-1]) <= R - L + 1.
                # Wait, derivation:
                # match_idx[L+i] <= R - K + 1 + i
                # C[L+i] + L + i <= R - K + 1 + i
                # C[L+i] + L <= R - K + 1
                # C[L+i] <= R - K + 1 - L
                # max_C <= (R - L + 1) - K
                # K + max_C <= R - L + 1.
                #
                # The previous code had:
                # val = max(L + M, maxC)
                # if (mid - 1 + val) <= R
                # This looks different.
                # L + M = L + (R-L+1)//2.
                # The term `mid - 1 + val` doesn't match `K + max_C <= Len`.
                #
                # Correct Check Function:
                # feasible if: mid + query_rmq(L, L+mid-1) <= (R - L + 1)
                
                maxC = query_rmq(L, L + mid - 1)
                if mid + maxC <= (R - L + 1):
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
