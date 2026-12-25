"""Brute-force tests of the printed definitions: the decision and the collusion margin of the daily mean rule and of the
private alert C3-private, the release rule and Propositions 4, 5 and 6. Each function writes the formula as the article prints it and compares it with
every combination of acts of up to three compromised sensors per window. Run: python3 checks/formulas/test_margin.py"""
import itertools
import random
from fractions import Fraction as Fr


# ---------------------------------------------------------------- acts of m compromised sensors on one window
def outcomes(v, m, lo, hi):
    out = set()
    for r in range(min(m, len(v)) + 1):
        for idx in itertools.combinations(range(len(v)), r):
            for act in itertools.product((lo, hi, None), repeat=r):
                keep = [x for i, x in enumerate(v) if i not in idx] + [a for a in act if a is not None]
                for add in range(m - r + 1):
                    for av in itertools.product((lo, hi), repeat=add):
                        out.add(tuple(sorted(keep + list(av))))
    return out


def test_eq5_eq6(n=1500):
    """Eq. (5) the decision, Eq. (6) the margin, against every combination of acts."""
    random.seed(1)
    for _ in range(n):
        lo, hi, th, k = 8, 60, 15, 3
        W = [[random.randint(8, 60 if random.random() < .4 else 22) for _ in range(random.randint(0, 5))]
             for _ in range(random.randint(1, 3))]
        c = lambda v: sum(v) - th * len(v) if len(v) >= k else 0
        g = sum(map(c, W))
        alert = any(len(v) >= k for v in W) and g >= 0
        S = [v for v in W if len(v) >= k]                                    # Eq. (4), first term, over published windows
        assert alert == (bool(S) and sum(map(sum, S)) >= th * sum(map(len, S)))
        brute = eq = None
        for m in (1, 2, 3):
            O = [outcomes(v, m, lo, hi) for v in W]
            ext = []
            for o in O:                                                      # extremes per (published or not) suffice
                pub, un = [c(z) for z in o if len(z) >= k], [0 for z in o if len(z) < k]
                ext.append([(x, 1) for x in {min(pub), max(pub)}] if pub else [])
                ext[-1] += [(0, 0)] if un else []
            dec = {any(p for _, p in t) and sum(x for x, _ in t) >= 0 for t in itertools.product(*ext)}
            if brute is None and (not alert) in dec:
                brute = m
            down = sum(c(v) - min(c(z) for z in o) for v, o in zip(W, O))
            G = [sum(max(c(z) for z in o if j != i or len(z) >= k) for i, o in enumerate(O))
                 for j in range(len(W)) if any(len(z) >= k for z in O[j])]
            hit = (down > g or max(map(len, W)) - m < k) if alert else (bool(G) and max(G) >= 0)
            if eq is None and hit:
                eq = m
        assert brute == eq, (W, brute, eq)


def released(counts, variant):
    N, p, out = set(), None, []
    for i, n in enumerate(counts):                                          # Algorithm 1 as printed
        if n < 3:
            continue
        ok = all(abs(n - x) != 1 for x in N) if variant == "history" else (p is None or n % 2 == p)
        if ok:
            N.add(n)
            p = n % 2 if p is None else p
            out.append(i)
    return out


def test_alg1_prop4_prop5(n=3000):
    random.seed(3)
    for _ in range(n):
        dev = range(7)
        sets = [frozenset(d for d in dev if random.random() < .7) for _ in range(12)]
        for var in ("history", "parity"):
            r = released([len(s) for s in sets], var)
            assert not any(len(sets[i] ^ sets[j]) == 1 for i in r for j in r)                       # Prop. 4
    for c in range(3, 12):                                                                          # Prop. 5
        for h in (c - 2, c - 1, c, c + 1):
            assert any(abs(h + j - c) == 1 for j in (0, 1))
        for h in range(0, 15):                                              # parity: one device always finds a side
            assert any((h + j) % 2 != c % 2 for j in (0, 1))


def eq7(hours, th=15, k=3):
    """Eq. (7) as printed. hours: one list of windows per hour, each window a list of readings."""
    data = [[x for w in h for x in w] for h in hours]
    data = [x for x in data if x]
    defined = any(len(w) >= k for h in hours for w in h)
    return defined and sum(Fr(sum(x), len(x)) for x in data) / len(data) >= th


def private_margin(hours, lo, hi, th=15, k=3, mmax=2):
    """The margin of C3-private hour by hour, as Section S1.7 describes it: the hours move on their own."""
    alert = eq7(hours, th, k)
    for m in range(1, mmax + 1):
        opts = [[outcomes(w, m, lo, hi) for w in h] for h in hours]

        def gain(h, best, witness=None):
            """Extreme of (hourly mean - theta) over the acts of one hour. An hour without data counts zero."""
            vals = []
            for t in itertools.product(*(o if i != witness else [z for z in o if len(z) >= k] for i, o in enumerate(h))):
                x = [v for w in t for v in w]
                vals.append(Fr(sum(x), len(x)) - th if x else 0)
            return best(vals) if vals else None

        if alert:
            if sum(gain(h, min) for h in opts) < 0 or all(len(w) - m < k for h in hours for w in h):
                return m
        else:
            top = [gain(h, max) for h in opts]
            for j, h in enumerate(opts):
                for i in range(len(h)):
                    g = gain(h, max, i)
                    if g is not None and g + sum(top) - top[j] >= 0:
                        return m
    return mmax + 1


def test_eq7_prop6(n=150):
    random.seed(4)
    lo, hi = 8, 40
    for _ in range(n):
        H = [[[random.randint(8, 24) for _ in range(random.randint(0, 4))] for _ in range(random.randint(1, 2))] for _ in range(2)]
        brute = 3
        for m in (1, 2):
            flat = [outcomes(w, m, lo, hi) for h in H for w in h]
            for t in itertools.product(*flat):
                it = iter(t)
                if eq7([[next(it) for _ in h] for h in H]) != eq7(H):
                    brute = m
                    break
            if brute < 3:
                break
        assert private_margin(H, lo, hi) == brute, (H, brute)
    for _ in range(400):                                                    # Prop. 6 with devices that keep their identity
        dev = 6
        H = [[{d: random.randint(8, 30) for d in range(dev) if random.random() < .8} for _ in range(2)] for _ in range(2)]
        honest = [[list(w.values()) for w in h] for h in H]
        mu = private_margin(honest, lo, hi)
        bad = random.sample(range(dev), mu - 1)
        for _ in range(20):
            A = [[dict(w) for w in h] for h in H]
            for h in A:
                for w in h:
                    for d in bad:
                        w.pop(d, None)
                        if random.random() < .7:
                            w[d] = random.choice((lo, hi, random.randint(lo, hi)))
            assert eq7([[list(w.values()) for w in h] for h in A]) == eq7(honest)


def test_scope_of_eq6():
    """Where Eq. (6) stops: under the release rule one device silences an alert whose margin is two or more, and the
    margin can exceed the number of supporters, so the article states both only as it does."""
    lo, hi, th, k = 8, 60, 15, 3

    def margin(W):
        c = lambda v: sum(v) - th * len(v) if len(v) >= k else 0
        g = sum(map(c, W))
        for m in (1, 2, 3):
            down = sum(c(v) - min(c(z) for z in outcomes(v, m, lo, hi)) for v in W)
            if down > g or max(map(len, W)) - m < k:
                return m
        return 4

    day = [[40] * 5 for _ in range(4)]                                      # every window published, all sensors high
    assert margin(day) >= 2
    honest, muted = [5] + [5] * 4, [5] + [4] * 4                            # the first release lies before the day
    assert len(released(honest, "history")) == 5 and released(muted, "history") == [0]              # one withdrawal
    assert len(released(honest, "parity")) == 5 and released(muted, "parity") == [0]

    W = [[40] * 5] + [[8]] * 30                                             # 30 windows that hold one reading each
    own = [(40 + 6 * 8) / 7] * 5                                            # each of five devices posts six of them
    assert sum(x >= th for x in own) == 0 and margin(W) == 2


def test_eq8_density(n=1200):
    """Steady cell of n > k readings: the density rule against every act of one device, for the mean rule and C3-private."""
    rnd = random.Random(8)
    done = 0
    while done < n:
        size, ref = rnd.randint(4, 14), rnd.choice((5, 10, 15, 20, 30, 45, 60, 80, 120))
        low, high = max(Fr(0), Fr(ref, 3) - 5), Fr(3 * ref + 5)
        v = [min(high, max(low, Fr(rnd.randint(50, 600), 10))) for _ in range(size)]
        if rnd.random() < 0.7:
            c = rnd.choice(v)
            v = [min(high, max(low, c + Fr(rnd.randint(-60, 60), 10))) for _ in range(size)]
        mean = sum(v) / size
        if mean <= 15:
            continue
        done += 1
        rule = size >= (max(v) - low) / (mean - 15)
        acts = {tuple(z) for i in range(size) for z in (v[:i] + [low] + v[i + 1:], v[:i] + [high] + v[i + 1:], v[:i] + v[i + 1:])}
        acts |= {tuple(v), tuple(v + [low]), tuple(v + [high])}
        assert rule == (min(sum(z) - 15 * len(z) for z in acts) >= 0)                   # every window at its worst
        ends = {(sum(z), len(z)) for z in acts}
        worst = min(Fr(sum(s for s, _ in w), sum(k for _, k in w)) for w in itertools.combinations_with_replacement(
            sorted(ends, key=lambda e: Fr(e[0], e[1]))[:4], 6))
        assert rule == (worst >= 15)                                                     # lowest hourly mean


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("passed", name)
