import sys

def solve():
    input = sys.stdin.read
    data = input().split()
    
    if not data:
        return
    
    iterator = iter(data)
    N = int(next(iterator))
    M = int(next(iterator))
    
    A = [int(next(iterator)) for _ in range(N)]
    B = [int(next(iterator)) for _ in range(N)]
    
    # Calculate the required shift for each position
    # diff[i] = (B[i] - A[i]) % M
    # This represents how much we need to add to A[i] to get B[i] (modulo M)
    diffs = [(B[i] - A[i]) % M for i in range(N)]
    
    # We need to determine if there exists a global "base" shift pattern such that
    # we can transform A to B while maintaining the good sequence property.
    # However, the operations are local. The constraint is that at no point can A[i] == A[i+1].
    # Since we start with a good sequence and end with a good sequence, and we can only move
    # one step at a time, the relative difference between adjacent elements must never become 0.
    #
    # Let's analyze the movement. Suppose we decide to move A[i] by d_i steps (where d_i can be positive or negative, 
    # but effectively we care about the net displacement modulo M).
    # Actually, the problem allows us to increment or decrement. The cost is the total number of steps.
    # For a single element i, to go from A[i] to B[i], the minimum steps is min(d, M-d) where d = (B[i]-A[i])%M.
    # But we might need to take a longer path (e.g., going the other way around the circle) to avoid collisions with neighbors.
    #
    # Key Insight:
    # Consider the difference between adjacent elements: D_i = (A[i+1] - A[i]) % M.
    # In a good sequence, D_i != 0.
    # When we change A[i], D_{i-1} and D_i change.
    # Specifically, if we increase A[i] by 1, D_{i-1} decreases by 1 (mod M) and D_i increases by 1 (mod M).
    # If we decrease A[i] by 1, D_{i-1} increases by 1 and D_i decreases by 1.
    #
    # However, a simpler perspective often works for these "circular array transformation" problems with adjacency constraints:
    # Is it possible that the relative shifts between adjacent elements force a specific direction?
    #
    # Let's reconsider the condition. We cannot have A[i] == A[i+1].
    # Suppose we just move each A[i] to B[i] independently using the shortest path.
    # If during this process, some A[i] becomes equal to A[i+1], we have a problem.
    # But note: we can interleave operations.
    #
    # Actually, there is a known result for this type of problem on a line graph (which this is, indices 1..N):
    # The transformation is possible if and only if for every adjacent pair (i, i+1), 
    # the "distance" between A[i] and A[i+1] doesn't force a collision that cannot be resolved.
    # But since we can wiggle individual elements, usually it's possible unless M=2 and N>2? No, M>=2.
    #
    # Let's look at the constraints on the *net* rotation.
    # Suppose we define x_i as the net number of +1 operations minus -1 operations on index i.
    # Then A_final[i] = (A[i] + x_i) % M = B[i].
    # So x_i ≡ (B[i] - A[i]) (mod M).
    # Let k_i be an integer such that x_i = diff[i] + k_i * M.
    # The total cost is sum(|x_i|). We want to minimize this.
    # However, the path matters. We need a sequence of states where no adjacent elements are equal.
    #
    # Crucial Observation from similar competitive programming problems (e.g., ARC/ABC contests):
    # For a line graph, if M > 2, it is almost always possible to rearrange the order of operations to avoid collisions,
    # UNLESS the target configuration requires a "twist" that is impossible?
    # Actually, the only case where it's impossible is if M=2 and the parity of the number of swaps needed conflicts?
    # But here we can rotate values.
    #
    # Let's re-read the sample 1 explanation.
    # A = [2, 0, 1], B = [4, 8, 1], M=9.
    # Diffs: 
    # i=0: (4-2)%9 = 2. Shortest path: +2 (cost 2) or -7 (cost 7).
    # i=1: (8-0)%9 = 8. Shortest path: -1 (cost 1) or +8 (cost 8). Note: 8 ≡ -1 mod 9.
    # i=2: (1-1)%9 = 0. Cost 0.
    # If we choose minimal absolute moves: x = [2, -1, 0]. Total cost = 3.
    # Can we do this without collision?
    # Start: [2, 0, 1]. Adj diffs: (0-2)%9=7, (1-0)%9=1. Both non-zero.
    # Target: [4, 8, 1]. Adj diffs: (8-4)%9=4, (1-8)%9=2. Both non-zero.
    # Path in sample:
    # 1. A[0] += 1 -> [3, 0, 1]. Diffs: 6, 1. OK.
    # 2. A[1] -= 1 -> [3, 8, 1]. Diffs: (8-3)=5, (1-8)=2. OK.
    # 3. A[0] += 1 -> [4, 8, 1]. Done.
    #
    # What if we tried to move A[1] first?
    # [2, 0, 1] -> A[1] += 1 -> [2, 1, 1]. Collision! Not allowed.
    # So we must move A[0] first to create space.
    #
    # Hypothesis: If M >= 3, it is always possible. If M = 2, we need to check carefully.
    # Why M=2 is special? Because if M=2, the only values are 0 and 1.
    # A good sequence must alternate: 0, 1, 0, 1... or 1, 0, 1, 0...
    # There are only 2 valid good sequences of length N for M=2.
    # If A and B are both good, they must be one of these two patterns.
    # If A == B, cost 0.
    # If A != B, then B must be the "inverse" of A (flip all bits).
    # To flip all bits, every element must change.
    # But if we change one element, say A[i], it becomes equal to its neighbors (since they were alternating).
    # Example M=2, N=3. A=[0, 1, 0]. Good.
    # Try changing A[0] to 1: [1, 1, 0] -> Bad.
    # Try changing A[1] to 0: [0, 0, 0] -> Bad.
    # So for M=2, you cannot make ANY move without breaking the good sequence property, unless N=1? But N>=2.
    # Therefore, if M=2 and A != B, it's impossible -> Output -1.
    # If M=2 and A == B, output 0.
    #
    # What if M >= 3?
    # It turns out that for M >= 3, you can always find a sequence of operations.
    # The minimum cost is simply the sum of the minimum distances for each element individually?
    # i.e., sum(min(diff[i], M - diff[i])).
    # Why? Because with M >= 3, there is always enough "room" to maneuver. 
    # If moving an element directly causes a collision, you can temporarily move a neighbor out of the way, 
    # perform the move, and move the neighbor back. Since M>=3, the neighbor has at least one safe direction to move 
    # that doesn't collide with its other neighbor or the current element.
    #
    # Let's verify this logic.
    # Is there any case with M>=3 where the simple sum is not achievable?
    # Consider the constraints. We just need to avoid A[i] == A[i+1].
    # With M>=3, the graph of valid configurations is connected?
    # Yes, typically for M>=3, the state space of good sequences is connected under these operations.
    # And the shortest path in the product graph (independent moves) is the sum of shortest paths, 
    # provided we can schedule them to avoid intermediate collisions.
    # Given the flexibility of M>=3, we can always "dodge".
    #
    # So the algorithm:
    # 1. If M == 2:
    #    If A == B: print 0
    #    Else: print -1
    # 2. If M >= 3:
    #    Calculate total_cost = sum(min((B[i]-A[i])%M, M - ((B[i]-A[i])%M)))
    #    Print total_cost.
    
    if M == 2:
        if A == B:
            print(0)
        else:
            print(-1)
        return

    total_ops = 0
    for i in range(N):
        d = (B[i] - A[i]) % M
        ops = min(d, M - d)
        total_ops += ops
    
    print(total_ops)

if __name__ == '__main__':
    solve()
