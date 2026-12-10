"""Sedm implementací funkce lower_bound(a, x). Správná je právě jedna z nich.

Specifikace
-----------
lower_bound(a, x) dostane seznam celých čísel a seřazený v neklesajícím
pořadí a celé číslo x. Vrátí nejmenší index i takový, že a[i] >= x.
Pokud takový index neexistuje (všechny prvky a jsou menší než x),
vrátí len(a).

Jinými slovy: vrátí pozici, na kterou lze x vložit tak, aby seznam
zůstal seřazený, a to před všechny prvky rovné x.

Příklad: lower_bound([10, 20, 30], 20) == 1
"""


def lower_bound_1(a, x):
    lo, hi = 0, len(a) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if a[mid] < x:
            lo = mid + 1
        else:
            hi = mid
    return lo


def lower_bound_2(a, x):
    # Optimalizace: na krátkých seznamech je lineární průchod rychlejší.
    if len(a) <= 10:
        for i, y in enumerate(a):
            if y >= x:
                return i
        return len(a)
    lo, hi = 0, len(a)
    while lo < hi:
        mid = (lo + hi) // 2
        if a[mid] < x:
            lo = mid + 1
        else:
            hi = mid - 1
    return lo


def lower_bound_3(a, x):
    lo, hi = 0, len(a)
    while lo < hi:
        mid = (lo + hi) // 2
        if a[mid] < x:
            lo = mid + 1
        else:
            hi = mid
    return lo


def lower_bound_4(a, x):
    lo, hi = 0, len(a)
    while lo < hi:
        mid = (lo + hi) // 2
        if a[mid] == x:
            return mid
        if a[mid] < x:
            lo = mid + 1
        else:
            hi = mid
    return lo


def lower_bound_5(a, x):
    if not a:
        return 0
    # Najdeme poslední prvek menší než x, výsledek je hned za ním.
    lo, hi = 0, len(a) - 1
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if a[mid] < x:
            lo = mid
        else:
            hi = mid - 1
    return lo + 1


def lower_bound_6(a, x):
    lo, hi = 0, len(a)
    while lo < hi:
        mid = (lo + hi) // 2
        if a[mid] <= x:
            lo = mid + 1
        else:
            hi = mid
    return lo


def lower_bound_7(a, x):
    # Optimalizace: x je větší než všechny prvky.
    if x > a[-1]:
        return len(a)
    lo, hi = 0, len(a) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if a[mid] < x:
            lo = mid + 1
        else:
            hi = mid
    return lo


ALL = [lower_bound_1, lower_bound_2, lower_bound_3, lower_bound_4,
       lower_bound_5, lower_bound_6, lower_bound_7]
