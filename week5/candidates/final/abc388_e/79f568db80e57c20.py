import sys

def solve():
    input = sys.stdin.read
    data = input().split()
    
    if not data:
        return
    
    n = int(data[0])
    a = list(map(int, data[1:]))
    
    # We want to maximize K pairs.
    # Strategy: Greedy approach.
    # Split the sorted array into two halves:
    # Left half (potential tops): indices 0 to n//2 - 1
    # Right half (potential bottoms): indices n//2 to n-1
    # Try to match the smallest available top with the smallest available bottom that satisfies the condition.
    
    left_end = n // 2
    right_start = n // 2
    
    i = 0  # pointer for left half (tops)
    j = right_start  # pointer for right half (bottoms)
    count = 0
    
    while i < left_end and j < n:
        if a[i] * 2 <= a[j]:
            # Valid pair found
            count += 1
            i += 1
            j += 1
        else:
            # Current bottom is too small for current top, try next larger bottom
            j += 1
            
    print(count)

if __name__ == '__main__':
    solve()
