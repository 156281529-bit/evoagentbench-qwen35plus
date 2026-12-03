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
    dp = [INF] * (len_T + 1)
    dp[0] = 0
    
    for i in range(N):
        current_dp = dp[:]
        for s in bags[i]:
            len_s = len(s)
            for k in range(len_T - len_s + 1):
                if current_dp[k] == INF:
                    continue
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
