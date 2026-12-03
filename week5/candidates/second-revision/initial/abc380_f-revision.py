import sys
from functools import lru_cache

def solve():
    input_data = sys.stdin.read().split()
    if not input_data:
        return
    
    iterator = iter(input_data)
    N = int(next(iterator))
    M = int(next(iterator))
    L = int(next(iterator))
    
    A = tuple(sorted(int(next(iterator)) for _ in range(N)))
    B = tuple(sorted(int(next(iterator)) for _ in range(M)))
    C = tuple(sorted(int(next(iterator)) for _ in range(L)))
    
    # Since N+M+L <= 12, we can use bitmask DP or memoization with tuples.
    # State: (turn, hand_T, hand_A, table)
    # turn: 0 for Takahashi, 1 for Aoki
    # hands and table are sorted tuples of integers.
    
    @lru_cache(maxsize=None)
    def can_win(turn, hand_t, hand_a, table):
        if turn == 0:
            current_hand = hand_t
        else:
            current_hand = hand_a
            
        if len(current_hand) == 0:
            return False # Cannot move, so lose
        
        # Try all possible moves
        for i, card_played in enumerate(current_hand):
            # New hand without the played card
            if turn == 0:
                new_hand_t_list = list(hand_t)
                new_hand_t_list.pop(i)
                new_hand_t = tuple(new_hand_t_list)
                new_hand_a = hand_a
            else:
                new_hand_a_list = list(hand_a)
                new_hand_a_list.pop(i)
                new_hand_a = tuple(new_hand_a_list)
                new_hand_t = hand_t
            
            new_table_list = list(table)
            new_table_list.append(card_played)
            
            # Check possible cards to take back
            # "if there is a card on the table with a number less than the number on the card he just played, 
            # he may take one such card from the table into his hand."
            
            # The table now includes the card just played.
            # We need to find cards in new_table_list that are < card_played.
            # Note: The card just played is also in the table now, but it's not < itself.
            
            candidates = [x for x in new_table_list if x < card_played]
            
            # Options: either take nothing, or take one of the candidates.
            # If candidates is empty, only option is to take nothing.
            
            moves_leading_to_lose_for_opponent = False
            
            # Option 1: Take nothing
            final_table = tuple(sorted(new_table_list))
            if turn == 0:
                next_hand_t = new_hand_t
                next_hand_a = new_hand_a
            else:
                next_hand_t = new_hand_t
                next_hand_a = new_hand_a
            
            if not can_win(1 - turn, next_hand_t, next_hand_a, final_table):
                moves_leading_to_lose_for_opponent = True
            
            if not moves_leading_to_lose_for_opponent and candidates:
                # Option 2: Take one candidate
                # To avoid duplicate states, we should consider unique values or indices?
                # Since cards with same value are indistinguishable in terms of game logic (only value matters),
                # we can iterate over unique values in candidates.
                unique_candidates = sorted(set(candidates))
                
                for val in unique_candidates:
                    # Remove one instance of val from new_table_list
                    temp_table = new_table_list[:]
                    # Remove first occurrence of val
                    temp_table.remove(val)
                    
                    if turn == 0:
                        next_hand_t_list = list(new_hand_t)
                        next_hand_t_list.append(val)
                        next_hand_t = tuple(sorted(next_hand_t_list))
                        next_hand_a = new_hand_a
                    else:
                        next_hand_a_list = list(new_hand_a)
                        next_hand_a_list.append(val)
                        next_hand_a = tuple(sorted(next_hand_a_list))
                        next_hand_t = new_hand_t
                    
                    final_table = tuple(sorted(temp_table))
                    
                    if not can_win(1 - turn, next_hand_t, next_hand_a, final_table):
                        moves_leading_to_lose_for_opponent = True
                        break
            
            if moves_leading_to_lose_for_opponent:
                return True
        
        # If no move leads to a win (i.e., all moves lead to opponent winning)
        return False

    if can_win(0, A, B, C):
        print("Takahashi")
    else:
        print("Aoki")

solve()
