import sys
from collections import deque

def solve():
    sys.setrecursionlimit(10**6)
    input = sys.stdin.read
    data = input().split()
    
    if not data:
        return
    
    iterator = iter(data)
    N = int(next(iterator))
    
    if N == 1:
        print(0)
        return
        
    adj = [[] for _ in range(N + 1)]
    degree = [0] * (N + 1)
    
    for _ in range(N - 1):
        u = int(next(iterator))
        v = int(next(iterator))
        adj[u].append(v)
        adj[v].append(u)
        degree[u] += 1
        degree[v] += 1
    
    # If vertex 1 is already a leaf
    if degree[1] <= 1:
        print(1)
        return
    
    # We simulate the process of removing leaves layer by layer.
    # We want to find how many layers of removals are needed until vertex 1 becomes a leaf.
    # Actually, the question asks for the minimum number of operations to delete vertex 1.
    # This is equivalent to: (number of nodes that must be removed before 1 becomes a leaf) + 1.
    # Or simply, if we remove leaves in rounds, in which round does 1 become removable?
    # Let's define the "depth" of a node as the number of rounds of leaf removals required 
    # before it becomes a leaf itself (or gets removed).
    # However, a simpler BFS approach from current leaves works.
    
    # Initialize queue with all current leaves (degree <= 1), excluding vertex 1 initially?
    # No, we include all leaves. But we track when vertex 1 becomes a leaf.
    
    q = deque()
    current_degree = list(degree)
    
    # Add all leaves except vertex 1 to the queue initially?
    # Actually, if 1 is a leaf, we handled it. So now degree[1] > 1.
    # We add all other leaves.
    for i in range(2, N + 1):
        if current_degree[i] <= 1:
            q.append(i)
            
    removed_count = 0
    # We will process level by level.
    # The number of operations is the total number of nodes removed until 1 is removed.
    # But wait, the operation is: choose ONE leaf and delete it.
    # The order matters? The problem asks for minimum operations.
    # Since we can choose any leaf, the optimal strategy is to just keep removing leaves 
    # that are not 1 until 1 becomes a leaf, then remove 1.
    # The set of nodes that MUST be removed before 1 becomes a leaf is fixed regardless of order?
    # Yes, because removing a leaf only affects its neighbor. To make 1 a leaf, all branches attached to 1
    # must be reduced to nothing (or rather, the neighbors of 1 must become leaves and be removed).
    # Essentially, we are peeling the tree layer by layer.
    # The number of operations is the number of nodes in the subtree rooted at 1 (if we consider 1 as root)
    # that need to be removed? No.
    
    # Let's re-read the sample 1.
    # Path 1-6-7-8, 1-6-7-9, 1-2-3, 1-2-4, 1-2-5.
    # Leaves: 3, 4, 5, 8, 9.
    # Remove 3 -> deg(2) becomes 3 (neighbors 1, 4, 5).
    # Remove 4 -> deg(2) becomes 2.
    # Remove 5 -> deg(2) becomes 1 (neighbor 1). Now 2 is a leaf.
    # Similarly for 8, 9 -> 7 becomes leaf -> 6 becomes leaf.
    # Then 2 and 6 are leaves. Remove 2, then 6 (or vice versa). Then 1 is leaf.
    # Total removed: 3, 4, 5, 8, 9, 2, 7, 6, 1? 
    # Wait, the sample output says 5.
    # Sequence: 9, 8, 7, 6, 1.
    # Ah! When we remove 9, 8 is still there? 
    # Initial leaves: 3, 4, 5, 8, 9.
    # If we remove 9: deg(7) becomes 2 (6, 8).
    # If we remove 8: deg(7) becomes 1 (6). Now 7 is a leaf.
    # If we remove 7: deg(6) becomes 1 (1). Now 6 is a leaf.
    # If we remove 6: deg(1) decreases.
    # But what about the branch 2-3, 2-4, 2-5?
    # In the sample explanation, they chose 9, 8, 7, 6, 1.
    # They did NOT remove 3, 4, 5, 2.
    # How is that possible?
    # "Choose one leaf vertex v and delete it".
    # Initially, leaves are 3, 4, 5, 8, 9.
    # If I remove 9, leaves become 3, 4, 5, 8. (7 is not a leaf yet).
    # If I remove 8, leaves become 3, 4, 5, 7. (Now 7 is a leaf).
    # If I remove 7, leaves become 3, 4, 5, 6. (Now 6 is a leaf).
    # If I remove 6, leaves become 3, 4, 5, 1? 
    # Let's check degree of 1.
    # Initially deg(1) = 2 (neighbors 2, 6).
    # After removing 6, deg(1) becomes 1 (neighbor 2). So 1 becomes a leaf!
    # Then I can remove 1.
    # So I didn't need to remove 2, 3, 4, 5.
    # Because 1 only needs to have degree <= 1. It had 2 neighbors. One branch (via 6) was completely removed.
    # The other branch (via 2) still has nodes, but 1 is connected to 2. If 2 is not removed, 1 has neighbor 2.
    # Degree of 1 becomes 1, so it is a leaf.
    # So the condition is: reduce the degree of 1 to 1 (or 0).
    # Since 1 is not the only node, we need degree 1.
    # So we need to remove enough subtrees attached to 1 such that only 0 or 1 neighbor remains.
    # Actually, if we remove a whole branch, the neighbor connecting that branch to 1 eventually gets removed.
    # So the problem reduces to: For each neighbor of 1, calculate the "height" or "steps" needed to remove that entire branch up to the neighbor.
    # Then, we need to remove all but one (or all) branches?
    # No, we can interleave operations.
    # But notice: to remove a neighbor of 1 (say u), we must first remove the entire subtree hanging off u (away from 1).
    # The number of operations to clear a branch is not just the height, but we can do it in parallel?
    # No, the operation is sequential. "Choose ONE leaf".
    # However, the question is "minimum number of operations".
    # We can pick leaves from different branches in any order.
    # To make 1 a leaf, we need to remove all neighbors of 1 except possibly one.
    # Suppose 1 has neighbors u1, u2, ..., uk.
    # To remove ui, we must first remove all nodes in the component containing ui when edge (1, ui) is cut.
    # Let S_i be the set of nodes in the branch starting at ui.
    # To remove ui, we must remove all nodes in S_i.
    # Once all nodes in S_i are removed, ui is removed (as the last step of that branch).
    # Then the degree of 1 decreases by 1.
    # We need to reduce degree of 1 to 1. So we need to remove k-1 branches completely.
    # Which k-1 branches? The ones that require the fewest operations?
    # No, because we have to remove ALL nodes in those branches.
    # The cost to remove a branch is exactly the number of nodes in it.
    # So if we decide to keep branch j, we remove all other branches.
    # Total operations = (sum of sizes of all branches we remove) + 1 (for vertex 1).
    # To minimize this, we should keep the largest branch!
    # Then the answer = (Total nodes - Size of largest branch attached to 1) ?
    # Let's verify with Sample 1.
    # Neighbors of 1: 2 and 6.
    # Branch at 2: nodes {2, 3, 4, 5}. Size = 4.
    # Branch at 6: nodes {6, 7, 8, 9}. Size = 4.
    # Total nodes = 9.
    # If we keep branch 2, we remove branch 6 (4 nodes) + vertex 1. Total 5.
    # If we keep branch 6, we remove branch 2 (4 nodes) + vertex 1. Total 5.
    # Answer 5. Matches.
    
    # Sample 2:
    # 1-2. Neighbors of 1: 2.
    # Branch at 2: {2, 3, 4, 5, 6}. Size = 5.
    # Only 1 neighbor. Degree of 1 is 1. Already a leaf.
    # Answer 1.
    # Formula: If degree[1] <= 1, answer 1.
    # Else, we need to remove all but one branch.
    # Answer = (Sum of sizes of all branches) - (Max branch size) + 1?
    # Sum of sizes of all branches = N - 1 (since 1 is excluded).
    # So Answer = (N - 1) - MaxBranchSize + 1 = N - MaxBranchSize.
    # Let's check Sample 1: N=9, MaxBranchSize=4. Ans = 9-4=5. Correct.
    # Sample 2: N=6. Degree[1]=1. Handled separately.
    # What if we have 3 branches?
    # Say 1 connected to A, B, C.
    # We must remove 2 of them. Keep the largest.
    # Operations = (Size(A) + Size(B) + Size(C)) - Max(Size) + 1.
    # = (N-1) - Max + 1 = N - Max.
    
    # Is it always optimal to keep the largest branch?
    # Yes, because we must remove enough branches to leave degree 1.
    # Removing a branch costs exactly its size (all nodes in it).
    # We want to minimize sum of removed branches.
    # So we maximize the kept branch.
    
    # Algorithm:
    # 1. If degree[1] <= 1, return 1.
    # 2. Root the tree at 1.
    # 3. Calculate the size of the subtree for each child of 1.
    # 4. Find the maximum subtree size among children of 1.
    # 5. Answer = N - max_subtree_size.
    
    # How to compute subtree sizes?
    # DFS/BFS from 1.
    
    parent = [-1] * (N + 1)
    order = []
    stack = [1]
    visited = [False] * (N + 1)
    visited[1] = True
    
    while stack:
        u = stack.pop()
        order.append(u)
        for v in adj[u]:
            if not visited[v]:
                visited[v] = True
                parent[v] = u
                stack.append(v)
    
    # Process in reverse order to compute sizes
    size = [1] * (N + 1)
    for u in reversed(order):
        if u != 1:
            p = parent[u]
            size[p] += size[u]
            
    # Get sizes of direct children of 1
    max_branch = 0
    for v in adj[1]:
        # Since we rooted at 1, all neighbors are children
        if size[v] > max_branch:
            max_branch = size[v]
            
    print(N - max_branch)

solve()
