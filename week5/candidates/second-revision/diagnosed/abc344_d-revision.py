import sys

def solve():
    input_data = sys.stdin.read().split()
    if not input_data:
        return
    
    iterator = iter(input_data)
    try:
        T = next(iterator)
        N = int(next(iterator))
    except StopIteration:
        return
    
    bags = []
    for _ in range(N):
        try:
            A = int(next(iterator))
            strings = []
            for _ in range(A):
                strings.append(next(iterator))
            bags.append(strings)
        except StopIteration:
            break
    
    len_T = len(T)
    INF = float('inf')
    # dp[i] represents the minimum cost to form the prefix T[0:i]
    dp = [INF] * (len_T + 1)
    dp[0] = 0
    
    # Process each bag sequentially
    for i in range(N):
        # Create a copy of the current dp state to ensure we only use one string from the current bag
        # or none. Updates must be based on the state before processing this bag.
        prev_dp = dp[:]
        
        for s in bags[i]:
            len_s = len(s)
            # Iterate through all possible starting positions k
            for k in range(len_T - len_s + 1):
                if prev_dp[k] == INF:
                    continue
                
                # Check if the string s matches the substring of T starting at k
                if T[k:k+len_s] == s:
                    new_pos = k + len_s
                    if prev_dp[k] + 1 < dp[new_pos]:
                        dp[new_pos] = prev_dp[k] + 1
    
    if dp[len_T] == INF:
        print(-1)
    else:
        print(dp[len_T])

if __name__ == '__main__':
    solve()
