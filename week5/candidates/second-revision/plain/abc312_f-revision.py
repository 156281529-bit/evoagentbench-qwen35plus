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
    
    # We also need to know the total capacity if we take top k openers.
    # Since openers are sorted descending, taking top k gives max capacity for that count?
    # Wait, capacity is sum of X_i for chosen openers. To maximize capacity for a fixed count k,
    # we should indeed pick the ones with largest X_i. So sorting openers descending is correct.
    
    current_capacity = 0
    
    for k in range(max_openers_to_take + 1):
        if k > 0:
            current_capacity += openers[k-1]
        
        slots_used_by_openers = k
        remaining_slots = M - slots_used_by_openers
        
        if remaining_slots < 0:
            continue
            
        # Number of regular cans we can effectively use is limited by:
        # 1. The total capacity of the openers we picked (current_capacity)
        # 2. The number of regular cans available (len(regular_cans))
        # 3. The remaining slots we have to fill (remaining_slots)
        num_reg_to_take = min(current_capacity, len(regular_cans), remaining_slots)
        
        num_pull_to_take = remaining_slots - num_reg_to_take
        
        # If we need more pull-tabs than available, we cap it.
        # The remaining slots (if any) will be filled with items that give 0 happiness
        # (either unopenable regular cans or we just don't get extra happiness).
        # Since we want max happiness, we just take all available pull-tabs.
        if num_pull_to_take > len(pull_tabs):
            num_pull_to_take = len(pull_tabs)
        
        # Calculate happiness:
        # Openers themselves give happiness equal to their X_i? 
        # Re-reading problem: "If T_i = 2, the i-th item is a can opener; it can be used against at most X_i cans."
        # It does NOT say you get happiness X_i for obtaining a can opener.
        # It says:
        # T=0: get happiness X_i
        # T=1: get happiness X_i IF opened
        # T=2: can be used against X_i cans. No mention of happiness from the opener itself.
        #
        # Let's re-read Sample 1 explanation carefully.
        # "If you obtain the 1-st, 2-nd, 5-th, and 7-th items..."
        # 1st: (0, 6) -> happiness 6
        # 2nd: (0, 6) -> happiness 6
        # 5th: (1, 15) -> regular can, needs opener.
        # 7th: (2, 10) -> can opener, capacity 10.
        # "use the 7-th item ... against the 5-th item, you will get a happiness of 6 + 6 + 15 = 27."
        # The opener (7th item, X=10) did NOT contribute 10 to the happiness sum.
        # So openers contribute 0 happiness directly. They only enable regular cans.
        #
        # My previous code added `opener_sum` to `current_happiness`. That is WRONG.
        # Correct logic: happiness = sum(pull_tabs_taken) + sum(regular_cans_taken_and_opened).
        # Openers add 0 to the sum directly.
        
        current_happiness = prefix_reg[num_reg_to_take] + prefix_pull[num_pull_to_take]
        
        if current_happiness > max_happiness:
            max_happiness = current_happiness
            
    print(max_happiness)

if __name__ == '__main__':
    solve()
