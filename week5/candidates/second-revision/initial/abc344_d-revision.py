import sys

def solve():
    input = sys.stdin.read().split()
    if not input:
        return
    
    iterator = iter(input)
    T = next(iterator)
    N = int(next(iterator))
    
    bags = []
    for _ in range(N):
        A = int(next(iterator))
        strings = []
        for _ in range(A):
            strings.append(next(iterator))
        bags.append(strings)
    
    len_T = len(T)
    # dp[i] = minimum cost to form prefix T[0:i]
    # Initialize with infinity, dp[0] = 0 (empty string costs 0)
    INF = float('inf')
    dp = [INF] * (len_T + 1)
    dp[0] = 0
    
    # Process each bag sequentially
    for i in range(N):
        # We need to update dp based on choices for bag i.
        # Since we can only use one string from bag i (or none), 
        # and the order of processing bags is fixed (1 to N),
        # we must ensure that when we update dp[j], we are using values from the previous stage (before bag i).
        # So we create a new_dp array or iterate carefully.
        # Actually, since we can choose to do nothing, the previous dp values carry over.
        # If we choose a string s from bag i, and we had formed T[0:k] previously,
        # then we can form T[0:k+len(s)] if T[k:k+len(s)] == s.
        # The cost increases by 1.
        # We must use the dp values from BEFORE considering bag i to avoid using multiple strings from the same bag.
        
        current_dp = dp[:]  # Copy current state (representing best cost using bags 0..i-1)
        
        for s in bags[i]:
            len_s = len(s)
            # Try to extend every possible prefix k
            for k in range(len_T - len_s + 1):
                if current_dp[k] == INF:
                    continue
                # Check if s matches T at position k
                if T[k:k+len_s] == s:
                    new_pos = k + len_s
                    if current_dp[k] + 1 < dp[new_pos]:
                        dp[new_pos] = current_dp[k] + 1
    
    if dp[len_T] == INF:
        print(-1)
    else:
        print(dp[len_T])

if __name__ == '__main__':
    solve()
