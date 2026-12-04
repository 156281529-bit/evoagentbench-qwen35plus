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
        # 3. The remaining slots we have to fill (we can't take more regular cans than slots left)
        num_reg_to_take = min(current_capacity, len(regular_cans), remaining_slots)
        
        # Fill the rest of the remaining slots with pull-tabs
        # We have 'remaining_slots' total slots for items that give happiness (regular or pull-tab).
        # We used 'num_reg_to_take' for regular cans.
        # So we can use (remaining_slots - num_reg_to_take) for pull-tabs.
        num_pull_to_take = remaining_slots - num_reg_to_take
        
        # Cap pull-tabs by availability
        if num_pull_to_take > len(pull_tabs):
            num_pull_to_take = len(pull_tabs)
            
        # Calculate total happiness:
        # Sum of values of opened regular cans + Sum of values of pull-tabs
        # Note: Openers themselves do NOT contribute their X_i to happiness directly.
        # Their X_i is only a capacity limit.
        current_happiness = prefix_reg[num_reg_to_take] + prefix_pull[num_pull_to_take]
        
        if current_happiness > max_happiness:
            max_happiness = current_happiness
            
    print(max_happiness)

if __name__ == '__main__':
    solve()
