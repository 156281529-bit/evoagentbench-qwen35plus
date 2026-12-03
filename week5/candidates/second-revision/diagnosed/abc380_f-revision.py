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
        
        for i in range(len(current_hand)):
            card_played = current_hand[i]
            
            if turn == 0:
                new_hand_t = list(hand_t)
                new_hand_t.pop(i)
                new_hand_a = hand_a
            else:
                new_hand_a = list(hand_a)
                new_hand_a.pop(i)
                new_hand_t = hand_t
            
            new_table_list = list(table) + [card_played]
            
            candidates = [x for x in new_table_list if x < card_played]
            unique_candidates = sorted(set(candidates))
            
            # Option: Take nothing
            final_table_no_take = tuple(sorted(new_table_list))
            if turn == 0:
                nh_t = tuple(new_hand_t)
                nh_a = new_hand_a
            else:
                nh_t = new_hand_t
                nh_a = tuple(new_hand_a)
            
            if not can_win(1 - turn, nh_t, nh_a, final_table_no_take):
                return True
            
            # Options: Take one candidate
            for val in unique_candidates:
                temp_table = new_table_list[:]
                temp_table.remove(val)
                
                if turn == 0:
                    nh_t_list = list(new_hand_t)
                    nh_t_list.append(val)
                    nh_t = tuple(sorted(nh_t_list))
                    nh_a = new_hand_a
                else:
                    nh_a_list = list(new_hand_a)
                    nh_a_list.append(val)
                    nh_a = tuple(sorted(nh_a_list))
                    nh_t = new_hand_t
                
                final_table_take = tuple(sorted(temp_table))
                
                if not can_win(1 - turn, nh_t, nh_a, final_table_take):
                    return True
        
        return False

    if can_win(0, A, B, C):
        print("Takahashi")
    else:
        print("Aoki")

if __name__ == '__main__':
    solve()
