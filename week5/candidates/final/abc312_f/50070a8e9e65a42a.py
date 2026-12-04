import sys

def solve():
    input = sys.stdin.read
    data = input().split()
    
    if not data:
        return
    
    iterator = iter(data)
    try:
        N = int(next(iterator))
        M = int(next(iterator))
    except StopIteration:
        return
    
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

    # Precompute prefix sums for openers to quickly get sum of top k
    prefix_opener = [0] * (len(openers) + 1)
    for i in range(len(openers)):
        prefix_opener[i+1] = prefix_opener[i] + openers[i]
    
    max_happiness = 0
    
    # Iterate over the number of openers we choose to take (k)
    max_openers_to_take = min(M, len(openers))
    
    # We also need to consider cases where we take fewer than M items that provide value,
    # but the problem requires obtaining exactly M items.
    # The strategy is:
    # 1. Choose k openers (0 <= k <= min(M, len(openers))).
    # 2. These k openers provide a total capacity C = sum(top k openers).
    # 3. We have M - k slots left for other items.
    # 4. From regular cans, we can effectively use at most C of them. 
    #    So we take min(C, len(regular_cans), M-k) best regular cans.
    # 5. Fill the remaining slots with best pull-tabs.
    # 6. If we still have slots left after using all valuable pull-tabs and openable regular cans,
    #    we fill them with useless items (value 0), which doesn't affect the sum.
    
    for k in range(max_openers_to_take + 1):
        capacity = prefix_opener[k]
        slots_used_by_openers = k
        remaining_slots = M - slots_used_by_openers
        
        if remaining_slots < 0:
            continue
            
        # Number of regular cans we can take and open
        num_reg_to_take = min(capacity, len(regular_cans), remaining_slots)
        
        # Remaining slots after taking regular cans
        slots_for_pull = remaining_slots - num_reg_to_take
        
        # Number of pull-tabs we can take
        num_pull_to_take = min(slots_for_pull, len(pull_tabs))
        
        current_happiness = prefix_opener[k] + prefix_reg[num_reg_to_take] + prefix_pull[num_pull_to_take]
        
        if current_happiness > max_happiness:
            max_happiness = current_happiness
            
    print(max_happiness)

if __name__ == '__main__':
    solve()
