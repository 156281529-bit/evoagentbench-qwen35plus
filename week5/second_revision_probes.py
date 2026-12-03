"""Small independent enumerators for the new-task repair trial."""
from functools import cache
from itertools import combinations, product
from random import Random


def lines(rows):
    return "\n".join(" ".join(map(str, row)) for row in rows) + "\n"


def winner(can_win):
    return "Takahashi" if can_win else "Aoki"


def mex_sum(r):
    n = r.randint(3, 11)
    a = r.choices(range(3), k=n)
    s = "".join(r.choices("MEX", k=n))
    total = 0
    for i, j, k in combinations(range(n), 3):
        if s[i]+s[j]+s[k] == "MEX":
            total += min(set(range(4)) - {a[i], a[j], a[k]})
    return lines([[n], a, [s]]), total


def cans(r):
    n = r.randint(3, 9)
    m = r.randint(1, n)
    items = [(r.randrange(3), r.randint(1, 9)) for _ in range(n)]
    best = 0
    for subset in combinations(items, m):
        capacity = sum(x for t, x in subset if t == 2)
        regular = sorted((x for t, x in subset if t == 1), reverse=True)
        best = max(best, sum(x for t, x in subset if t == 0) + sum(regular[:capacity]))
    return lines([[n, m], *items]), best


def trains(r):
    n = r.randint(3, 7)
    schedules, trips = [], []
    for _ in range(r.randint(4, 16)):
        a, b = r.sample(range(1, n+1), 2)
        first, step, count, travel = (r.randint(1, 7) for _ in range(4))
        schedules.append([first, step, count, travel, a, b])
        trips.extend((t, t+travel, a, b) for t in range(first, first+count*step, step))
    latest = {n: float("inf")}
    for depart, arrive, a, b in sorted(trips, reverse=True):
        if arrive <= latest.get(b, -1):
            latest[a] = max(latest.get(a, -1), depart)
    return lines([[n, len(schedules)], *schedules]), "\n".join(str(latest.get(i, "Unreachable")) for i in range(1,n))


def bags(r):
    bags = [r.sample(["a", "b", "aa", "ba", "ab"], r.randint(1, 3)) for _ in range(5)]
    target = "".join(r.choices("ab", k=r.randint(1, 7)))
    costs = [sum(bool(x) for x in seq) for seq in product(*[["", *b] for b in bags]) if "".join(seq) == target]
    return lines([[target], [len(bags)], *[[len(b), *b] for b in bags]]), min(costs, default=-1)


def board(r):
    points = [r.randint(-10, 10) for _ in range(9)]
    if sum(points) % 2 == 0:
        points[0] += 1
    wins = [7, 56, 448, 73, 146, 292, 273, 84]
    @cache
    def play(mine, theirs):
        if any(theirs & w == w for w in wins):
            return False
        if mine | theirs == 511:
            return sum(p if mine & (1<<i) else -p for i,p in enumerate(points)) > 0
        return any(not play(theirs, mine | (1<<i)) for i in range(9) if not (mine | theirs) & (1<<i))
    return lines([points[:3], points[3:6], points[6:]]), winner(play(0, 0))


def flip_cards(r):
    cards = [(r.randint(1, 4), r.randint(1, 4)) for _ in range(r.randint(2, 9))]
    @cache
    def play(indices):
        return any(not play(tuple(k for k in indices if k not in (i,j)))
                   for i,j in combinations(indices,2) if cards[i][0]==cards[j][0] or cards[i][1]==cards[j][1])
    return lines([[len(cards)], *cards]), winner(play(tuple(range(len(cards)))))


def rock_paper(r):
    moves = "".join(r.choices("RPS", k=r.randint(3, 8)))
    beats = {"R":"S", "S":"P", "P":"R"}
    scores = [sum(x!=y for x,y in zip(seq,moves)) for seq in product("RPS", repeat=len(moves))
              if all(a!=b for a,b in zip(seq,seq[1:])) and all(x==y or beats[x]==y for x,y in zip(seq,moves))]
    return lines([[len(moves)], [moves]]), max(scores)


def walls(r):
    h,w = r.randint(1,6),r.randint(1,6)
    walls = set(product(range(h),range(w)))
    cells = sorted(walls)
    queries = r.choices(cells, k=r.randint(4,25))
    for i,j in queries:
        if (i,j) in walls:
            walls.remove((i,j))
            continue
        for di,dj in ((-1,0),(1,0),(0,-1),(0,1)):
            x,y = i+di,j+dj
            while 0<=x<h and 0<=y<w:
                if (x,y) in walls:
                    walls.remove((x,y))
                    break
                x,y=x+di,y+dj
    return lines([[h,w,len(queries)], *[(i+1,j+1) for i,j in queries]]),len(walls)


def lattice(r):
    constraints = [(r.randint(1,6), r.randint(1,6), r.randint(2,35)) for _ in range(r.randint(1,5))]
    limit = min(c for _,_,c in constraints)
    count = sum(all(a*x+b*y<c for a,b,c in constraints) for x in range(1,limit) for y in range(1,limit))
    return lines([[1], [len(constraints)], *constraints]), count


def trading(r):
    hands = [tuple(sorted(r.choices(range(1,7),k=r.randint(1,3)))) for _ in range(3)]
    @cache
    def play(mine, opponent, table):
        for i, card in enumerate(mine):
            rest = mine[:i]+mine[i+1:]
            if not play(opponent, rest, tuple(sorted((*table,card)))):
                return True
            for j, take in enumerate(table):
                if take < card and not play(opponent, tuple(sorted((*rest,take))),
                                            tuple(sorted((*table[:j], *table[j+1:], card)))):
                    return True
        return False
    return lines([[len(h) for h in hands], *hands]), winner(play(*hands))


def stones(r):
    a = r.choices(range(12),k=r.randint(2,12))
    data = lines([[len(a)],a])
    for j in range(len(a)):
        for i in range(j):
            if a[i]:
                a[i]-=1
                a[j]+=1
    return data, " ".join(map(str,a))


def mochi(r):
    a = sorted(r.choices(range(1,18), k=r.randint(3,10)))
    queries = [sorted(r.sample(range(len(a)),2)) for _ in range(5)]
    @cache
    def match(values):
        if len(values)<2:
            return 0
        return max([match(values[1:])] + [1+match(values[1:j]+values[j+1:]) for j in range(1,len(values))
                                          if 2*values[0] <= values[j]])
    return lines([[len(a)],a,[len(queries)], *[(l+1,h+1) for l,h in queries]]), "\n".join(
        str(match(tuple(a[l:h+1]))) for l,h in queries)


ORACLES = dict(abc308_e=mex_sum, abc312_f=cans, abc342_e=trains, abc344_d=bags, abc349_e=board,
               abc354_e=flip_cards, abc365_d=rock_paper, abc370_d=walls, abc372_g=lattice,
               abc380_f=trading, abc388_d=stones, abc388_g=mochi)


def examples(task, public):
    seen = {" ".join(c["input"].split()) for c in public}
    r = Random("second-revision-1/" + task)
    fresh = []
    while len(fresh)<20:
        data,answer = ORACLES[task](r)
        normalized = " ".join(data.split())
        if normalized not in seen:
            seen.add(normalized)
            fresh.append({"input": data, "output": str(answer)})
    dev, held = fresh[:10], fresh[10:]
    for group, size in ((dev, 100000), (held, 99991)):
        if task == "abc372_g":
            bound = size * 9000
            group.append({"input": lines([[1],[1],[1,1,bound]]), "output": str((bound-1)*(bound-2)//2)})
        if task == "abc365_d":
            group.append({"input": lines([[size],["R"*size]]), "output": str((size+1)//2),
                          "description": f"N={size}; the opponent plays R on every round."})
        if task == "abc370_d":
            center = size//2
            queries = size//3
            group.append({"input": lines([[1,size,queries]]+[[1,center]]*queries), "output":str(size-2*queries+1),
                          "description": f"One row of width {size}. All {queries} queries target column {center}."})
    return dev,held
