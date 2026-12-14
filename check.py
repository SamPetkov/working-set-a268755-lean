"""Finite checks for the working-set sequence, using Python's standard library."""
from collections import Counter
from fractions import Fraction
from math import factorial


def generate(n):
    order = []
    a = []
    first = []
    x = 0
    for _ in range(n):
        a.append(x)
        if x == len(order):
            first.append(len(a))
            y = 0
        else:
            r = order.index(x)
            order.pop(r)
            y = r+1
        order.insert(0,x)
        x = y
    return a, first


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    a, first = generate(80000)
    # Direct definition, independent of the order list.
    last = {}
    for i,x in enumerate(a[:5000]):
        y = len(set(a[last[x]:i+1])) if x in last else 0
        assert y == a[i+1]
        last[x] = i
    h = Fraction(0)
    for k,t in enumerate(first):
        if k == 0:
            continue
        assert t <= 2**(k+1)-1
        h += Fraction(1,k)
        # Exact AM-GM inequality via a smaller exponent. If the bound
        # holds at that exponent it holds at t-1.
        exponent = min(t-1,(k+1)*k.bit_length())
        # Round the base down to a rational with a small denominator.
        scaled = (1+h)*1000
        assert (scaled.numerator//scaled.denominator)**exponent >= factorial(k+1)*1000**exponent
    for m in range(1,(len(first)+1)//2+1):
        if 2*m-1 < len(first):
            assert set(range(m)) <= set(a[first[m-1]:first[2*m-1]-1])
    for r in range(1,16):
        counts = Counter()
        left = 0
        for i,x in enumerate(a):
            counts[x] += 1
            while len(counts)>r:
                old = a[left]
                left += 1
                counts[old] -= 1
                if counts[old] == 0:
                    del counts[old]
            assert i-left+1 <= 2**(r+1)-2
    print(len(a), "terms,",len(first),"first occurrences, 15 alphabet bounds passed.")


if __name__ == "__main__":
    main()
