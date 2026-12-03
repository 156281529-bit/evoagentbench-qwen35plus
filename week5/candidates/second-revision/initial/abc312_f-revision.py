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
    # prefix_pull[i] = sum of top i pull-tabs
    prefix_pull = [0] * (len(pull_tabs) + 1)
    for i in range(len(pull_tabs)):
        prefix_pull[i+1] = prefix_pull[i] + pull_tabs[i]
        
    # prefix_reg[i] = sum of top i regular cans
    prefix_reg = [0] * (len(regular_cans) + 1)
    for i in range(len(regular_cans)):
        prefix_reg[i+1] = prefix_reg[i] + regular_cans[i]
    
    max_happiness = 0
    
    # Iterate over the number of openers we choose to take (k)
    # k can range from 0 to min(M, len(openers))
    max_openers_to_take = min(M, len(openers))
    
    for k in range(max_openers_to_take + 1):
        # Calculate total capacity provided by k openers
        # We take the top k openers
        capacity = 0
        opener_sum = 0
        for i in range(k):
            capacity += openers[i]
            opener_sum += openers[i]
            
        slots_used_by_openers = k
        remaining_slots = M - slots_used_by_openers
        
        if remaining_slots < 0:
            continue
            
        # We can open at most 'capacity' regular cans.
        # But we are limited by the number of regular cans available and the remaining slots.
        # The number of regular cans we can effectively use is min(capacity, len(regular_cans), remaining_slots)
        # However, we also need to consider that we might fill the rest of the slots with pull-tabs.
        
        # Strategy:
        # We have 'remaining_slots' to fill with either regular cans (that we can open) or pull-tabs.
        # Regular cans only give value if opened. We have 'capacity' opens.
        # So we can take up to 'capacity' regular cans and get their value.
        # Any regular cans beyond 'capacity' give 0 value, so we shouldn't take them unless we have no other choice?
        # Actually, if we take a regular can and don't open it, it gives 0. 
        # Since pull-tabs always give positive value (X_i >= 1), we should never choose an unopenable regular can over a pull-tab.
        # So we will only take regular cans up to min(capacity, remaining_slots).
        # The rest of the remaining slots will be filled with pull-tabs.
        
        num_reg_to_take = min(capacity, len(regular_cans), remaining_slots)
        num_pull_to_take = remaining_slots - num_reg_to_take
        
        # Ensure we don't take more pull-tabs than available
        if num_pull_to_take > len(pull_tabs):
            # This case implies we wanted more pull-tabs than available.
            # But wait, if we run out of pull-tabs, could we have taken more regular cans?
            # No, because regular cans beyond capacity give 0.
            # And we already took max possible useful regular cans (limited by capacity and slots).
            # If we run out of pull-tabs, we just take all available pull-tabs and leave some slots empty?
            # Or rather, the constraint is we must pick exactly M items?
            # The problem says "obtaining M items". It doesn't say we must fill all slots with valuable items.
            # But if we run out of valuable items, we might be forced to pick items with 0 value.
            # However, since we want to maximize happiness, and we iterate through all valid combinations of opener counts,
            # the logic holds: we take the best available valuable items.
            # If num_pull_to_take > len(pull_tabs), it means we take all pull_tabs, and the rest of the slots 
            # (if any) would be filled with useless items (either unopenable regular cans or extra openers? No, we fixed k openers).
            # Actually, if we have leftover slots after taking all useful regular and all pull-tabs, 
            # we just fill them with whatever is left (value 0). The sum won't increase.
            # So we just cap num_pull_to_take at len(pull_tabs).
            num_pull_to_take = len(pull_tabs)
            
        current_happiness = opener_sum + prefix_reg[num_reg_to_take] + prefix_pull[num_pull_to_take]
        
        if current_happiness > max_happiness:
            max_happiness = current_happiness
            
    print(max_happiness)

if __name__ == '__main__':
    solve()
