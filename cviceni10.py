### Cvičení z Algoritmizace ###

# Bonusové body za účast

# Řešení DÚ

# Rostoucí podposloupnosti, rekurzivně
def increasing(cur, end, seq=[]):
    if cur == end:
        print(seq)
    else:
        increasing(cur + 1, end, seq + [cur])
        increasing(cur + 1, end, seq)

def increasing_alt(cur, end, seq=[]):
    if cur == end:
        print(seq)
    else:
        for next in range(cur, end):
            increasing(next + 1, end, seq + [next])
    # Pozor: nikdy nevyprodukuje prázdný seznam

def increasing_alt_empty(start, end):
    def go(cur, end, seq=[]):
        # Podobný přístup, ale cur si pamatuje, který prvek
        # chceme do seznamu přidat *právě teď*
        if cur == end:
            print(seq)
        else:
            next_seq = seq + [cur] # Nemusíme vytvářet kopie v cyklu
            for next in range(cur + 1, end + 1):
                go(next, end, next_seq)

    for i in range(start, end + 1):
        # Zkusíme všechny možnosti jako první prvek posloupnosti
        go(i, end)

## Minimax, alfa-beta prořezávání ##

# Uvažme následující hru: máme na stole mince v řadě a dva hráče. V každém tahu
# si jeden hráč vybere, ze kterého konce chce odebírat mince. Potom odebere jednu
# nebo dvě mince. Potom se hráči vystřídaji. Úkolem je získat co největší obnos.

# Příklad: 5 1 9 2

import math

def moves(coins):
    n = len(coins)
    result = []
    if n >= 1:
        result.append((coins[:1], coins[1:]))
    if n >= 2:
        result.append((coins[:2], coins[2:]))
        result.append((coins[-1:], coins[:-1]))
    if n >= 3:
        result.append((coins[-2:], coins[:-2]))
    return result

def minimax(score, coins, first_player):
    if len(coins) == 0:
        return score, 1 # Konec hry

    visited_total = 1
    best_score = -math.inf if first_player else math.inf
    for taken, rem in moves(coins):
        gain = sum(taken) if first_player else -sum(taken)
        new_score, visisted = minimax(score + gain, rem, not first_player)
        visited_total += visisted
        # První hráč maximalizuje, druhý minimalizuje
        better = new_score > best_score if first_player else new_score < best_score
        if better:
            best_score = new_score

    return best_score, visited_total

def minimax_alphabeta(score, coins, first_player, alpha=-math.inf, beta=math.inf):
    # alpha = *nejvyšší* možné skóre, které na této cestě můžeš dosáhnout *první* hráč
    # beta  = *nejnižší* možné skóre, které na této cestě můžeš dosáhnout *druhý* hráč
    if len(coins) == 0:
        return score, 1

    visited_total = 1
    value = -math.inf if first_player else math.inf
    for taken, rem in moves(coins): # V jakém pořadí bychom měli tahy prozkoumávat?
        gain = sum(taken) if first_player else -sum(taken)
        new_score, visisted = minimax_alphabeta(score + gain, rem, not first_player, alpha, beta)
        visited_total += visisted
        better = new_score > value if first_player else new_score < value
        if better:
            value = new_score
            if first_player: # Maximalizace
                if value >= beta: # Nemusíme hledat lepší skóre, protivník nás tento tah nenechá udělat
                    return value, visited_total
                alpha = max(alpha, value)
            else: # Minimalizace
                if value <= alpha:
                    return value, visited_total
                beta = min(beta, value)

    return value, visited_total

### Cvičení z Programování ###

# Řešení DÚ

# Jednoduchý program na kreslení čar v tkinteru.

import tkinter as tk
import random

# Popis scény (model)
class Scene:
    def __init__(self):
        self.edit_start = None
        self.edit_end = None
        self.edit_color = None

        self.lines = []

    def drawing(self):
        return self.edit_start is not None

    def draw_start(self, pos):
        assert self.edit_start is None, "already drawing a line"
        self.edit_start = pos
        self.edit_end = pos
        self.edit_color = f'#{random.randrange(1 << 24):06x}'

    def draw_end(self, pos):
        assert self.edit_start is not None, "not drawing a line"
        self.lines.append((self.edit_start, pos if pos else self.edit_end, self.edit_color))
        self.edit_start = None
        self.edit_end = None
        self.edit_color = None

    def draw_update(self, pos):
        assert self.edit_start is not None, "not drawing a line"
        self.edit_end = pos

BOARD_SIZE = 800
LINE_WIDTH = 3

# Zobrazení scény (view)
class View(tk.Canvas): # Canvas je základní UI element na kreslení grafiky
    def __init__(self, parent):
        self.scene = Scene()
        super().__init__(parent, width=BOARD_SIZE, height=BOARD_SIZE)
        self.grid() # Registruje UI element do tzv. layout manageru
        # Button-1 je levé tlačítko myši
        self.bind('<Button-1>', self.on_mousedown)
        self.bind('<ButtonRelease-1>', self.on_mouseup)
        self.bind('<Motion>', self.on_mousemove)
        self.draw()

    def draw_line(self, start, end, color):
        s_x, s_y = start
        e_x, e_y = end
        self.create_line(s_x, s_y, e_x, e_y, width=LINE_WIDTH, fill=color)

    def draw(self):
        self.delete('all')

        for line in self.scene.lines:
            self.draw_line(*line)

        if self.scene.drawing():
            self.draw_line(self.scene.edit_start, self.scene.edit_end, self.scene.edit_color)

    def on_mousedown(self, event):
        self.scene.draw_start((event.x, event.y))

    def on_mouseup(self, event):
        self.scene.draw_end((event.x, event.y))
        self.draw()

    def on_mousemove(self, event):
        if self.scene.drawing():
            self.scene.draw_update((event.x, event.y))
            self.draw()

def line_drawing():
    root = tk.Tk()
    root.title('line drawing')
    View(root) # Výsledný objekt nepotřebuje v tomhle případě uložit
    root.mainloop()

# Testování v pythonu, pytest a unit testy

# Pokud pytest není součástí instalace Pythonu, můžete ho
# jednoduše nainstalovat pomocí správce balíčků (typicky pip nebo uv).
#
# > pip install pytest

# Proč testovat? Kód se často musí upravovat, což může do již
# existujícího kódu zanést nové bugy. Pomocí testování se dá ověřit,
# že změny tento kód nerozbily.

# pytest je (jeden z mnoha) testovacích frameworků v pythonu. Použití
# je jednoduché: stačí spustit pytest v adresáři s vaším kódem
#
# pytest hledá python soubory které obsahují test_ (na začátku) nebo
# _test (na konci) a to včetně souborů v podadresářích (některé speciální
# adresáře vynechává). V těchto souborech pak hledá funkce, jejichž jméno
# začíná slovem test (také hledá třídy Test, ale to zatím neřešme).

# test funguje následovně:
# pytest zavolá vaší fci a pokud fce skončí bez výjimky, test je úspěšný
# (návratová hodnota se nekontroluje, typicky by měla zůstat prázdná)
#
# pokud vaše fci skončí s výjimkou, interpretuje to pytest jako neuspěšný
# test (ať je to AssertionError nebo něco jiného).

def add(x, y):
    return x + y + 1

def test_add():
    assert add(5, 4) == 9

# pytest se taky dá pustit na konkrétní soubor: pytest cviceni10.py

# Na práci s výjimkami má python několik klíčových slov: try, except, raise
