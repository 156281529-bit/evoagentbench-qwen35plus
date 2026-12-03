import sys
from functools import lru_cache

def solve():
    input_data = sys.stdin.read().split()
    if not input_data:
        return
    
    iterator = iter(input_data)
    try:
        N = int(next(iterator))
        M = int(next(iterator))
        L = int(next(iterator))
        
        A = tuple(sorted(int(next(iterator)) for _ in range(N)))
        B = tuple(sorted(int(next(iterator)) for _ in range(M)))
        C = tuple(sorted(int(next(iterator)) for _ in range(L)))
    except StopIteration:
        return

    @lru_cache(maxsize=None)
    def can_win(turn, hand_t, hand_a, table):
        if turn == 0:
            current_hand = hand_t
        else:
            current_hand = hand_a
            
        if len(current_hand) == 0:
            return False
        
        for i, card_played in enumerate(current_hand):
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
            
            candidates = [x for x in new_table_list if x < card_played]
            
            moves_leading_to_lose_for_opponent = False
            
            # Option 1: Take nothing
            final_table = tuple(sorted(new_table_list))
            if not can_win(1 - turn, new_hand_t, new_hand_a, final_table):
                moves_leading_to_lose_for_opponent = True
            
            if not moves_leading_to_lose_for_opponent and candidates:
                unique_candidates = sorted(set(candidates))
                
                for val in unique_candidates:
                    temp_table = new_table_list[:]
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
        
        return False

    if can_win(0, A, B, C):
        print("Takahashi")
    else:
        print("Aoki")

if __name__ == '__main__':
    solve()
