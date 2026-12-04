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
    
    # We need to choose one position from each list such that max(p1, p2, p3) is minimized.
    # Since we can press buttons at different times, the total time is the maximum of the chosen times.
    # However, we cannot simply take the minimum index from each list because the indices might be the same,
    # and we need distinct stopping times if the indices are the same? 
    # Wait, the problem says: "For each non-negative integer t, Takahashi can either choose and press one button or do nothing".
    # This means at any specific time t, he can stop AT MOST ONE reel.
    # So if two reels need to stop at the same time t (because their target index mod M is the same), 
    # one of them must wait for the next occurrence (t + M).
    
    # Let's generate possible stopping times for each reel for digit d.
    # For a reel with positions [p0, p1, ...], the possible stopping times are p0, p0+M, p0+2M, ...
    # But since we want the minimum total time, we only need to consider the first few occurrences.
    # Specifically, since there are 3 reels, in the worst case, we might need to shift two of them by M.
    # So for each reel, we consider the first 3 occurrences (original + 2 shifts).
    
    times1 = [p + k * M for p in pos1 for k in range(3)]
    times2 = [p + k * M for p in pos2 for k in range(3)]
    times3 = [p + k * M for p in pos3 for k in range(3)]
    
    # Now try all combinations of one time from each list
    for t1 in times1:
        for t2 in times2:
            for t3 in times3:
                # Check if all times are distinct (since we can only press one button per second)
                if t1 == t2 or t2 == t3 or t1 == t3:
                    continue
                
                current_max = max(t1, t2, t3)
                if current_max < ans:
                    ans = current_max

if ans == float('inf'):
    print(-1)
else:
    print(ans)
