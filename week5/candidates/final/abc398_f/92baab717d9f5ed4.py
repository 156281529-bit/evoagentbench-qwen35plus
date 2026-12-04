import sys

def solve():
    s = sys.stdin.readline().strip()
    n = len(s)
    if n == 0:
        print("")
        return
    
    # We need to find the longest suffix of s that is a palindrome.
    # Actually, we need the longest prefix of s such that s[0:i] + ... forms a palindrome?
    # No, the problem asks for the shortest palindrome having S as a prefix.
    # This means we are looking for the smallest string T such that S + T is a palindrome.
    # If S + T is a palindrome, then (S + T)[::-1] == S + T.
    # Let P = S + T. P is a palindrome. S is a prefix of P.
    # To minimize the length of P, we need to maximize the overlap between the suffix of S and the reverse of the prefix of S?
    # Actually, we want to find the longest suffix of S which is a palindrome? No.
    # Let's rephrase: We want to append the minimum number of characters to the end of S to make it a palindrome.
    # The resulting string will be S + X, where X is the reverse of some prefix of S.
    # Specifically, if we can find the longest suffix of S that is a palindrome, say S[i:], then we only need to prepend the reverse of S[:i] to the front? 
    # Wait, the problem says "S as its prefix". So we cannot add characters to the front. We must add to the back.
    # So we are looking for the smallest k such that S + reverse(S[:k]) is a palindrome?
    # Let the result be P = S + Y. Since P is a palindrome, P = P[::-1].
    # S + Y = (S + Y)[::-1] = Y[::-1] + S[::-1].
    # This implies S is a prefix of Y[::-1] + S[::-1].
    # Actually, the standard approach for "shortest palindrome by appending characters" is:
    # Find the longest suffix of S that is a palindrome? No.
    # Find the longest prefix of S such that the rest of the string can be mirrored?
    # Let's look at the examples.
    # S = "ABC". Result "ABCBA". Here we appended "BA". "BA" is reverse("AB"). 
    # The part "A" is the longest prefix of S such that S starts with it and the remaining part "BC" ... no.
    # Let's try: We want S + X to be a palindrome. X should be minimal.
    # This is equivalent to finding the longest suffix of S that matches a prefix of reverse(S)?
    # Or rather, find the largest k such that S[0:k] == reverse(S)[n-k:n]? No.
    # Let's consider the string T = S + '#' + reverse(S).
    # We want to find the longest proper prefix of T that is also a suffix of T?
    # Actually, we want to find the longest suffix of S which is a palindrome? 
    # If S = "TREE", output "TREERT". 
    # S = "TREE". Reverse = "EERT".
    # If we append "RT", we get "TREERT". "RT" is reverse("TR").
    # The part "EE" in the middle is a palindrome? "EE" is a palindrome. 
    # The structure is: S = A + B, where B is a palindrome. Then the shortest palindrome starting with S is A + B + reverse(A).
    # Wait, if B is a palindrome, then A + B + reverse(A) is a palindrome.
    # And S = A + B is a prefix.
    # To minimize the total length, we need to maximize the length of B.
    # So we need to find the longest suffix of S that is a palindrome.
    # Let's check "ABC". Suffixes: "C" (pal), "BC" (no), "ABC" (no). Longest pal suffix is "C".
    # Then A = "AB", B = "C". Result = "AB" + "C" + "BA" = "ABCBA". Correct.
    # Check "TREE". Suffixes: "E" (pal), "EE" (pal), "REE" (no), "TREE" (no). Longest pal suffix is "EE".
    # Then A = "TR", B = "EE". Result = "TR" + "EE" + "RT" = "TREERT". Correct.
    # Check "Z". Suffix "Z" is pal. A="", B="Z". Result "Z". Correct.
    
    # So the problem reduces to: Find the longest suffix of S that is a palindrome.
    # Let this suffix start at index i (0-based). So S[i:] is a palindrome.
    # We want the smallest i.
    # Then the answer is S + reverse(S[:i]).
    
    # How to find the longest palindromic suffix efficiently?
    # Constraints: |S| <= 500,000. O(N^2) is too slow.
    # We can use KMP algorithm logic.
    # Construct a string P = S + '#' + reverse(S).
    # Compute the prefix function (pi array) for P.
    # The value pi[len(P)-1] will give the length of the longest proper prefix of P that is also a suffix of P.
    # Let R = reverse(S). P = S + '#' + R.
    # A suffix of P is a suffix of R. A prefix of P is a prefix of S.
    # If a prefix of S matches a suffix of R, that means S[0:k] == R[n-k:n].
    # But R[n-k:n] is reverse(S)[n-k:n] which corresponds to reverse(S[0:k])?
    # Let's trace:
    # R = reverse(S). R[j] = S[n-1-j].
    # Suffix of R of length k: R[n-k ... n-1].
    # This corresponds to S[0 ... k-1] reversed?
    # R[n-k] = S[k-1], R[n-k+1] = S[k-2], ..., R[n-1] = S[0].
    # So the suffix of R of length k is reverse(S[0:k]).
    # If prefix of S (length k) equals suffix of R (length k), then:
    # S[0:k] == reverse(S[0:k]). This means S[0:k] is a palindrome.
    # This finds the longest PREFIX of S that is a palindrome.
    # But we need the longest SUFFIX of S that is a palindrome.
    
    # Let's adjust. We want longest suffix of S that is a palindrome.
    # Let this suffix be S[i:]. Then S[i:] == reverse(S[i:]).
    # Consider Q = reverse(S) + '#' + S.
    # Prefix of Q is prefix of reverse(S). Suffix of Q is suffix of S.
    # If prefix of reverse(S) of length k matches suffix of S of length k:
    # reverse(S)[0:k] == S[n-k:n].
    # reverse(S)[0:k] is reverse(S[n-k:n])?
    # reverse(S)[0] = S[n-1], reverse(S)[1] = S[n-2], ... reverse(S)[k-1] = S[n-k].
    # So reverse(S)[0:k] is the reverse of S[n-k:n].
    # Condition: reverse(S[n-k:n]) == S[n-k:n].
    # This means S[n-k:n] is a palindrome.
    # So by computing the prefix function for Q = reverse(S) + '#' + S, the last value of the pi array
    # will give the length of the longest suffix of S that is a palindrome.
    
    # Algorithm:
    # 1. R = reverse(S)
    # 2. Q = R + '#' + S
    # 3. Compute pi array for Q.
    # 4. k = pi[-1]. This is the length of the longest palindromic suffix of S.
    # 5. The part to append is reverse(S[:n-k]).
    # 6. Result = S + reverse(S[:n-k]).
    
    # Example ABC:
    # S = "ABC", R = "CBA"
    # Q = "CBA#ABC"
    # pi calculation:
    # C: 0
    # CB: 0
    # CBA: 0
    # CBA#: 0
    # CBA#A: 0 (A != C)
    # CBA#AB: 0 (B != C)
    # CBA#ABC: 1 (C == C). Wait.
    # Let's trace carefully.
    # Q = C B A # A B C
    # i=0, char=C, pi=0
    # i=1, char=B, j=0, B!=C, pi=0
    # i=2, char=A, j=0, A!=C, pi=0
    # i=3, char=#, j=0, #!=C, pi=0
    # i=4, char=A, j=0, A!=C, pi=0
    # i=5, char=B, j=0, B!=C, pi=0
    # i=6, char=C, j=0, C==C, j=1, pi=1.
    # So k=1. Longest pal suffix length is 1 ("C").
    # n=3, k=1. Append reverse(S[:2]) = reverse("AB") = "BA".
    # Result "ABCBA". Correct.
    
    # Example TREE:
    # S = "TREE", R = "EERT"
    # Q = "EERT#TREE"
    # E: 0
    # EE: 1 (E==E)
    # EER: 0 (R!=E) -> j=pi[0]=0, R!=E -> 0
    # EERT: 0
    # EERT#: 0
    # EERT#T: 0
    # EERT#TR: 0
    # EERT#TRE: 1 (E==E)
    # EERT#TREE: 2 (E==E, next E==E).
    # Let's trace step by step for TREE.
    # Q = E E R T # T R E E
    # 0: E, pi=0
    # 1: E, match E, pi=1
    # 2: R, j=1 (E), R!=E, j=pi[0]=0, R!=E, pi=0
    # 3: T, j=0, T!=E, pi=0
    # 4: #, pi=0
    # 5: T, pi=0
    # 6: R, pi=0
    # 7: E, j=0, E==E, j=1, pi=1
    # 8: E, j=1 (E), E==E, j=2, pi=2
    # k=2. Longest pal suffix length 2 ("EE").
    # n=4, k=2. Append reverse(S[:2]) = reverse("TR") = "RT".
    # Result "TREERT". Correct.
    
    r = s[::-1]
    q = r + '#' + s
    m = len(q)
    pi = [0] * m
    j = 0
    for i in range(1, m):
        while j > 0 and q[i] != q[j]:
            j = pi[j-1]
        if q[i] == q[j]:
            j += 1
        pi[i] = j
    
    k = pi[-1]
    # Length of longest palindromic suffix is k.
    # We need to append reverse of the first n-k characters.
    to_append = s[:n-k][::-1]
    print(s + to_append)

if __name__ == '__main__':
    solve()
