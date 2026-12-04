import sys

def solve():
    input = sys.stdin.read
    data = input().split()
    
    if not data:
        return
    
    n = int(data[0])
    a = [int(x) for x in data[1:]]
    
    MOD = 10**8
    
    # Sort the array to efficiently count pairs where A_i + A_j >= MOD
    a.sort()
    
    total_sum = 0
    
    # Calculate sum of all A_i * (N-1) because each A_i appears in (N-1) pairs
    # Sum_{i<j} (A_i + A_j) = (N-1) * Sum(A_i)
    sum_a = sum(a)
    total_sum = sum_a * (n - 1)
    
    # Now subtract MOD for every pair where A_i + A_j >= MOD
    # We need to count the number of pairs (i, j) with i < j such that A_i + A_j >= MOD
    
    count_overflow = 0
    left = 0
    right = n - 1
    
    while left < right:
        if a[left] + a[right] >= MOD:
            # If a[left] + a[right] >= MOD, then for all k from left to right-1,
            # a[k] + a[right] >= MOD (since array is sorted)
            # The number of such pairs with this specific 'right' is (right - left)
            count_overflow += (right - left)
            right -= 1
        else:
            # If a[left] + a[right] < MOD, then a[left] is too small to form an overflow
            # with any element up to a[right]. We move left forward.
            left += 1
            
    total_sum -= count_overflow * MOD
    
    print(total_sum)

if __name__ == '__main__':
    solve()
