import sys

def solve():
    input = sys.stdin.read
    data = input().split()
    
    if not data:
        return
    
    n = int(data[0])
    a = [int(x) for x in data[1:n+1]]
    
    # We need to simulate the process efficiently.
    # Let C_i(t) be the number of stones alien i has at time t (years passed).
    # Initially, C_i(0) = A_i.
    # Alien i becomes an adult at time t = i.
    # At time t (for t from 1 to N), alien t becomes an adult.
    # All adults (indices j <= t) who have at least one stone give 1 stone to alien t.
    # So, alien t receives count of {j <= t | C_j(t-1) >= 1}.
    # And each such j loses 1 stone.
    
    # Direct simulation is O(N^2) which is too slow for N=5*10^5.
    # We need a more efficient approach.
    
    # Let's analyze the net change for each alien.
    # Alien i starts with A_i.
    # Alien i gives away stones when they are an adult (time t >= i) and have stones.
    # Alien i receives stones when they become an adult (time t = i).
    
    # Let's track the number of stones each alien has.
    # Instead of simulating year by year, let's think about how many times each alien gives a stone.
    # Alien i gives a stone at time t (t >= i) if they have >= 1 stone just before time t.
    # This looks like we can use a difference array or a Fenwick tree / Segment tree, 
    # but the condition "has >= 1 stone" makes it dynamic.
    
    # Alternative idea:
    # Let's process the events in order.
    # We maintain the current number of stones for each alien.
    # But updating all adults every year is slow.
    
    # Let's reframe:
    # Total stones given to alien i at time i is the number of adults j (j <= i) with C_j(i-1) > 0.
    # Then, for each such j, C_j decreases by 1.
    # Alien i's stone count becomes C_i(i-1) + (number of givers).
    # Note: C_i(i-1) = A_i because alien i hasn't received anything yet and hasn't given anything (not adult).
    # Actually, alien i is not adult until time i, so they don't give before time i.
    # So C_i(i-1) = A_i.
    # Thus, C_i(i) = A_i + (number of j <= i such that C_j(i-1) > 0).
    # Then for j < i, if C_j(i-1) > 0, then C_j(i) = C_j(i-1) - 1.
    
    # We need to track how many times each alien gives a stone.
    # Let G_j be the total number of stones alien j gives away over the entire process.
    # Alien j can only give stones at times t = j, j+1, ..., N.
    # At each such time t, alien j gives a stone if their current stone count > 0.
    # The current stone count of alien j at time t-1 is:
    #   A_j - (number of times j gave stones before time t) + (stones received? No, j only receives at time j)
    # Wait, alien j only receives stones at time j (when they become adult).
    # So for t > j, alien j's stone count is:
    #   (A_j + stones_received_at_time_j) - (number of times j gave stones from time j to t-1)
    # But note: at time j, alien j becomes adult. The giving happens AFTER they become adult? 
    # The problem says: "When someone becomes an adult ... every adult ... gives ... to the alien who has just become an adult."
    # So at time j, alien j becomes adult, then immediately adults (including j if they have stones?) give to j.
    # Does alien j give to themselves? 
    # "every adult who has at least one stone gives exactly one stone ... to the alien who has just become an adult"
    # If alien j has stones at the moment they become adult, do they give to themselves?
    # Let's check Sample 1.
    # Initial: [5, 0, 9, 3]
    # Year 1: Alien 1 becomes adult. Adults: {1}. C_1(0)=5>0, so alien 1 gives to alien 1? 
    # But sample output after 1 year is still [5, 0, 9, 3]. 
    # The sample explanation says: "After 1 year, (C_1, C_2, C_3, C_4) = (5, 0, 9, 3)."
    # This implies no change. Why?
    # Maybe the set of adults who give does NOT include the one who just became adult?
    # Or maybe the timing is: first they become adult, then others give? 
    # Let's read carefully: "every adult who has at least one stone gives ... to the alien who has just become an adult."
    # If alien 1 becomes adult at year 1, then the set of adults is {1}. 
    # If alien 1 has 5 stones, they would give 1 to themselves -> 5-1+1=5. So no net change.
    # That matches sample.
    # Year 2: Alien 2 becomes adult. Adults: {1, 2}. 
    # C_1(1)=5>0, C_2(1)=0. So only alien 1 gives to alien 2.
    # C_1 becomes 4, C_2 becomes 0+1=1.
    # State: [4, 1, 9, 3]. Matches sample.
    # Year 3: Alien 3 becomes adult. Adults: {1, 2, 3}.
    # C_1(2)=4>0, C_2(2)=1>0, C_3(2)=9>0. All three give to alien 3.
    # C_1: 4->3, C_2: 1->0, C_3: 9+3=12? 
    # But sample says: [3, 0, 11, 3]. 
    # Wait, sample says C_3 becomes 11, not 12.
    # Why? 
    # Let's re-read sample explanation:
    # After 3 years: (3, 0, 11, 3).
    # Previous state: (4, 1, 9, 3).
    # Alien 3 receives from adults with stones. 
    # If alien 3 gives to themselves, then:
    # Givers: 1 (4>0), 2 (1>0), 3 (9>0). Count=3.
    # C_3 = 9 + 3 = 12. But sample says 11.
    # So alien 3 does NOT give to themselves? 
    # Or maybe the giving happens before they are considered to have the stones they start with?
    # Actually, the problem says: "the i-th alien ... will become an adult exactly i years later."
    # And "When someone becomes an adult ... every adult ... gives ... to the alien who has just become an adult."
    # Perhaps the newly adult alien is not included in the set of givers? 
    # Let's test that hypothesis.
    # Year 1: Alien 1 becomes adult. Givers: adults before this event? Only alien 1 is adult now. 
    # If newly adult is excluded, then no givers. C_1 remains 5. Matches.
    # Year 2: Alien 2 becomes adult. Adults already: {1}. New adult: 2 (excluded from givers).
    # Givers: {1} (C_1=5>0). So alien 1 gives to 2.
    # C_1=4, C_2=0+1=1. Matches.
    # Year 3: Alien 3 becomes adult. Existing adults: {1, 2}. New adult 3 excluded.
    # Givers: 1 (C_1=4>0), 2 (C_2=1>0). Count=2.
    # C_1=3, C_2=0, C_3=9+2=11. Matches sample!
    # Year 4: Alien 4 becomes adult. Existing adults: {1,2,3}. New adult 4 excluded.
    # Current state: [3, 0, 11, 3].
    # Givers: 1 (3>0), 2 (0 not), 3 (11>0). Count=2.
    # C_1=2, C_2=0, C_3=10, C_4=3+2=5. Matches sample [2, 0, 10, 5].
    
    # So the rule is: when alien i becomes adult at time i, the givers are the aliens j < i (who are already adults) 
    # that have at least one stone. Alien i does not give to themselves.
    
    # Therefore:
    # For each i from 1 to N:
    #   Let S_i = number of j < i such that C_j(i-1) > 0.
    #   Then C_i(i) = A_i + S_i.
    #   For each j < i with C_j(i-1) > 0, C_j(i) = C_j(i-1) - 1.
    #   For j > i, no change until their turn.
    
    # We need to compute the final state after N years.
    # Note: after time N, no more events. So we need C_i(N) for all i.
    # For alien i, after time i, they may continue to give stones in subsequent years (i+1, ..., N) 
    # if they still have stones.
    
    # How many times does alien j give stones?
    # Alien j starts giving at time j+1 (because at time j, they are the new adult and don't give).
    # They give at time t (t > j) if C_j(t-1) > 0.
    # The number of stones alien j has at time t-1 is:
    #   initial_A_j + (received at time j) - (given from time j+1 to t-1)
    # But received at time j = S_j = count of k < j with C_k(j-1) > 0.
    # Let R_j = S_j.
    # So C_j(j) = A_j + R_j.
    # Then for t from j+1 to N:
    #   If C_j(t-1) > 0, then C_j(t) = C_j(t-1) - 1, and they give one stone at time t.
    #   Else, C_j(t) = 0, and they give nothing.
    # So the total number of stones alien j gives is min(C_j(j), N - j).
    # Because they have C_j(j) stones at time j, and there are (N - j) opportunities to give (times j+1 to N).
    # Each time they give, they lose 1 stone. They stop when they run out.
    # So total given by j = min(A_j + R_j, N - j).
    # And the final stones for alien j = (A_j + R_j) - min(A_j + R_j, N - j) = max(0, A_j + R_j - (N - j)).
    
    # But R_j depends on the state of aliens k < j at time j-1.
    # Specifically, R_j = count of k < j such that C_k(j-1) > 0.
    # And C_k(j-1) = (A_k + R_k) - (number of times k gave from time k+1 to j-1).
    # The number of times k gave from time k+1 to j-1 is min(A_k + R_k, (j-1) - k).
    # So C_k(j-1) = (A_k + R_k) - min(A_k + R_k, j - 1 - k) = max(0, A_k + R_k - (j - 1 - k)).
    # Therefore, R_j = count of k < j such that max(0, A_k + R_k - (j - 1 - k)) > 0
    #               = count of k < j such that A_k + R_k - (j - 1 - k) > 0
    #               = count of k < j such that A_k + R_k + k + 1 > j.
    
    # Let D_k = A_k + R_k + k + 1.
    # Then R_j = count of k < j such that D_k > j.
    # And note: R_j is needed to compute D_j = A_j + R_j + j + 1.
    # So we have a dependency: to compute R_j, we need D_k for k < j, and then we can compute D_j.
    
    # Algorithm:
    # Initialize an array D of size N+1 (1-indexed for convenience, but we'll use 0-indexed in code).
    # We'll process j from 0 to N-1 (0-indexed, so alien i corresponds to index i-1 in 0-indexed).
    # Let's switch to 0-indexed:
    #   Aliens 0 to N-1.
    #   Alien i becomes adult at time i+1? 
    #   Problem: "i-th alien ... becomes an adult exactly i years later." 
    #   Input: A_1 ... A_N. So alien 1 (index0) becomes adult at year 1.
    #   In 0-indexed: alien i (0<=i<N) becomes adult at year i+1.
    #   But our derivation above used 1-indexed: alien j becomes adult at time j.
    #   Let's stick to 1-indexed in logic and convert to 0-indexed in code.
    #   Alternatively, redefine:
    #     Let i be 0-indexed (0 to N-1).
    #     Alien i becomes adult at time t = i+1.
    #     Givers for alien i are aliens k < i (0-indexed) that are already adults (so k became adult at time k+1 <= i) 
    #        and have stones at time i (just before alien i becomes adult).
    #     Time when we evaluate for alien i: just before time i+1, i.e., at time i.
    #     For alien k (k < i), they became adult at time k+1.
    #     From time k+1 to time i, there are i - (k+1) + 1? 
    #        Events happen at times: k+2, k+3, ..., i+1? 
    #        Actually, alien k gives at times t where t > k+1 (since at time k+1, they are new adult and don't give).
    #        The next event is time k+2, then k+3, ... up to time i+1 (when alien i becomes adult, but alien k gives BEFORE alien i receives? 
    #        Actually, at time i+1, alien i becomes adult, then givers (which are adults with stones) give to i.
    #        The givers are evaluated at the state just before the giving, i.e., at time i+1-.
    #        How many times has alien k given by time i+1-? 
    #        Alien k gives at times: k+2, k+3, ..., i+1? 
    #        But at time i+1, the giving happens to alien i, so alien k gives at time i+1 as well (if they have stones).
    #        However, for the condition of whether alien k gives to alien i, we care about the state of alien k JUST BEFORE time i+1.
    #        That state is after all events up to time i.
    #        Alien k became adult at time k+1. 
    #        Then they had opportunities to give at times: k+2, k+3, ..., i+1? 
    #        But wait, the event at time i+1 is the one where alien i becomes adult and receives. 
    #        The giving by alien k to alien i happens at time i+1, and the condition is based on alien k's stones at the start of time i+1 (before giving).
    #        How many times has alien k given prior to time i+1? 
    #        They gave at times: k+2, k+3, ..., i. (Because time i+1 is the current event, and they haven't given yet at this event).
    #        Number of times = i - (k+1) = i - k - 1.
    #        So stones of alien k at start of time i+1 = (A_k + R_k) - min(A_k + R_k, i - k - 1).
    #        Condition for giving: > 0  => A_k + R_k - (i - k - 1) > 0  => A_k + R_k + k + 1 > i.
    #        But note: i here is the time index? 
    #        Actually, in 0-indexed:
    #          Alien i (0-indexed) becomes adult at year i+1.
    #          We are computing R_i = number of k < i such that alien k has stones at the moment alien i becomes adult.
    #          Condition: A_k + R_k - (number of gives by k from time k+2 to time i+1 excluding the current give) > 0.
    #          The number of gives by k before the current event (at time i+1) is the number of events from time k+2 to time i.
    #          That is: i - (k+1) = i - k - 1.
    #          So condition: A_k + R_k - (i - k - 1) > 0  => A_k + R_k + k + 1 > i.
    #        But note: i is the current alien index (0-indexed), and the time of event is i+1.
    #        However, the condition uses i (the index) directly? 
    #        Let me check with sample 1 (0-indexed):
    #          N=4, A = [5,0,9,3]
    #          i=0: R_0 = 0 (no k<0). D_0 = A_0 + R_0 + 0 + 1 = 5+0+1=6.
    #          i=1: R_1 = count of k<1 (k=0) such that D_0 > 1? -> 6>1 -> true. So R_1=1.
    #                D_1 = 0+1+1+1=3.
    #          i=2: R_2 = count of k<2 (k=0,1) such that D_k > 2.
    #                D_0=6>2 -> yes, D_1=3>2 -> yes. So R_2=2.
    #                D_2 = 9+2+2+1=14.
    #          i=3: R_3 = count of k<3 such that D_k>3.
    #                D_0=6>3, D_1=3>3? no, D_2=14>3. So k=0,2 -> R_3=2.
    #                D_3 = 3+2+3+1=9.
    #          Now, final stones for alien i: 
    #             total_given_i = min(A_i + R_i, N - 1 - i)   ??? 
    #          How many opportunities to give for alien i?
    #          Alien i becomes adult at time i+1.
    #          They can give at times: i+2, i+3, ..., N. (Because the last event is at time N, when alien N-1 becomes adult? 
    #          Actually, there are N aliens, events at times 1,2,...,N.
    #          Alien i (0-indexed) becomes adult at time i+1.
    #          Then they can give at events times: i+2, i+3, ..., N. 
    #          Number of events = N - (i+1) = N - i - 1.
    #          So total_given_i = min(A_i + R_i, N - i - 1).
    #          Final stones = (A_i + R_i) - total_given_i = max(0, A_i + R_i - (N - i - 1)).
    #
    #          For sample1:
    #            i=0: A0+R0=5, opportunities = 4-0-1=3 -> given=min(5,3)=3, final=5-3=2.
    #            i=1: A1+R1=1, opportunities=4-1-1=2 -> given=min(1,2)=1, final=0.
    #            i=2: A2+R2=11, opportunities=4-2-1=1 -> given=min(11,1)=1, final=10.
    #            i=3: A3+R3=5, opportunities=4-3-1=0 -> given=0, final=5.
    #          Result: [2,0,10,5] -> matches.
    #
    #        So the plan:
    #          We need to compute R_i for i=0 to N-1, where R_i = count of k < i such that D_k > i, 
    #          and D_k = A_k + R_k + k + 1.
    #          Then final[i] = max(0, A_i + R_i - (N - i - 1)).
    #
    #        How to compute R_i efficiently?
    #          We process i from 0 to N-1.
    #          At step i, we want to count the number of k < i with D_k > i.
    #          We can maintain a data structure that stores D_k for k < i, and supports:
    #             - Insertion of D_i after computing R_i.
    #             - Query: count of values > i.
    #          Since i increases by 1 each time, and we only add one value per step, we can use a Fenwick tree or segment tree.
    #          But note: D_k can be as large as (max_A + N + N) ~ 5e5 + 5e5 + 5e5 = 1.5e6, and N up to 5e5.
    #          We can coordinate compress or use a Fenwick tree over the range of possible D_k.
    #          Alternatively, note that we are querying for values > i, and i goes from 0 to N-1.
    #          We can use a Fenwick tree that covers the range [0, max_D]. 
    #          Max_D: A_i <= 500000, R_i <= i (at most i givers), k <= N-1, so D_k <= 500000 + 500000 + 500000 + 1 ~ 1.5e6.
    #          We can set the size of Fenwick tree to 2000000 to be safe.
    #
    #        Steps:
    #          Let MAX_VAL = 2000000 (or 1500000+some buffer).
    #          Initialize Fenwick tree (Binary Indexed Tree) of size MAX_VAL+1.
    #          R = [0]*N
    #          D = [0]*N
    #          For i in range(N):
    #             R_i = query_count_greater_than(i)   # count of D_k (for k<i) that are > i
    #             D_i = A[i] + R_i + i + 1
    #             update_Fenwick(D_i, +1)   # add one occurrence of D_i
    #          Then compute final stones.
    #
    #        How to implement query_count_greater_than(x) in Fenwick tree?
    #          Total elements so far = i (since we are at step i, and we've added i elements? Actually, we haven't added D_i yet, so total = i)
    #          Count of values <= x = query(x)
    #          Count of values > x = total_elements - query(x)
    #          But note: at step i, we have processed k=0 to i-1, so total_elements = i.
    #
    #        Implementation of Fenwick tree (1-indexed internally).
    #
    #        Constraints: N up to 500000, so O(N log(max_D)) is acceptable.

    MAX_VAL = 2000000  # sufficient since max D_i <= 500000 + 500000 + 500000 + 1 = 1500001
    fenw = [0] * (MAX_VAL + 2)  # 1-indexed, so size MAX_VAL+2 to cover index MAX_VAL+1

    def fenw_update(idx, delta):
        # idx is 0-indexed in our value space, but we map to 1-indexed for fenw
        # We'll let the fenw tree cover [0, MAX_VAL] -> mapped to [1, MAX_VAL+1]
        i = idx + 1
        while i <= MAX_VAL + 1:
            fenw[i] += delta
            i += i & -i

    def fenw_query(idx):
        # returns sum from 0 to idx (inclusive)
        if idx < 0:
            return 0
        if idx > MAX_VAL:
            idx = MAX_VAL
        i = idx + 1
        s = 0
        while i > 0:
            s += fenw[i]
            i -= i & -i
        return s

    # We'll store R and D as we go
    R = [0] * n
    # We don't really need to store D array, but we need to update fenw with D_i
    # Process each alien
    for i in range(n):
        # Count number of k < i such that D_k > i
        # total elements so far = i
        # count(<= i) = fenw_query(i)
        # count(> i) = i - fenw_query(i)
        count_le = fenw_query(i)
        r_i = i - count_le
        R[i] = r_i
        
        d_i = a[i] + r_i + i + 1
        # Update fenw with d_i
        if d_i <= MAX_VAL:
            fenw_update(d_i, 1)
        else:
            # Should not happen by our estimation, but if it does, we cap? 
            # Actually, we set MAX_VAL=2000000, and d_i <= 1500001, so safe.
            fenw_update(MAX_VAL, 1)  # or handle error, but we assume safe

    # Compute final stones
    result = []
    for i in range(n):
        total_stones = a[i] + R[i]
        opportunities = n - i - 1  # number of times they can give (from time i+2 to time n)
        if opportunities < 0:
            opportunities = 0
        given = min(total_stones, opportunities)
        final_stones = total_stones - given
        result.append(str(final_stones))
    
    print(" ".join(result))

solve()
