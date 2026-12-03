import sys
from collections import defaultdict

def solve():
    input = sys.stdin.read
    data = input().split()
    
    iterator = iter(data)
    N = int(next(iterator))
    M = int(next(iterator))
    
    # We need to find the latest departure time from each station S to reach station N.
    # Let dp[u] be the latest time we can arrive at station N starting from station u.
    # Actually, the problem defines f(S) as the latest time one can *arrive* at station N from S.
    # But looking at the definition: "f(S) is defined as the maximum value of t for which there is a sequence... t <= t1 ... A1=S".
    # Wait, the condition is t <= t1. And we want to maximize t.
    # If we can take a train at t1, then any t <= t1 works? No, the sequence must start with a train departing at t1.
    # The definition says: "maximum value of t for which there is a sequence ... t <= t1".
    # If we have a valid path starting with a train at t1, then any t <= t1 satisfies t <= t1.
    # So if we can start a journey at t1, then f(S) >= t1. To maximize t, we just need the maximum possible t1.
    # Thus, f(S) is simply the latest possible departure time from S such that we can reach N.
    # Let's redefine: Let best[u] be the latest time we can depart from u and still reach N.
    # Then f(S) = best[S].
    
    # We can compute this backwards from station N.
    # best[N] = infinity? No, if we are already at N, we have "arrived".
    # The problem asks for f(S) for S != N.
    # If S = N, the question doesn't ask, but logically if we are at N, we can consider the arrival time as infinity?
    # But the path requires taking trains. If S=N, do we need to take any train?
    # The sequence length k can be anything. If k=0? The conditions say i=1..k. If k=0, conditions are vacuously true?
    # But A1=S and Bk=N. If k=0, A1 and Bk don't exist.
    # Usually in these problems, if S=N, the time is infinity or undefined. But we only need 1..N-1.
    
    # Let's set best[N] = infinity (a very large number).
    # For any other node u, best[u] = max over all trains (u -> v) of { departure_time } 
    # such that departure_time + c <= best[v].
    # Wait, the condition is t_i + c_i <= t_{i+1}.
    # So if we take a train from u to v departing at t_arrive_v_is_t_depart_u + c, we must be able to depart from v at some time t_next >= t_arrive.
    # To maximize the departure time from u, we want the largest t_depart such that t_depart + c <= best[v].
    # So t_depart <= best[v] - c.
    # Also, the train must exist at time t_depart.
    # So for a specific train line (l, d, k, c, A, B), the available departure times are l, l+d, ..., l+(k-1)d.
    # We need the largest t in this arithmetic progression such that t <= best[B] - c.
    # Let limit = best[B] - c.
    # We need max { l + j*d | 0 <= j < k, l + j*d <= limit }.
    # If limit < l, no such train exists.
    # Otherwise, the largest j is min(k-1, floor((limit - l) / d)).
    # Then the departure time is l + j*d.
    # We update best[A] = max(best[A], this_departure_time).
    
    # Since we want the latest times, this looks like a longest path problem in a DAG?
    # But the graph might have cycles. However, time always increases (c >= 1).
    # So we can process states in decreasing order of time?
    # But the times are huge (up to 1e18 or more). We cannot iterate over time.
    # Instead, we can use a Dijkstra-like approach or SPFA?
    # Actually, since we want the *latest* departure, and the constraint is t_depart <= best[v] - c,
    # if best[v] increases, best[u] might increase.
    # This is similar to finding the longest path, but the edge weights depend on the destination's value.
    # Specifically, best[u] = max_{edges u->v} ( max_valid_departure(u->v, best[v]) ).
    # Since c > 0, t_depart < t_arrive <= best[v]. So best[u] < best[v] roughly?
    # Not necessarily strictly less if we consider different paths, but along a single path, time increases.
    # So there are no cycles in the "time" dimension.
    # We can initialize best[N] = infinity, and best[others] = -1 (or -infinity).
    # Then we propagate updates. Since an update to best[v] can only increase best[u], and values are bounded by the train schedules,
    # we can use a priority queue to process nodes with the current largest best[v] first?
    # Or simply use a queue and relax edges? Like Bellman-Ford? But N, M up to 2e5.
    # Dijkstra variant:
    # Start with best[N] = INF. Push (INF, N) to PQ.
    # When popping (t, v), for all incoming edges (u, v) with parameters (l, d, k, c):
    #   Calculate max departure time from u using this edge given best[v] = t.
    #   limit = t - c
    #   If limit < l: skip.
    #   j = min(k-1, (limit - l) // d)
    #   dep = l + j * d
    #   If dep > best[u]:
    #       best[u] = dep
    #       push (dep, u) to PQ.
    #
    # Is this correct?
    # Suppose we have u -> v -> N.
    # We process N first (INF). Then we update v. Then we process v (with its new best time) and update u.
    # Since c >= 1, the departure time from u will be strictly less than the arrival time at v (which is <= best[v]).
    # So the values we push into the PQ are decreasing?
    # Wait, best[N] = INF. Then best[v] becomes some large T. Then best[u] becomes some T' < T.
    # So we are processing in decreasing order of time.
    # Once a node is popped from the PQ, can its best value be improved later?
    # Suppose we pop v with time T. We update u. Later, could v get a larger time T2 > T?
    # No, because we started with N at INF and we only push updates when we find a *larger* best time.
    # Since we use a Max-Heap (priority queue), the first time we pop a node, it must be with the maximum possible best time for that node.
    # Why? Because any other path to update this node would come from some neighbor w with best[w] > current_best[node] + c.
    # But if best[w] were larger, w would have been processed earlier (since we extract max).
    # And when w was processed, it would have updated the current node.
    # So yes, standard Dijkstra logic applies here with a Max-Heap.
    
    # Data structures:
    # We need incoming edges for each node.
    # edges[v] = list of (u, l, d, k, c) representing a train from u to v.
    
    edges = defaultdict(list)
    
    for _ in range(M):
        l = int(next(iterator))
        d = int(next(iterator))
        k = int(next(iterator))
        c = int(next(iterator))
        A = int(next(iterator))
        B = int(next(iterator))
        # Train from A to B
        # Store as incoming edge to B
        edges[B].append((A, l, d, k, c))
        
    INF = 10**30  # Larger than any possible time (max l + k*d ~ 1e18 + 1e18 = 2e18)
    best = [-1] * (N + 1)
    best[N] = INF
    
    # Priority Queue: (-time, node) to simulate max-heap with Python's min-heap
    # Or store time as negative? No, let's just use negative time.
    import heapq
    pq = [(-INF, N)]
    
    while pq:
        neg_t, v = heapq.heappop(pq)
        t = -neg_t
        
        if t < best[v]:
            continue
        
        for (u, l, d, k, c) in edges[v]:
            # We want to go from u to v.
            # Arrival at v is dep + c.
            # We need dep + c <= best[v] (which is t)
            # dep <= t - c
            limit = t - c
            if limit < l:
                continue
            
            # Find largest j in [0, k-1] such that l + j*d <= limit
            # j*d <= limit - l
            # j <= (limit - l) / d
            max_j = (limit - l) // d
            if max_j >= k:
                max_j = k - 1
            
            dep = l + max_j * d
            
            if dep > best[u]:
                best[u] = dep
                heapq.heappush(pq, (-dep, u))
                
    results = []
    for i in range(1, N):
        if best[i] == -1:
            results.append("Unreachable")
        else:
            results.append(str(best[i]))
            
    print("\n".join(results))

if __name__ == '__main__':
    solve()
