import sys
from itertools import combinations

def solve():
    # Read input
    grid = []
    for _ in range(3):
        row = list(map(int, sys.stdin.readline().split()))
        grid.append(row)
    
    # Flatten grid to a list of 9 elements for easier indexing
    # Index mapping: (i, j) -> i*3 + j (0-indexed)
    values = [grid[i][j] for i in range(3) for j in range(3)]
    
    # Winning lines (indices in the flattened list)
    # Rows: 0,1,2; 3,4,5; 6,7,8
    # Cols: 0,3,6; 1,4,7; 2,5,8
    # Diagonals: 0,4,8; 2,4,6
    win_lines = [
        (0, 1, 2), (3, 4, 5), (6, 7, 8),
        (0, 3, 6), (1, 4, 7), (2, 5, 8),
        (0, 4, 8), (2, 4, 6)
    ]
    
    # Memoization for minimax
    # State: tuple of 9 elements. 
    # 0: empty, 1: Takahashi (Red), 2: Aoki (Blue)
    memo = {}

    def check_win(state, player):
        """Check if the given player has won by forming a line."""
        target = player
        for line in win_lines:
            if all(state[idx] == target for idx in line):
                return True
        return False

    def is_full(state):
        return all(x != 0 for x in state)

    def minimax(state, turn):
        """
        Returns the outcome from the current state assuming optimal play.
        turn: 1 for Takahashi, 2 for Aoki.
        Return value: 
          1 if Takahashi wins from this state.
          2 if Aoki wins from this state.
        """
        state_key = (state, turn)
        if state_key in memo:
            return memo[state_key]
        
        # Check if the previous move caused a win
        # Note: The problem says "After each operation... check".
        # So we check if the board currently has a winning line for the player who just moved.
        # However, in our recursion, 'turn' is the player WHOSE TURN IT IS NOW.
        # So the previous player was (3 - turn).
        prev_player = 3 - turn
        
        if check_win(state, prev_player):
            return prev_player
        
        if is_full(state):
            # Calculate scores
            score_t = sum(values[i] for i in range(9) if state[i] == 1)
            score_a = sum(values[i] for i in range(9) if state[i] == 2)
            if score_t > score_a:
                return 1
            else:
                return 2
        
        # Generate moves
        available_moves = [i for i in range(9) if state[i] == 0]
        
        best_result = None
        
        if turn == 1: # Takahashi wants to maximize his chance (result == 1)
            # If any move leads to Takahashi winning, he chooses it.
            # Otherwise, he tries to force a draw? No, problem guarantees someone wins.
            # He will choose a move that results in 1 if possible.
            # If all moves lead to 2, then he loses.
            
            can_win = False
            for move in available_moves:
                new_state_list = list(state)
                new_state_list[move] = 1
                new_state = tuple(new_state_list)
                
                # Immediate win check after move
                if check_win(new_state, 1):
                    can_win = True
                    break
                
                res = minimax(new_state, 2)
                if res == 1:
                    can_win = True
                    break
            
            if can_win:
                best_result = 1
            else:
                best_result = 2
        else: # Aoki (turn == 2)
            # Aoki wants result == 2
            can_win = False
            for move in available_moves:
                new_state_list = list(state)
                new_state_list[move] = 2
                new_state = tuple(new_state_list)
                
                if check_win(new_state, 2):
                    can_win = True
                    break
                
                res = minimax(new_state, 1)
                if res == 2:
                    can_win = True
                    break
            
            if can_win:
                best_result = 2
            else:
                best_result = 1
        
        memo[state_key] = best_result
        return best_result

    initial_state = tuple([0] * 9)
    result = minimax(initial_state, 1)
    
    if result == 1:
        print("Takahashi")
    else:
        print("Aoki")

if __name__ == '__main__':
    solve()
