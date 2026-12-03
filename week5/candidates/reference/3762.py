from typing import List


class Solution:
    def maxScore(self, points: List[int], m: int) -> int:
        def feasible(target):
            used, visits_from_previous = 0, 0
            for index, points_here in enumerate(points):
                missing = (target + points_here - 1) // points_here - visits_from_previous
                if index == len(points) - 1 and missing <= 0:
                    break
                visits = max(1, missing)
                used += 2 * visits - 1
                if used > m:
                    return False
                visits_from_previous = visits - 1
            return True

        low, high = 0, min(points) * m + 1
        while low + 1 < high:
            mid = (low + high) // 2
            if feasible(mid):
                low = mid
            else:
                high = mid
        return low
