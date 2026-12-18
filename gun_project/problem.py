"""Sabitler ve problem üretimi."""
import random

TOOLS = ["Pense", "Tornavida", "Alyan", "Çekiç"]
TOOL_COL = ["#f4a261", "#2a9d8f", "#9b5de5", "#e76f51"]


def make_problem(n, seed, pen):
    r = random.Random(seed)
    tool = [r.randrange(4) for _ in range(n)]
    rem = [round(2 + r.random() * 8, 1) for _ in range(n)]
    ins = [round(3 + r.random() * 10, 1) for _ in range(n)]
    blk = [[j for j in range(i + 1, n) if r.random() < 0.22] for i in range(n)]
    broken = r.randrange(0, n - 6)

    def closure():
        s, st = {broken}, [broken]
        while st:
            for y in blk[st.pop()]:
                if y not in s:
                    s.add(y)
                    st.append(y)
        return s

    R = closure()
    while len(R) < 6:
        j = r.randrange(broken + 1, n)
        if j not in blk[broken]:
            blk[broken].append(j)
        R = closure()
    ids = sorted(R)
    under = {p: [q for q in ids if p in blk[q]] for p in ids}
    return dict(n=n, tool=tool, rem=rem, ins=ins, blk=blk, broken=broken,
                ids=ids, under=under, pen=pen)
