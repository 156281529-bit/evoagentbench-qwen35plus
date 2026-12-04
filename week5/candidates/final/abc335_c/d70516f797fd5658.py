import sys

def solve():
    input = sys.stdin.read
    data = input().split()
    
    iterator = iter(data)
    N = int(next(iterator))
    Q = int(next(iterator))
    
    # We will store the history of the head's positions.
    # Initially, part i is at (i, 0).
    # So at time t=0 (before any moves), the head (part 1) is at (1, 0).
    # At time t=1, the head moves, and part 2 moves to where part 1 was at t=0.
    # In general, at current time T, part p is at the position where the head was at time T - (p - 1).
    # If T - (p - 1) < 0, it means the part hasn't been affected by any moves yet, 
    # so it remains at its initial position: (p, 0).
    
    # Let's store the head positions in a list.
    # history[0] = (1, 0) (initial position)
    # history[t] = position of head after t moves.
    
    history_x = [1]
    history_y = [0]
    
    current_x = 1
    current_y = 0
    
    output_lines = []
    
    for _ in range(Q):
        type_query = next(iterator)
        
        if type_query == '1':
            C = next(iterator)
            if C == 'R':
                current_x += 1
            elif C == 'L':
                current_x -= 1
            elif C == 'U':
                current_y += 1
            elif C == 'D':
                current_y -= 1
            
            history_x.append(current_x)
            history_y.append(current_y)
            
        else:
            p = int(next(iterator))
            t = len(history_x) - 1  # Current time (number of moves made so far)
            target_time = t - (p - 1)
            
            if target_time < 0:
                # The part is still in its initial position
                # Initial position of part p is (p, 0)
                ans_x = p
                ans_y = 0
            else:
                ans_x = history_x[target_time]
                ans_y = history_y[target_time]
            
            output_lines.append(f"{ans_x} {ans_y}")
    
    print('\n'.join(output_lines))

if __name__ == '__main__':
    solve()
