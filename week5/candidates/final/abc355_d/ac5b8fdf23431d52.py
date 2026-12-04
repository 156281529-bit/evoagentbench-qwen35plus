import sys

def solve() -> None:
    input = sys.stdin.read
    data = input().split()
    
    if not data:
        return
    
    n = int(data[0])
    intervals = []
    
    idx = 1
    for _ in range(n):
        l = int(data[idx])
        r = int(data[idx+1])
        intervals.append((l, r))
        idx += 2
    
    # Sort intervals by their left endpoint
    intervals.sort(key=lambda x: x[0])
    
    # We need to count pairs (i, j) with i < j such that they intersect.
    # Since we sorted by l, for any pair (i, j) with i < j in the sorted list,
    # we have l_i <= l_j.
    # They intersect if l_j <= r_i.
    # So for each j, we need to count how many i < j satisfy r_i >= l_j.
    
    # Total pairs = N*(N-1)//2
    # Non-intersecting pairs (i, j) with i < j (in sorted order) are those where r_i < l_j.
    # Answer = Total pairs - Non-intersecting pairs
    
    # Let's count non-intersecting pairs directly.
    # For a fixed j, count i < j such that r_i < l_j.
    # We can maintain a sorted list of r_i for i < j and use binary search,
    # but that would be O(N log N) per step if not careful, leading to O(N^2 log N) worst case?
    # No, using a Fenwick tree or just sorting the r's separately?
    
    # Alternative approach:
    # Count non-intersecting pairs:
    # A pair (i, j) with i < j (in original indices? No, we redefined i<j based on sorted order)
    # Actually, the problem asks for pairs of original indices (i, j) with i < j.
    # But intersection is symmetric and independent of labeling.
    # The condition "i < j" in the problem statement just means unordered pairs counted once.
    # So we can sort the intervals arbitrarily and count all intersecting unordered pairs.
    # Sorting by l is fine. Then for any two intervals A and B in the sorted list (A comes before B),
    # they intersect if B.l <= A.r.
    # They do NOT intersect if B.l > A.r.
    # So we need to count pairs (A, B) with A appearing before B in sorted list such that A.r < B.l.
    
    # Let's extract all r values and sort them? No, we need to process in order of l.
    # As we iterate j from 0 to N-1:
    #   We want to count number of i < j such that r_i < l_j.
    #   If we keep the r_i's of processed intervals in a sorted structure, we can binary search.
    #   Inserting into a sorted list is O(N), total O(N^2). Too slow for N=5e5.
    
    # Better: Coordinate compression + Fenwick Tree? Or just sort the r's globally?
    # Notice: The condition r_i < l_j depends on the specific l_j.
    # But we are iterating j in increasing order of l_j.
    # The set of r_i for i < j is just the r values of the first j intervals in the sorted-by-l list.
    # We need to count how many of these are < l_j.
    
    # Idea: 
    # Create an array R containing r_i for all i, but we need to associate them with the order of l.
    # Actually, let's just collect all r_i from the sorted intervals into a list as we go? No.
    
    # Alternate efficient method:
    # Total pairs = N*(N-1)//2
    # Non-intersecting pairs = number of pairs (i, j) (with i, j being indices in sorted-by-l array, i < j) such that r_i < l_j.
    # Consider all endpoints. 
    # Actually, we can do this:
    # Sort intervals by l.
    # Also, create a separate list of all r values from the intervals, but we need to know which r corresponds to which position in the sorted-by-l list?
    # No, here's a trick:
    # The condition r_i < l_j for i < j (in sorted-by-l order).
    # Since the list is sorted by l, l_i <= l_j for i < j.
    # We want to count pairs (i, j) with i < j and r_i < l_j.
    # This is equivalent to: for each j, count i < j with r_i < l_j.
    # If we had the r_i's for i < j in a sorted array, we could use bisect_left.
    # To avoid O(N^2), we can use a Fenwick tree or Segment Tree over the values of r.
    # But r can be up to 1e9, so we need coordinate compression.
    
    # Steps for Fenwick Tree approach:
    # 1. Collect all r values and all l values? Actually, we only need to query for l_j and update with r_i.
    #    The values we care about are the r_i's and the l_j's. We can compress all distinct numbers that appear as l or r.
    #    Actually, we only need to compress the r_i's because we update with r_i and query for values < l_j.
    #    But l_j might not be in the set of r_i's. So we should compress all l and r together? 
    #    Or just compress all r_i's and then for a query l_j, find the rank of l_j in the sorted unique r's? 
    #    Actually, we can compress all endpoints (all l and all r) to be safe, but note:
    #    We update at position corresponding to r_i.
    #    We query for sum in [min_value, l_j - 1].
    #    So we need the coordinate space to include all r_i and all l_j.
    
    # However, there is a simpler O(N log N) without Fenwick tree:
    # Sort the intervals by l: (l_0, r_0), (l_1, r_1), ..., (l_{n-1}, r_{n-1})
    # Extract the r's into a separate list: R = [r_0, r_1, ..., r_{n-1}]
    # But note: the condition is i < j (in the sorted-by-l order) and r_i < l_j.
    # Now, sort the list R? No, because the index i matters (must be < j).
    
    # Let's try a different angle:
    # Count non-intersecting pairs:
    # Pair (A, B) does not intersect if A.r < B.l OR B.r < A.l.
    # Since we sorted by l, assume A.l <= B.l. Then non-intersection happens iff A.r < B.l.
    # So we only need to count pairs (i, j) with i < j (in sorted order) such that r_i < l_j.
    
    # How about: 
    # Create an array of events? 
    # Or: Sort the r_i's of the entire set? 
    # Consider: For a fixed j, we want count of i < j with r_i < l_j.
    # If we process j from 0 to n-1, and maintain a data structure of r_i's seen so far.
    # We need a dynamic structure that supports: add(r), count_less_than(x).
    # Fenwick tree with coordinate compression is perfect.
    
    # Coordinate compression:
    # Collect all r_i and all l_i? Actually, for queries we use l_j, for updates we use r_i.
    # We need to map values to ranks. The values we update are r_i, the values we query are l_j.
    # We can compress all distinct numbers that appear in any l or r.
    all_vals = set()
    for l, r in intervals:
        all_vals.add(l)
        all_vals.add(r)
    
    sorted_vals = sorted(all_vals)
    val_to_rank = {v: i+1 for i, v in enumerate(sorted_vals)} # 1-indexed for Fenwick
    m = len(sorted_vals)
    
    # Fenwick Tree implementation
    fenw = [0] * (m + 1)
    
    def update(idx: int, delta: int) -> None:
        while idx <= m:
            fenw[idx] += delta
            idx += idx & -idx
            
    def query(idx: int) -> int:
        s = 0
        while idx > 0:
            s += fenw[idx]
            idx -= idx & -idx
        return s
    
    non_intersecting = 0
    # Iterate through intervals sorted by l
    for j, (l_j, r_j) in enumerate(intervals):
        # Count number of i < j such that r_i < l_j
        # We need to query for values strictly less than l_j.
        # In our compressed coordinates, find the largest rank that is < l_j.
        # Since val_to_rank maps l_j to some rank R, we want sum of frequencies for ranks [1, R-1].
        # But note: there might be values between the actual numbers? 
        # Our compression includes all l and r, so if there is a value x < l_j, it must be in sorted_vals and have rank < rank(l_j).
        # However, what if l_j is the smallest? Then R=1, query(0)=0, correct.
        # But caution: we want r_i < l_j. 
        # The rank of l_j is R. Any value v < l_j will have rank < R? 
        # Yes, because sorted_vals is sorted. 
        # But what if there are multiple same values? Our set removes duplicates, so each distinct value has one rank.
        # If r_i = l_j, then r_i is not < l_j, so we don't count. 
        # So we want to query up to the rank corresponding to the largest value strictly less than l_j.
        # Since our compression has every distinct value, the rank of l_j is R, and the value immediately preceding l_j in sorted_vals (if exists) has rank R-1.
        # And any value < l_j must be <= that predecessor, so its rank is <= R-1.
        # Therefore, query(rank(l_j) - 1) gives exactly the count of r_i's that are < l_j.
        
        rank_l = val_to_rank[l_j]
        if rank_l > 1:
            cnt = query(rank_l - 1)
            non_intersecting += cnt
        else:
            # rank_l == 1, no value is strictly less than l_j
            pass
        
        # Add current r_j to Fenwick tree
        rank_r = val_to_rank[r_j]
        update(rank_r, 1)
    
    total_pairs = n * (n - 1) // 2
    intersecting_pairs = total_pairs - non_intersecting
    print(intersecting_pairs)

if __name__ == '__main__':
    solve()
