import sys

def solve():
    input = sys.stdin.read
    data = input().split()
    
    if not data:
        return
    
    iterator = iter(data)
    N = int(next(iterator))
    M = int(next(iterator))
    
    pull_tabs = []
    regular_cans = []
    openers = []
    
    for _ in range(N):
        t = int(next(iterator))
        x = int(next(iterator))
        if t == 0:
            pull_tabs.append(x)
        elif t == 1:
            regular_cans.append(x)
        else:
            openers.append(x)
    
    # Sort in descending order to pick the best ones first
    pull_tabs.sort(reverse=True)
    regular_cans.sort(reverse=True)
    openers.sort(reverse=True)
    
    # Precompute prefix sums for pull-tabs and regular cans
    prefix_pull = [0] * (len(pull_tabs) + 1)
    for i in range(len(pull_tabs)):
        prefix_pull[i+1] = prefix_pull[i] + pull_tabs[i]
        
    prefix_reg = [0] * (len(regular_cans) + 1)
    for i in range(len(regular_cans)):
        prefix_reg[i+1] = prefix_reg[i] + regular_cans[i]
    
    max_happiness = 0
    
    # Iterate over the number of openers we choose to take (k)
    max_openers_to_take = min(M, len(openers))
    
    current_capacity = 0
    
    for k in range(max_openers_to_take + 1):
        if k > 0:
            current_capacity += openers[k-1]
            
        slots_used_by_openers = k
        remaining_slots = M - slots_used_by_openers
        
        if remaining_slots < 0:
            continue
            
        # We need to choose 'remaining_slots' items from the pool of:
        # 1. Regular cans (up to current_capacity can be utilized)
        # 2. Pull-tab cans (always utilizable)
        #
        # Strategy:
        # Take the top 'current_capacity' regular cans (if available).
        # Take the top 'remaining_slots' pull-tabs (if available).
        # Merge these two lists and take the top 'remaining_slots' values overall.
        
        # Number of regular cans we can potentially use
        count_reg_available = min(current_capacity, len(regular_cans))
        
        # Candidates from regular cans
        reg_candidates = prefix_reg[count_reg_available]
        # We actually need the list of values to merge, but since we have prefix sums,
        # let's construct the logic differently to avoid O(N) slicing inside the loop.
        # Actually, slicing is O(K) where K is remaining_slots. Since sum of remaining_slots over loops isn't bounded nicely,
        # we should be careful. However, N is 2e5. Doing a merge sort or just concatenating and sorting 
        # inside the loop might be O(N^2) in worst case if not careful.
        # But note: k goes up to M. Inside, we do work proportional to remaining_slots.
        # Worst case: M=N/2, loop N/2 times, each time sorting N/2 items -> O(N^2). Too slow.
        
        # Optimization:
        # The set of candidates is: Top A regular cans + Top B pull-tabs.
        # We want the top S items from this union, where S = remaining_slots.
        # A = min(current_capacity, len(regular_cans))
        # B = min(remaining_slots, len(pull_tabs)) -- actually we can consider all pull tabs, but we only need top S.
        # Actually, we only care about the top S items from the combined list of:
        #   regular_cans[0:A] and pull_tabs[0:S] (since any pull tab beyond S won't be in top S if we already have S better ones? 
        #   Not exactly, but we definitely don't need more than S pull tabs).
        # So we have at most A + S items. A <= S (usually, unless capacity is huge, but then we cap by len(reg)).
        # Wait, A can be larger than S? No, because we can only pick S items total. 
        # If A > S, we only need to consider top S regular cans anyway.
        # So effective A = min(A, S).
        # Effective B = min(len(pull_tabs), S).
        # Total candidates <= 2*S.
        # Sorting 2*S items takes O(S log S).
        # Sum of S over all k? S = M - k. Sum_{k=0}^{M} (M-k) = O(M^2).
        # M <= 2e5. M^2 = 4e10. Too slow.
        
        # We need a faster way to get the sum of top S from two sorted arrays.
        # Two pointers approach!
        # We have two sorted lists (descending):
        # L1 = regular_cans[0 : min(current_capacity, len(regular_cans))]
        # L2 = pull_tabs[0 : min(remaining_slots, len(pull_tabs))] (actually we can just iterate pull_tabs as needed)
        # We need the sum of the largest 'remaining_slots' elements from L1 U L2.
        
        limit_reg = min(current_capacity, len(regular_cans))
        limit_pull = min(remaining_slots, len(pull_tabs)) # We never need more than remaining_slots from pull_tabs
        
        # Use two pointers to pick top 'remaining_slots'
        i, j = 0, 0
        count = 0
        current_sum = 0
        target = remaining_slots
        
        # To avoid re-scanning large arrays repeatedly, note that 'limit_reg' grows with k, 
        # but 'remaining_slots' shrinks. The structure changes every time.
        # However, the two-pointer scan is O(target). Target <= M.
        # Total complexity O(M^2). Still potentially too slow for 2e5?
        # Let's re-evaluate constraints. 2e5. O(M^2) is definitely TLE.
        
        # Is there an O(N log N) or O(N) approach?
        # Notice that as k increases, capacity increases, so we include more regular cans.
        # But remaining_slots decreases.
        # Maybe we can binary search the threshold value?
        # Or simply realize that in Python, merging two sorted lists partially is fast enough if implemented carefully?
        # No, worst case is still quadratic.
        
        # Alternative Idea:
        # Instead of iterating k, can we iterate the number of regular cans taken?
        # No, because capacity depends on which openers we pick.
        
        # Let's reconsider the "Two Pointers" cost.
        # In many competitive programming problems with N=2e5, O(N^2) is bad.
        # But is the test case weak or is there a property?
        # Actually, we can optimize the selection.
        # We want sum of top S from A (regular) and B (pull).
        # Since A and B are sorted, we can find the cutoff index using binary search?
        # We want to find a value V such that count(x >= V in A) + count(x >= V in B) >= S
        # and count(x > V) < S.
        # Then sum = sum(x >= V in A) + sum(x >= V in B) - (excess count)*V.
        # This can be done in O(log(MaxValue) * log(N)) or O(log N) if we binary search indices.
        # Given values up to 1e9, binary searching value is fine (60 iterations).
        # Inside check: bisect_right on regular_cans and pull_tabs.
        # regular_cans is sorted desc. We need count of elements >= V.
        # Since it's sorted desc, elements >= V are at the beginning.
        # We can use bisect on a reversed list or custom logic.
        # Actually, regular_cans is sorted descending.
        # We can create a helper function to get count and sum of elements >= V in O(log N).
        # Prefix sums allow O(1) sum once index is found.
        # Bisect module works on ascending. We can store negative values or use bisect_left with key (Py3.10+).
        # Assuming standard env, let's just implement binary search for index manually or negate values.
        # Negating values: store -x, sort ascending. Then >= V becomes <= -V.
        
        # Let's refactor data storage to support this optimization.
        pass

    # RE-WRITING THE SOLUTION WITH OPTIMIZED SELECTION
    
    # Re-parse and prepare negated lists for binary search compatibility with bisect module
    # Actually, let's just keep descending and write a simple bisect for descending or use negation.
    # Negation is easier with standard bisect.
    
    neg_pull = [-x for x in pull_tabs]
    neg_pull.sort() # Ascending: -large ... -small. Corresponds to large ... small original.
    
    neg_reg = [-x for x in regular_cans]
    neg_reg.sort()
    
    # Prefix sums for negated lists? No, we need sum of original values.
    # Keep original prefix sums: prefix_pull, prefix_reg (already computed for original sorted desc)
    # But wait, my previous prefix sums were for 'pull_tabs' sorted descending.
    # That is correct. prefix_pull[i] = sum of top i pull tabs.
    
    # Function to get sum of top 'cnt' items from a prefix array
    def get_sum(prefix, cnt):
        if cnt <= 0: return 0
        if cnt >= len(prefix): return prefix[-1]
        return prefix[cnt]

    # We need to select S items from Top A regular and Top B pull-tabs.
    # But actually, we can select from ALL regular (capped by capacity) and ALL pull-tabs.
    # Effectively, we have a virtual list: regular_cans[0...A-1] + pull_tabs[0...infinity]
    # We want top S.
    # Since both segments are sorted descending, we can binary search for the minimum value 'v' included.
    # Range of v: [0, 10^9].
    # Check(v): count items >= v in regular_cans (up to A) + count items >= v in pull_tabs.
    # If count >= S, then v is feasible (maybe too low). We want the largest v such that count >= S?
    # Actually we want the threshold where we take exactly S.
    # Standard technique: Binary search for the smallest value 'val' such that the number of elements >= val is <= S? 
    # No.
    # Let's find the largest value 'T' such that the count of elements > T is < S.
    # Then we take all elements > T, and fill the rest with elements == T.
    
    # However, doing this binary search (log 1e9 ~ 30 steps) inside the loop (2e5 iterations) -> 6e6 ops. Acceptable.
    
    import bisect
    
    # Helper to count and sum elements >= val in a descending sorted list, limited by max_count
    # List is sorted descending.
    # Elements >= val are at the start.
    # Find the first index where element < val.
    # Since list is descending, we can't use bisect directly easily without key.
    # Let's use the negated lists which are ascending.
    # Original: x. Negated: -x.
    # Condition: x >= val  =>  -x <= -val.
    # In neg_list (ascending), find rightmost index where element <= -val.
    # bisect_right returns insertion point after all elements <= -val.
    # So count = bisect.bisect_right(neg_list, -val).
    
    def count_and_sum_ge(neg_list, prefix_orig, val, limit):
        # Count elements in original list (represented by neg_list) that are >= val
        # But respect the 'limit' (max number of items we can take from this category)
        idx = bisect.bisect_right(neg_list, -val)
        # idx is the count of elements >= val in the whole list
        take = min(idx, limit)
        s = get_sum(prefix_orig, take)
        return take, s

    max_happiness = 0
    current_capacity = 0
    
    # Pre-calculate limits to avoid recomputing lengths
    len_reg = len(regular_cans)
    len_pull = len(pull_tabs)
    
    for k in range(max_openers_to_take + 1):
        if k > 0:
            current_capacity += openers[k-1]
        
        rem_slots = M - k
        if rem_slots < 0:
            continue
        if rem_slots == 0:
            if 0 > max_happiness: max_happiness = 0
            continue
            
        limit_reg = min(current_capacity, len_reg)
        # We don't strictly need a limit for pull_tabs other than availability, 
        # but logically we won't take more than rem_slots.
        
        # Binary search for the threshold value T
        # We want to find T such that we take all items > T, and some items == T to fill rem_slots.
        low = 0
        high = 10**9 + 1
        best_T = 0
        
        # Find the largest T such that count(> T) <= rem_slots? 
        # Actually, let's find the smallest T such that count(>= T) <= rem_slots? No.
        # We want to determine the cutoff.
        # Let's find the value V such that count(>= V) >= rem_slots and count(>= V+1) < rem_slots.
        # Then V is the minimum value included in our top rem_slots.
        
        low, high = 0, 10**9 + 1
        threshold = 0
        
        while low < high:
            mid = (low + high) // 2
            # Count items >= mid
            c1, _ = count_and_sum_ge(neg_reg, prefix_reg, mid, limit_reg)
            c2, _ = count_and_sum_ge(neg_pull, prefix_pull, mid, len_pull) # No specific limit other than len
            total_count = c1 + c2
            
            if total_count >= rem_slots:
                threshold = mid
                low = mid + 1
            else:
                high = mid
        
        # Now 'threshold' is the value such that count(>= threshold) >= rem_slots
        # and count(>= threshold+1) < rem_slots.
        # So we take all items > threshold, and fill the rest with items == threshold.
        
        count_gt, sum_gt = 0, 0
        # Calculate for > threshold (i.e., >= threshold + 1)
        next_val = threshold + 1
        c1_gt, s1_gt = count_and_sum_ge(neg_reg, prefix_reg, next_val, limit_reg)
        c2_gt, s2_gt = count_and_sum_ge(neg_pull, prefix_pull, next_val, len_pull)
        
        count_gt = c1_gt + c2_gt
        sum_gt = s1_gt + s2_gt
        
        needed = rem_slots - count_gt
        # These 'needed' items must have value == threshold.
        # But we must ensure we don't double count or assume availability incorrectly.
        # The count(>= threshold) includes those > threshold and those == threshold.
        # We know count(>= threshold) >= rem_slots.
        # So there are enough items with value == threshold to fill 'needed'.
        
        total_happiness = sum_gt + needed * threshold
        
        if total_happiness > max_happiness:
            max_happiness = total_happiness

    print(max_happiness)

if __name__ == '__main__':
    solve()
