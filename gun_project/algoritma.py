"""Çözüm çözme (decode), fitness ve genetik operatörler."""


def decode(perm, need):
    done, out = set(), []
    while len(out) < len(perm):
        for p in perm:
            if p not in done and all(x in done for x in need(p)):
                done.add(p)
                out.append(p)
                break
    return out


def evaluate(P, ch):
    rem_order = decode(ch[0], lambda p: P["blk"][p])
    ins_order = decode(ch[1], lambda p: P["under"][p])
    ops = [("Sök", p, P["rem"][p]) for p in rem_order]
    ops += [("Yeni tak" if p == P["broken"] else "Tak", p, P["ins"][p]) for p in ins_order]
    total, prev, detail = 0.0, None, []
    for kind, p, t in ops:
        sw = prev is not None and P["tool"][p] != prev
        total += t + (P["pen"] if sw else 0)
        detail.append((kind, p, t, sw))
        prev = P["tool"][p]
    return total, detail


def ox(a, b, rnd):
    n = len(a)
    i, j = sorted((rnd.randrange(n), rnd.randrange(n)))
    mid = a[i:j + 1]
    rest = [x for x in b if x not in mid]
    return rest[:i] + mid + rest[i:]


def mutate(a, rnd):
    a = a[:]
    i, j = sorted((rnd.randrange(len(a)), rnd.randrange(len(a))))
    if rnd.random() < 0.5:
        a[i], a[j] = a[j], a[i]
    else:
        a[i:j + 1] = reversed(a[i:j + 1])
    return a
