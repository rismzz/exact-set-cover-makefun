import os
import sys

# Exact minimum set cover, least CPU.
#
# Per instance: drop duplicate/empty/dominated subsets, renumber the
# elements by (degree, conflict size) ascending so the least significant
# set bit of the uncovered mask is always a minimum-degree element, then
# iterative deepening from a lower bound (max of a greedy packing bound,
# ceil(U / largest subset) and the top-sizes bound) up to a greedy cover.
# The decision search branches on the subsets covering that minimum-degree
# element, pruned by the packing bound recomputed on the uncovered mask
# (a few bit operations, since packing picks low bits first) and by
# popcount > k * largest subset.  If a pathological instance blows the
# node budget, fall back to a fractional-packing (LP dual) bound computed
# by Adam ascent, scaled to dual feasibility, and restart the search with
# that bound checked at every node through 8-bit chunk tables.

_NODE_BUDGET = 60000
_DUAL_ITERS = 80


class _Abort(Exception):
    pass


def _dual_weights(u, sets, iters):
    """Near-optimal fractional packing weights: w >= 0 and every subset
    has total weight <= 1, so sum(w over uncovered) lower-bounds the
    number of subsets still needed."""
    set_elems = []
    elem_sets = [[] for _ in range(u)]
    for j, s in enumerate(sets):
        elems = []
        m = s
        while m:
            l = m & -m
            e = l.bit_length() - 1
            elems.append(e)
            elem_sets[e].append(j)
            m ^= l
        set_elems.append(elems)
    w = [0.15] * u
    mm = [0.0] * u
    vv = [0.0] * u
    wg = w.__getitem__
    rho = 20.0
    lr = 0.02
    for t in range(1, iters + 1):
        viol = [0.0] * len(sets)
        for j, elems in enumerate(set_elems):
            ssum = sum(map(wg, elems))
            if ssum > 1.0:
                viol[j] = rho * (ssum - 1.0)
        vg = viol.__getitem__
        b1 = 1.0 - 0.9 ** t
        b2 = 1.0 - 0.999 ** t
        for e in range(u):
            grad = 1.0 - sum(map(vg, elem_sets[e]))
            mm[e] = 0.9 * mm[e] + 0.1 * grad
            vv[e] = 0.999 * vv[e] + 0.001 * grad * grad
            nw = w[e] + lr * (mm[e] / b1) / ((vv[e] / b2) ** 0.5 + 1e-8)
            w[e] = nw if nw > 0.0 else 0.0
    scale = 1.0
    for elems in set_elems:
        ssum = sum(map(wg, elems))
        if ssum > scale:
            scale = ssum
    return [x / scale for x in w]


def solve_instance(u, sets_in):
    if u == 0:
        return 0
    full = (1 << u) - 1
    union = 0
    for s in sets_in:
        union |= s
    if union != full:
        return -1
    # Deduplicate, drop empty and dominated subsets (a subset of another
    # kept subset can never help).  Dominators must contain the first
    # element of the candidate, which keeps the check cheap.
    sets = list({s for s in sets_in if s})
    sets.sort(key=lambda s: -s.bit_count())
    kept = []
    kept_by = [[] for _ in range(u)]
    for s in sets:
        e = (s & -s).bit_length() - 1
        for t in kept_by[e]:
            if s | t == t:
                break
        else:
            kept.append(s)
            m = s
            while m:
                l = m & -m
                kept_by[l.bit_length() - 1].append(s)
                m ^= l
    sets = kept
    if full in sets:
        return 1
    # Renumber elements by (degree, conflict size) ascending.
    deg = [0] * u
    conf0 = [0] * u
    for s in sets:
        m = s
        while m:
            l = m & -m
            e = l.bit_length() - 1
            deg[e] += 1
            conf0[e] |= s
            m ^= l
    elems = [e for _, _, e in sorted(
        (deg[e], conf0[e].bit_count(), e) for e in range(u))]
    remap = [0] * u
    for i, e in enumerate(elems):
        remap[e] = 1 << i
    sets2 = []
    for s in sets:
        ns = 0
        m = s
        while m:
            l = m & -m
            ns |= remap[l.bit_length() - 1]
            m ^= l
        sets2.append(ns)
    sets = sorted(sets2, key=lambda s: -s.bit_count())
    maxsz = sets[0].bit_count()
    # Candidate subsets per element (largest first) and conflict masks:
    # conflict[e] = elements sharing a subset with e.
    ec = [[] for _ in range(u)]
    conf = [0] * u
    for s in sets:
        m = s
        while m:
            l = m & -m
            e = l.bit_length() - 1
            ec[e].append(s)
            conf[e] |= s
            m ^= l
    # Greedy cover: upper bound.
    unc = full
    ub = 0
    while unc:
        best = 0
        bg = -1
        for s in sets:
            if s.bit_count() <= bg:
                break
            g = (s & unc).bit_count()
            if g > bg:
                bg = g
                best = s
        unc &= ~best
        ub += 1
    # Lower bound: greedy packing (low bits = low degree first).
    tmp = full
    lb = 0
    while tmp:
        l = tmp & -tmp
        lb += 1
        tmp &= ~conf[l.bit_length() - 1]
    v = (u + maxsz - 1) // maxsz
    if v > lb:
        lb = v
    tot = 0
    for i, s in enumerate(sets):
        tot += s.bit_count()
        if tot >= u:
            if i + 1 > lb:
                lb = i + 1
            break
    if lb >= ub:
        return ub

    budget = [_NODE_BUDGET]

    def dfs(unc, k):
        budget[0] -= 1
        if budget[0] == 0:
            raise _Abort
        if not unc:
            return True
        if k == 0:
            return False
        pc = unc.bit_count()
        if pc > k * maxsz:
            return False
        if k == 1:
            for s in sets:
                if s.bit_count() < pc:
                    break
                if s & unc == unc:
                    return True
            return False
        # Packing bound on the uncovered mask.
        tmp = unc
        c = 0
        while tmp:
            l = tmp & -tmp
            c += 1
            if c > k:
                return False
            tmp &= ~conf[l.bit_length() - 1]
        # Branch on subsets covering the minimum-degree uncovered element.
        e = (unc & -unc).bit_length() - 1
        cand = ec[e]
        if k >= 5:
            cand = sorted(cand, key=lambda s: -(s & unc).bit_count())
        for s in cand:
            if dfs(unc & ~s, k - 1):
                return True
        return False

    k = lb
    try:
        while k < ub:
            if dfs(full, k):
                return k
            k += 1
        return ub
    except _Abort:
        pass

    # Pathological instance: fractional-packing bound, then re-search.
    w = _dual_weights(u, sets, _DUAL_ITERS)
    total_w = sum(w)
    dlb = int(total_w)
    if total_w - dlb > 1e-9:
        dlb += 1
    if dlb > k:
        k = dlb
    if k >= ub:
        return ub
    tables = []
    for chunk in range(5):
        tab = [0.0] * 256
        base = chunk * 8
        for i in range(1, 256):
            l = i & -i
            idx = base + l.bit_length() - 1
            tab[i] = tab[i ^ l] + (w[idx] if idx < u else 0.0)
        tables.append(tab)
    t0, t1, t2, t3, t4 = tables

    def dfs2(unc, k):
        if not unc:
            return True
        if k == 0:
            return False
        pc = unc.bit_count()
        if pc > k * maxsz:
            return False
        if k == 1:
            for s in sets:
                if s.bit_count() < pc:
                    break
                if s & unc == unc:
                    return True
            return False
        if (t0[unc & 255] + t1[(unc >> 8) & 255] + t2[(unc >> 16) & 255]
                + t3[(unc >> 24) & 255] + t4[(unc >> 32) & 255]
                > k + 1e-9):
            return False
        tmp = unc
        c = 0
        while tmp:
            l = tmp & -tmp
            c += 1
            if c > k:
                return False
            tmp &= ~conf[l.bit_length() - 1]
        e = (unc & -unc).bit_length() - 1
        cand = ec[e]
        if k >= 5:
            cand = sorted(cand, key=lambda s: -(s & unc).bit_count())
        for s in cand:
            if dfs2(unc & ~s, k - 1):
                return True
        return False

    while k < ub:
        if dfs2(full, k):
            return k
        k += 1
    return ub


def solve_data(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    t = nums[0]
    i = 1
    out = []
    for _ in range(t):
        u = nums[i]
        m = nums[i + 1]
        i += 2
        sets = []
        for _ in range(m):
            k = nums[i]
            i += 1
            mask = 0
            for e in nums[i:i + k]:
                mask |= 1 << e
            i += k
            sets.append(mask)
        out.append(str(solve_instance(u, sets)))
    return ("\n".join(out) + "\n").encode()


def main():
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as f:
            data = f.read()
        result = solve_data(data)
        out_name = name[:-2] + "out" if name.endswith(".in") else name + ".out"
        with open("/output/" + out_name, "wb") as f:
            f.write(result)
    else:
        sys.stdout.buffer.write(solve_data(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
