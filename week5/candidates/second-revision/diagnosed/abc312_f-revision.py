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
    
    # Precompute prefix sums for openers
    prefix_opener = [0] * (len(openers) + 1)
    for i in range(len(openers)):
        prefix_opener[i+1] = prefix_opener[i] + openers[i]
    
    max_happiness = 0
    
    # Iterate over the number of openers we choose to take (k)
    max_openers_to_take = min(M, len(openers))
    
    for k in range(max_openers_to_take + 1):
        # Total capacity provided by top k openers
        capacity = prefix_opener[k]
        
        slots_used_by_openers = k
        remaining_slots = M - slots_used_by_openers
        
        if remaining_slots < 0:
            continue
            
        # Number of regular cans we can effectively use is limited by:
        # 1. The total opening capacity
        # 2. The number of available regular cans
        # 3. The remaining slots we have to fill
        num_reg_to_take = min(capacity, len(regular_cans), remaining_slots)
        
        # Fill the rest of the slots with pull-tabs
        num_pull_to_take = remaining_slots - num_reg_to_take
        
        # We cannot take more pull-tabs than available
        if num_pull_to_take > len(pull_tabs):
            num_pull_to_take = len(pull_tabs)
        
        # Calculate happiness
        # Openers themselves do not give happiness directly, they enable regular cans.
        # The problem statement says:
        # T=0: happiness X_i
        # T=1: happiness X_i IF opened
        # T=2: can opener, no direct happiness mentioned, just utility.
        # So opener_sum should NOT be added to happiness.
        
        current_happiness = prefix_reg[num_reg_to_take] + prefix_pull[num_pull_to_take]
        
        if current_happiness > max_happiness:
            max_happiness = current_happiness
            
    print(max_happiness)

if __name__ == '__main__':
    solve()
