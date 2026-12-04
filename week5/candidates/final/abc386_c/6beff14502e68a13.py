import sys

def solve():
    input = sys.stdin.read
    data = input().split()
    
    if len(data) < 3:
        return
    
    k = int(data[0])
    s = data[1]
    t = data[2]
    
    # Since K=1, we only need to check if the edit distance is <= 1.
    # The allowed operations are insert, delete, replace.
    # This is exactly the Levenshtein distance with cost 1 for each operation.
    
    n = len(s)
    m = len(t)
    
    # If the length difference is greater than 1, we need at least 2 operations (insertions/deletions)
    if abs(n - m) > 1:
        print("No")
        return
    
    # If strings are identical
    if s == t:
        print("Yes")
        return
    
    # Case 1: Lengths are equal -> Only replacement is possible (exactly 1 char different)
    if n == m:
        diff_count = 0
        for i in range(n):
            if s[i] != t[i]:
                diff_count += 1
                if diff_count > 1:
                    print("No")
                    return
        # If we reach here, diff_count is exactly 1 because s != t
        print("Yes")
        return
    
    # Case 2: Lengths differ by 1 -> Only insertion or deletion is possible
    # Ensure s is the shorter string and t is the longer string for simplicity
    if n > m:
        s, t = t, s
        n, m = m, n
    
    # Now n = m - 1. We need to check if we can insert one char into s to get t.
    # This is equivalent to checking if s is a subsequence of t with exactly one character skipped in t.
    i = 0  # pointer for s
    j = 0  # pointer for t
    diff_found = False
    
    while i < n and j < m:
        if s[i] == t[j]:
            i += 1
            j += 1
        else:
            if diff_found:
                # More than one difference found
                print("No")
                return
            diff_found = True
            j += 1  # Skip the extra character in t (simulating insertion into s)
    
    # If we reached the end of s, and either:
    # 1. We also reached the end of t (last char matched, diff was earlier)
    # 2. Or we are at the last char of t (diff is the last char)
    # In both cases, it's valid as long as we didn't find more than 1 diff.
    # The loop condition handles most cases. 
    # If i == n, we have matched all of s. 
    # If j == m, we have consumed all of t.
    # Since m = n + 1, if i == n, j can be n or n+1.
    # If j == n, it means the last char of t was the inserted one (diff_found might be false if loop ended naturally, but actually if i=n and j=n, then we haven't processed the last char of t yet? No, loop ends when i<n or j<m fails).
    
    # Let's re-verify the logic after loop:
    # If we exited because i == n:
    #   Then we matched all chars of s.
    #   The remaining chars in t must be exactly 1 (since m = n+1).
    #   If diff_found is True, we already skipped one char, so j should be m.
    #   If diff_found is False, we haven't skipped any, so the last char of t is the insertion.
    #   In either case, it's valid.
    
    # If we exited because j == m (and i < n):
    #   This implies we ran out of t before matching all s.
    #   But since m = n+1, this can only happen if we skipped a char and still didn't match?
    #   Actually, if j==m, then we processed all t. If i < n, then we failed to match some s chars.
    #   This would mean more than 1 operation needed.
    
    if i == n:
        print("Yes")
    else:
        print("No")

if __name__ == '__main__':
    solve()
