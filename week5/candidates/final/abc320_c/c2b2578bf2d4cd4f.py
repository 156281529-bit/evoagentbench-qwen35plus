# Read input
M = int(input())
S1 = input()
S2 = input()
S3 = input()

ans = float('inf')

# Try each digit 0-9
for d in '0123456789':
    # Find positions where digit d appears in each reel
    pos1 = [i for i in range(M) if S1[i] == d]
    pos2 = [i for i in range(M) if S2[i] == d]
    pos3 = [i for i in range(M) if S3[i] == d]
    
    # If digit d doesn't appear in all three reels, skip it
    if not pos1 or not pos2 or not pos3:
        continue
    
    # We need to choose one position from each list (p1, p2, p3) such that
    # the maximum of these values is minimized.
    # Since we can press buttons at different times, the time when the last reel stops
    # determines the total time. However, we cannot simply take the minimum index from each.
    # We must consider combinations where indices might be larger to allow synchronization.
    # But wait, the problem says: "Press the button ... exactly t seconds".
    # The displayed character is S_i[(t % M)].
    # So if we want to display d from reel i, we must press at time t such that t % M == index_of_d.
    # The earliest such time for a specific index k is just k itself.
    # Can we press the same button multiple times? No, "stop" implies once.
    # The goal is to find t1, t2, t3 such that S1[t1%M] == S2[t2%M] == S3[t3%M] == d.
    # And we want to minimize max(t1, t2, t3).
    # For a fixed target index k1 in reel 1, k2 in reel 2, k3 in reel 3 (where S[k] == d),
    # the earliest times we can achieve these are t1=k1, t2=k2, t3=k3.
    # Is it possible to wait longer? Yes, t = k + n*M. But that only increases the time.
    # So for a specific combination of indices (k1, k2, k3), the minimal time is max(k1, k2, k3).
    # We need to iterate over ALL combinations of valid indices for the digit d, not just the minimums.
    
    for k1 in pos1:
        for k2 in pos2:
            for k3 in pos3:
                time_needed = max(k1, k2, k3)
                if time_needed < ans:
                    ans = time_needed

if ans == float('inf'):
    print(-1)
else:
    print(ans)
