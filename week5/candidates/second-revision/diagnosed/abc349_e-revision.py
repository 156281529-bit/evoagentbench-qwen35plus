import sys
from functools import lru_cache

def solve():
    # Read input
    grid = []
    for _ in range(3):
        row = list(map(int, sys.stdin.readline().split()))
        grid.append(row)
    
    # Flatten grid to a list of 9 elements for easier indexing
    # Index mapping: (i, j) -> i*3 + j (0-indexed)
    values = tuple(grid[i][j] for i in range(3) for j in range(3))
    
    # Winning lines (indices in the flattened list)
    win_lines = (
        (0, 1, 2), (3, 4, 5), (6, 7, 8),
        (0, 3, 6), (1, 4, 7), (2, 5, 8),
        (0, 4, 8), (2, 4, 6)
    )
    
    def check_win(state, player):
        """Check if the given player has won by forming a line."""
        for line in win_lines:
            if all(state[idx] == player for idx in line):
                return True
        return False

    @lru_cache(maxsize=None)
    def minimax(state, turn):
        """
        Returns the outcome from the current state assuming optimal play.
        state: tuple of 9 integers (0: empty, 1: Takahashi, 2: Aoki)
        turn: 1 for Takahashi, 2 for Aoki (whose turn it is to move)
        
        Return value: 
          1 if Takahashi wins from this state.
          2 if Aoki wins from this state.
        """
        # Check if the previous move caused a win for the opponent of 'turn'
        prev_player = 3 - turn
        if check_win(state, prev_player):
            return prev_player
        
        # Check if board is full
        if all(x != 0 for x in state):
            score_t = sum(values[i] for i in range(9) if state[i] == 1)
            score_a = sum(values[i] for i in range(9) if state[i] == 2)
            return 1 if score_t > score_a else 2
        
        available_moves = [i for i in range(9) if state[i] == 0]
        
        if turn == 1: # Takahashi's turn
            # Try to find a move that leads to Takahashi winning
            for move in available_moves:
                new_state_list = list(state)
                new_state_list[move] = 1
                new_state = tuple(new_state_list)
                
                # If this move creates a win immediately, take it
                if check_win(new_state, 1):
                    return 1
                
                # Otherwise, recurse
                if minimax(new_state, 2) == 1:
                    return 1
            
            # If no move leads to a win, Aoki wins
            return 2
        else: # Aoki's turn
            # Try to find a move that leads to Aoki winning
            for move in available_moves:
                new_state_list = list(state)
                new_state_list[move] = 2
                new_state = tuple(new_state_list)
                
                if check_win(new_state, 2):
                    return 2
                
                if minimax(new_state, 1) == 2:
                    return 2
            
            # If no move leads to a win, Takahashi wins
            return 1

    initial_state = tuple([0] * 9)
    result = minimax(initial_state, 1)
    
    if result == 1:
        print("Takahashi")
    else:
        print("Aoki")

if __name__ == '__main__':
    solve()
