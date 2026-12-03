import sys

def solve():
    input = sys.stdin.read
    data = input().split()
    
    if not data:
        return
    
    N = int(data[0])
    S = data[1]
    
    # Map Aoki's move to the move Takahashi needs to play to WIN
    # If Aoki plays 'R', Takahashi needs 'P' to win.
    # If Aoki plays 'P', Takahashi needs 'S' to win.
    # If Aoki plays 'S', Takahashi needs 'R' to win.
    win_map = {'R': 'P', 'P': 'S', 'S': 'R'}
    
    # We want to maximize wins.
    # Condition 1: Takahashi never loses. This means for each game i, 
    # Takahashi's move T[i] must either beat S[i] or tie with S[i].
    # Condition 2: T[i] != T[i+1] for all i.
    
    # Let's define the "ideal" move for Takahashi at each step to win.
    # ideal[i] = win_map[S[i]]
    # If Takahashi plays ideal[i], he wins.
    # If he plays S[i], he ties (and doesn't lose).
    # Any other move would result in a loss, which is forbidden.
    # So at each step i, Takahashi has exactly two choices:
    # 1. Play ideal[i] (Win)
    # 2. Play S[i] (Tie)
    # Note: ideal[i] and S[i] are always different because one beats the other.
    
    # We need to select a sequence of moves T[0...N-1] such that:
    # T[i] is either ideal[i] or S[i]
    # T[i] != T[i+1]
    # The number of indices where T[i] == ideal[i] is maximized.
    
    # This can be solved with Dynamic Programming.
    # Let dp[i][0] = max wins up to index i if T[i] = ideal[i] (Win at i)
    # Let dp[i][1] = max wins up to index i if T[i] = S[i] (Tie at i)
    
    # Base case (i=0):
    # dp[0][0] = 1 (We chose to win)
    # dp[0][1] = 0 (We chose to tie)
    
    # Transitions for i > 0:
    # To calculate dp[i][0] (T[i] = ideal[i]):
    #   We could have come from T[i-1] = ideal[i-1] IF ideal[i-1] != ideal[i]
    #   We could have come from T[i-1] = S[i-1]       IF S[i-1] != ideal[i]
    #   dp[i][0] = 1 + max(valid previous states)
    
    # To calculate dp[i][1] (T[i] = S[i]):
    #   We could have come from T[i-1] = ideal[i-1] IF ideal[i-1] != S[i]
    #   We could have come from T[i-1] = S[i-1]     IF S[i-1] != S[i]
    #   dp[i][1] = 0 + max(valid previous states)
    
    # Since N can be up to 2*10^5, O(N) is required.
    
    # Initialize DP variables for the previous step
    # prev_win: max wins ending with a Win at previous step
    # prev_tie: max wins ending with a Tie at previous step
    
    # Step 0
    prev_win = 1
    prev_tie = 0
    
    for i in range(1, N):
        curr_ideal = win_map[S[i]]
        curr_tie_move = S[i]
        
        prev_ideal = win_map[S[i-1]]
        prev_tie_move = S[i-1]
        
        # Calculate current state values
        # Option 1: Current move is Ideal (Win)
        candidates_win = []
        # Check transition from previous Win
        if prev_ideal != curr_ideal:
            candidates_win.append(prev_win)
        # Check transition from previous Tie
        if prev_tie_move != curr_ideal:
            candidates_win.append(prev_tie)
        
        curr_win = 1 + (max(candidates_win) if candidates_win else -float('inf'))
        
        # Option 2: Current move is Tie (S[i])
        candidates_tie = []
        # Check transition from previous Win
        if prev_ideal != curr_tie_move:
            candidates_tie.append(prev_win)
        # Check transition from previous Tie
        if prev_tie_move != curr_tie_move:
            candidates_tie.append(prev_tie)
            
        curr_tie = 0 + (max(candidates_tie) if candidates_tie else -float('inf'))
        
        # Update for next iteration
        prev_win = curr_win
        prev_tie = curr_tie
        
    print(max(prev_win, prev_tie))

if __name__ == '__main__':
    solve()
