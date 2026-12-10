"""Unit testy funkce merge(a, b).

Napište testy tak, aby každá chybná implementace neprošla alespoň
jedním testem a správná implementace prošla všemi.

Každý test dostane testovanou funkci jako parametr `merge` a spustí se
jednou pro každou implementaci. Spusťte

    pytest

Na konci výstupu je přehled „Summary by implementation“: které
implementace vaše testy odhalily (CAUGHT) a jestli je úloha hotová.
Podrobnější výpis po jednotlivých testech dostanete pomocí pytest -v.
"""


def test_example(merge):
    assert merge([1, 3], [2]) == [1, 2, 3]
