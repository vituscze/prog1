"""Sedm implementací funkce merge(a, b). Správná je právě jedna z nich.

Specifikace
-----------
merge(a, b) dostane dva seznamy celých čísel, každý seřazený
v neklesajícím pořadí, a vrátí nový seznam, který obsahuje všechny
prvky seznamů a i b (včetně opakujících se hodnot) seřazené
v neklesajícím pořadí.

* Vstupní seznamy a a b se nesmí změnit.
* Vrácený seznam musí být nový seznam, nikoli jeden ze vstupů.

Příklad: merge([1, 4], [2, 3, 5]) == [1, 2, 3, 4, 5]
"""


def merge_1(a, b):
    INFINITY = 10**9
    a = a + [INFINITY]
    b = b + [INFINITY]
    result = []
    i = j = 0
    for _ in range(len(a) + len(b) - 2):
        if a[i] <= b[j]:
            result.append(a[i])
            i += 1
        else:
            result.append(b[j])
            j += 1
    return result


def merge_2(a, b):
    result = []
    j = 0
    for x in a:
        while j < len(b) and b[j] < x:
            result.append(b[j])
            j += 1
        result.append(x)
    return result


def merge_3(a, b):
    if not a:
        return b
    if not b:
        return a
    result = []
    i = j = 0
    while i < len(a) or j < len(b):
        if j == len(b) or (i < len(a) and a[i] <= b[j]):
            result.append(a[i])
            i += 1
        else:
            result.append(b[j])
            j += 1
    return result


def merge_4(a, b):
    result = []
    i = j = 0
    while i < len(a) and j < len(b):
        if a[i] <= b[j]:
            result.append(a[i])
            i += 1
        else:
            result.append(b[j])
            j += 1
    result.extend(a[i:])
    result.extend(b[j:])
    return result


def merge_5(a, b):
    result = []
    i = j = 0
    while i < len(a) and j < len(b):
        if a[i] < b[j]:
            result.append(a[i])
            i += 1
        elif a[i] > b[j]:
            result.append(b[j])
            j += 1
        else:
            result.append(a[i])
            i += 1
            j += 1
    result += a[i:] + b[j:]
    return result


def merge_6(a, b):
    result = []
    while a and b:
        if a[0] <= b[0]:
            result.append(a.pop(0))
        else:
            result.append(b.pop(0))
    result.extend(a)
    result.extend(b)
    return result


def merge_7(a, b):
    if not a or not b:
        return a + b
    # Optimalizace: jeden seznam leží celý před druhým.
    if a[-1] <= b[0]:
        return a + b
    if b[0] <= a[-1]:
        return b + a
    result = []
    i = j = 0
    while i < len(a) and j < len(b):
        if a[i] <= b[j]:
            result.append(a[i])
            i += 1
        else:
            result.append(b[j])
            j += 1
    return result + a[i:] + b[j:]


ALL = [merge_1, merge_2, merge_3, merge_4, merge_5, merge_6, merge_7]
