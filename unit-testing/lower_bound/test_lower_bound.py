"""Unit testy funkce lower_bound(a, x).

Napište testy tak, aby každá chybná implementace neprošla alespoň
jedním testem a správná implementace prošla všemi.

Každý test dostane testovanou funkci jako parametr `lower_bound`
a spustí se jednou pro každou implementaci. Spusťte

    pytest

Na konci výstupu je přehled „Summary by implementation“: které
implementace vaše testy odhalily (CAUGHT) a jestli je úloha hotová.
Podrobnější výpis po jednotlivých testech dostanete pomocí pytest -v.
"""


def test_example(lower_bound):
    assert lower_bound([10, 20, 30], 25) == 2
