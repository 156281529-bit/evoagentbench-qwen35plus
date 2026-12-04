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
    
    # Precompute prefix sums for openers as well, since their X_i contributes to happiness directly
    prefix_opener = [0] * (len(openers) + 1)
    for i in range(len(openers)):
        prefix_opener[i+1] = prefix_opener[i] + openers[i]
    
    max_happiness = 0
    
    # Iterate over the number of openers we choose to take (k)
    max_openers_to_take = min(M, len(openers))
    
    # Calculate cumulative capacity as we iterate k to avoid O(N^2)
    current_capacity = 0
    
    for k in range(max_openers_to_take + 1):
        if k > 0:
            current_capacity += openers[k-1]
            
        slots_used_by_openers = k
        remaining_slots = M - slots_used_by_openers
        
        if remaining_slots < 0:
            continue
            
        # Number of regular cans we can effectively use is limited by:
        # 1. The total capacity of the chosen openers
        # 2. The number of available regular cans
        # 3. The remaining slots we have to fill
        num_reg_to_take = min(current_capacity, len(regular_cans), remaining_slots)
        
        # Fill the rest of the remaining slots with pull-tabs
        num_pull_to_take = remaining_slots - num_reg_to_take
        
        # Cap pull-tabs by availability
        if num_pull_to_take > len(pull_tabs):
            num_pull_to_take = len(pull_tabs)
            # If we can't fill all remaining slots with pull-tabs, 
            # we might need to reduce regular cans to fit more pull-tabs?
            # No, because regular cans are sorted descending, so taking fewer regular cans
            # to take more pull-tabs would only make sense if pull_tabs have higher values.
            # But we already took the best regular cans up to the limit.
            # Actually, if we run out of pull-tabs, we just leave those slots empty (or rather, 
            # we couldn't fill them, so the count is just what we could take).
            # The logic holds: we take as many best regular cans as allowed, then as many best pull-tabs as allowed.
            # If we still have slots left but no items, that's fine (though constraints say M <= N, so we should always be able to fill M items if we consider all types together, 
            # but here we fixed k openers, so maybe we can't fill M if there aren't enough pull+reg? 
            # But note: total items = len(pull) + len(reg) + len(opener) >= M.
            # If we picked k openers, then remaining items available = len(pull) + len(reg).
            # We need to pick M-k items from them.
            # If len(pull) + len(reg) < M-k, then this k is invalid? 
            # But since total N >= M, and we picked k from openers, the rest N-k >= M-k, so len(pull)+len(reg) = N - len(openers) >= N - k >= M - k? 
            # Not necessarily: because len(openers) might be greater than k. 
            # Actually: total items = P + R + O = N.
            # We choose k openers (k <= O). Then available non-openers = P + R.
            # We need to choose M - k items from P + R.
            # Since P + R = N - O, and we know N >= M, but N - O might be < M - k if O is large and k is small.
            # Example: N=5, M=5, O=5, k=0 -> need 5 from P+R=0 -> impossible.
            # So we must ensure that num_reg_to_take + num_pull_to_take == remaining_slots? 
            # But our calculation: num_reg_to_take = min(cap, R, rem), num_pull = rem - num_reg.
            # Then if num_pull > P, we set num_pull = P, so total taken = num_reg + P.
            # This might be < remaining_slots. That means we cannot form a valid selection of M items with exactly k openers? 
            # But the problem requires obtaining exactly M items.
            # Therefore, if num_reg_to_take + min(remaining_slots - num_reg_to_take, len(pull_tabs)) < remaining_slots, 
            # then this k is not feasible? 
            # However, note: we are allowed to pick ANY M items. If we pick k openers, we must pick M-k from others. 
            # If there aren't enough others, then we cannot pick exactly k openers and M-k others. 
            # So we should skip such k? 
            # But wait: the problem says "obtain M items". It doesn't force us to use the opener's capacity fully. 
            # However, if we pick an opener, it counts as one item. 
            # The constraint is: we must pick exactly M items. 
            # So if with k openers, the maximum number of non-opener items we can pick is P+R, and if P+R < M-k, then we cannot pick k openers. 
            # Therefore, we must have: k + min(M-k, P+R) = M? -> only if P+R >= M-k. 
            # So condition: if (len(pull_tabs) + len(regular_cans)) < remaining_slots, then this k is invalid. 
            # Let's add that check.
            pass
        
        # Check if we can actually fill the remaining slots
        if num_pull_to_take < (remaining_slots - num_reg_to_take):
            # This means we don't have enough pull-tabs to fill the rest, and we already took max possible regular cans.
            # So total items we can take with k openers is k + num_reg_to_take + len(pull_tabs) < M.
            # Thus, this k is not feasible for forming exactly M items.
            continue
            
        # Calculate total happiness:
        # Sum of values of chosen openers + Sum of values of opened regular cans + Sum of values of pull-tabs
        current_happiness = prefix_opener[k] + prefix_reg[num_reg_to_take] + prefix_pull[num_pull_to_take]
        
        if current_happiness > max_happiness:
            max_happiness = current_happiness
            
    print(max_happiness)

if __name__ == '__main__':
    solve()
