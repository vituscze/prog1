### Cvičení z Algoritmizace ###

# Bonusové body za účast

# Řešení DÚ

# Použití rekurze na řešení kombinatorických problémů

def generate(toOpen, toClose=0, str=''):
    if toOpen == 0 and toClose == 0:
        print(str)
    if toOpen > 0:
        generate(toOpen - 1, toClose + 1, str + '(')
    if toClose > 0:
        generate(toOpen, toClose - 1, str + ')')
    # Tohle sice funguje, ale není to flexibilní (např. pokud
    # bychom chtěli s výsledky dále pracovat)

def generate_return(toOpen, toClose=0, str=''):
    if toOpen == 0 and toClose == 0:
        return [str]
    r = []
    if toOpen > 0:
        r += generate_return(toOpen - 1, toClose + 1, str + '(')
    if toClose > 0:
        r += generate_return(toOpen, toClose - 1, str + ')')
    return r
    # OK, ale vytváří spoustu pomocných seznamů navíc

def generate_param(result, toOpen, toClose=0, str=''):
    if toOpen == 0 and toClose == 0:
        result.append(str)
    if toOpen > 0:
        generate_param(result, toOpen - 1, toClose + 1, str + '(')
    if toClose > 0:
        generate_param(result, toOpen, toClose - 1, str + ')')
    # OK, jen musíme funkci správně zavolat. Dá se trochu vylepšit
    # pomocí přesunu rekurze do lokální funkce.

# Proč nemůžeme dát parametru result defaultní hodnotu []?

def test(n, l=[]):
    for i in range(n):
        l.append(i)
    return l

def test_print():
    print(test(5))
    print(test(5)) # Uh-oh

# Typicky se řeší takto:

def test_fixed(n, l=None):
    if l is None:
        l = []
    for i in range(n):
        l.append(i)
    return l

# Zaplacení sumy mincemi
def pay(amount, coins, solution=[]): # Prázdný seznam je zde OK, protože neprovádíme jeho modifikaci
    if amount == 0:
        print(*solution)
    else:
        for c in coins:
            if c <= amount:
                pay(amount - c, coins, solution + [c])

# To samé, ale bez duplicit
def pay_unique(amount, coins, solution=[]):
    if amount == 0:
        print(*solution)
    else:
        for i, c in enumerate(coins):
            if c <= amount:
                # Pokud jsme nějaké mince přeskočili, vynutíme, aby
                # je rekurzivní volání přeskočilo také
                pay_unique(amount - c, coins[i:], solution + [c])

# Všechny podmnožiny dané množiny (pomocí seznamů)
def powerset(l, set=[]):
    if len(l) == 0:
        print(*set)
    else:
        head, *tail = l
        powerset(tail, set)
        powerset(tail, set + [head])

def powerset_nonrecursive(l):
    for i in range(1 << len(l)): # 2 ** len(l)
        for j in range(len(l)):
            if (i >> j) & 1 != 0: # Je j-tý bit nastaven?
                print(l[j], end=' ')
        print()

# Všechny permutace daného seznamu
def permutations(items, result=[]):
    if len(items) == 0:
        print(*result)
    else:
        for i, v in enumerate(items):
            newItems = items[:i] + items[i + 1:] # OK, ale značně neefektivní
            permutations(newItems, result + [v])

def permutations_inplace(items, start=0):
    if start == len(items):
        print(*items)
    else:
        # Necháme na původním místě
        permutations_inplace(items, start + 1)
        # a pak zkusíme prohodit
        for swap in range(start + 1, len(items)):
            items[start], items[swap] = items[swap], items[start]
            permutations_inplace(items, start + 1)
            # Vrátíme na původní pozici pro další iteraci
            items[start], items[swap] = items[swap], items[start]
    # Pozor: permutace jsou vráceny v trochu jiném pořadí


### Cvičení z Programování ###

# Řešení DÚ + nové úlohy

class Pos:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __add__(self, other):
        return Pos(self.x + other.x, self.y + other.y)
        # Proč ne self.x += other.x?

    def __eq__(self, other):
        return isinstance(other, Pos) and self.x == other.x and self.y == other.y
        # Pos(1, 2) == None je False, program nespadne

    def __hash__(self):
        return hash((self.x, self.y))
        # Umožňuje dávat pozice do slovníků a množin

    def __repr__(self):
        return f'<{self.x}, {self.y}>'

import collections
from enum import Enum

class Tile(Enum):
    EMPTY = 0
    WALL = 1

class Maze:
    def __init__(self, desc):
        '''Postaví bludiště z textového popisu (seznam řádek)'''
        self.start = None
        self.goal = None

        def process_tile(c, pos):
            if c == 'S':
                self.start = pos
            if c == 'G':
                self.goal = pos
            return Tile.WALL if c == '#' else Tile.EMPTY

        self.tiles = [[process_tile(c, Pos(x, y)) for x, c in enumerate(line)] for y, line in enumerate(desc)]
        assert self.start is not None and self.goal is not None, 'maze w/o start and goal'

    def at(self, pos):
        return self.tiles[pos.y][pos.x]

    def print(self, path=None):
        if path is None:
            path = set()

        def tile(t, pos):
            if t == Tile.WALL:
                return '█'
            if pos in path:
                return '.'
            return ' '

        for y, row in enumerate(self.tiles):
            print(''.join(tile(t, Pos(x, y)) for x, t in enumerate(row)))

    def neighbors(self, pos):
        dirs = [Pos(0, -1), Pos(-1, 0), Pos(0, 1), Pos(1, 0)] # nahoru, vlevo, dolů, vpravo
        result = []
        for d in dirs:
            n = pos + d
            if self.at(n) == Tile.EMPTY:
                result.append(n)
        return result

    def find_dfs_simple(self, vis=None):
        stack = collections.deque()
        stack.append([self.start]) # Pro jednoduchost si ukládáme celé cesty

        while stack:
            path = stack.pop()
            cur = path[-1]
            if vis: vis.step(stack, path)
            if cur == self.goal:
                return path
            # Nevracíme se zpět na předchozí pozici; musíme ošetřit
            # první prvek, protože ten předchozí pozici nemá
            prev = path[-2] if len(path) > 1 else None
            for n in self.neighbors(cur):
                if n != prev: # Díky __eq__ funguje i pro None
                    stack.append(path + [n])

        return None # Žádná cesta nebyla nalezena

    def find_bfs_simple(self, vis=None):
        queue = collections.deque()
        queue.append([self.start])

        while queue:
            path = queue.popleft() # Jediná změna!
            cur = path[-1]
            if vis: vis.step(queue, path)
            if cur == self.goal:
                return path
            prev = path[-2] if len(path) > 1 else None
            for n in self.neighbors(cur):
                if n != prev:
                    queue.append(path + [n])

        return None

    def find_path(self, vis=None):
        to_explore = collections.deque()
        to_explore.append([self.start])
        visited = set() # Množina navštívených políček

        while to_explore:
            path = to_explore.pop() # popleft() pro BFS
            cur = path[-1]
            if cur in visited:
                continue # Sem jsme se už dostali jinou cestou
            visited.add(cur)
            if vis: vis.step(to_explore, path, visited)
            if cur == self.goal:
                return path
            # Již navštívené vrcholy nezkoušíme
            for n in self.neighbors(cur):
                if n not in visited:
                    to_explore.append(path + [n])

        return None

MAZE1 = [
    '###########',
    '#S#  ##   #',
    '# # ##  # #',
    '# #    ## #',
    '#   ####  #',
    '# # ## # ##',
    '# #    #  #',
    '# ####### #',
    '# #   # # #',
    '#   #   #G#',
    '###########',
]

MAZE2 = [
    '###########',
    '#S#  ##   #',
    '# # ##  # #',
    '# #    ## #',
    '#   ## #  #',
    '###### # ##',
    '#      #  #',
    '# ### ### #', # <-- smyčka
    '# #   # # #',
    '#   #   #G#',
    '###########',
]

MAZE3 = [
    '###########',
    '#S#  ##   #',
    '# # ##  # #',
    '# #    ## #',
    '#   ## #  #', # <-- smyčka
    '# #### # ##',
    '#      #  #',
    '# ### ### #', # <-- smyčka
    '# #   # # #',
    '#   #   #G#',
    '###########',
]



'''Souhrn objednávek v obchodě.

Pro každého zákazníka vypíše celkovou cenu jeho objednávky a nakonec
položku, které se celkem prodalo nejvíc kusů.

Pravidla:
  * kdo koupí alespoň BULK_LIMIT kusů jedné položky, dostane na tuto položku
    slevu BULK_DISCOUNT,
  * VIP zákazníci dostanou slevu VIP_DISCOUNT na celou objednávku
    (počítanou až po množstevních slevách).

Očekávaný výstup:
alice    119.00 CZK
bob      110.40 CZK
carol    356.25 CZK
dave      84.00 CZK
Most popular item: milk

Program obsahuje 5 chyb. Najděte je a opravte.
Pokud si nebudete vědět rady, na konci souboru najdete nápovědu.
'''

PRICES = {'apple': 12, 'banana': 8, 'bread': 35, 'milk': 24, 'cheese': 89}
BULK_LIMIT = 10        # kdo koupí alespoň tolik kusů jedné položky...
BULK_DISCOUNT = 0.10   # ...dostane na tuto položku slevu 10 %
VIP_CUSTOMERS = {'carol'}
VIP_DISCOUNT = 0.05    # sleva 5 % na celou objednávku

ORDERS = '''
alice: apple x3, bread x1, milk x2
bob: banana x12, apple x2
carol: cheese x1, bread x2, milk x10
dave: milk x1, apple x5
'''


def parse_line(line):
    """'alice: apple x3, bread x1' -> ('alice', [('apple', 3), ('bread', 1)])"""
    customer, rest = line.split(':')
    items = []
    for part in rest.split(','):
        name, qty = part.strip().split(' x')
        items.append((name, qty))
    return customer, items


def item_price(name, qty):
    '''Cena qty kusů dané položky včetně množstevní slevy.'''
    price = PRICE[name] * qty
    if qty >= BULK_LIMIT:
        price = price * (1 - BULK_DISCOUNT)
    return price


def order_total(customer, items):
    '''Celková cena objednávky včetně všech slev.'''
    total = 0
    for name, qty in items:
        total += item_price(name, qty)
        if customer in VIP_CUSTOMERS:
            total = total * (1 - VIP_DISCOUNT)
    return total


def count_items(items):
    '''Kolik kusů jednotlivých položek obsahuje objednávka.'''
    counts = {}
    for name, qty in items:
        if name not in counts:
            counts[name] = 0
        counts[name] += qty
    return counts


def most_popular(orders):
    '''Položka, které se ve všech objednávkách dohromady prodalo nejvíc kusů.'''
    counts = {}
    for customer, items in orders:
        counts.update(count_items(items))

    best = None
    for name in counts:
        if best is None or counts[name] > counts[best]:
            best = name
    return best


def main():
    orders = []
    for line in ORDERS.splitlines():
        orders.append(parse_line(line))

    for customer, items in orders:
        print(f'{customer:6} {order_total(customer, items):8.2f} CZK')
    print('Most popular item:', most_popular(orders))


# main()




























# ------------------------------------------------------------------------------
# Nápověda (čtěte, jen pokud si opravdu nevíte rady)
# ------------------------------------------------------------------------------
#
# 1. Když program spadne, zapněte v debuggeru v panelu Breakpoints volbu
#    „Uncaught Exceptions“. Program se zastaví přímo v místě chyby a vy se
#    můžete podívat na hodnoty proměnných. Jsou takové, jaké čekáte?
#    Všímejte si i jejich typu.
#
# 2. Jaký řádek dostane funkce parse_line úplně jako první?
#
# 3. Porovnejte výstup s očekávaným výstupem řádek po řádku, ne jen první
#    dva nebo tři řádky.
#
# 4. Cena pro carol nesedí. Dejte si do funkce order_total podmíněný breakpoint
#    s podmínkou customer == 'carol' a krokujte. Jak se mění proměnná total?
#
# 5. Nejoblíbenější položka nesedí. Přidejte si do panelu Watch výraz counts
#    a krokujte funkci most_popular. Odpovídají hodnoty v counts po každé
#    objednávce tomu, co čekáte?

MAZE4 = [
    '#############################################################',
    '#S        #       #     #     #   # #     #   #             #',
    '# ### # # # # ##### ### ### # ### # ### ### ### # ####### # #',
    '#   # # # # #     # #       #       #       # # # #   #   # #',
    '# # ############# ####### ##### ### ##### # # ### ### ##### #',
    '# # # #             #         #   # #     #   # # #   #     #',
    '### # ### ### ### ############# # ######### ### ### ####### #',
    '#     # # #   # # #     #   #   # #   # # #   #   #   #     #',
    '### ### ### # # # ### ##### ##### ### # # # ##### ### ##### #',
    '# # #     # #   # #       #             #         # #     # #',
    '# # ##### # ### ##### # # # ### ####### # ######### # ### # #',
    '# # # #       #   #   # # # # # #   #               # #   # #',
    '# # # # ### # ####### # ### # # # ### ####### # # ### ### # #',
    '# # #   #   # #       # #   #       #   #     # #       #   #',
    '# # # # ### # ######### ##### ##### ### ### ##### ### ##### #',
    '# #   # # # # #     # #       #       #   #     #   #     # #',
    '# ##### # # # ### ### # # # # ##### ### ############# #######',
    '#       # # # #         # # # # #     # # # # # #       #   #',
    '### # ### ### ####### ##### ### ### ### # # # # ##### ##### #',
    '#   #       #   # #       # #         #     #       #   #   #',
    '# ### ########### # # ### ##### ### ####### ### # # # ##### #',
    '# #       #     #   # #     #   #       #     # # #     # # #',
    '# ### # ####### ### # ######### # ##### ####### # ####### # #',
    '# #   # #   # #   # # #   # #   # #       #   # #     #     #',
    '### # ##### # # ##### ### # ####### ##### # # ##### ####### #',
    '#   #   # #   #   # #       # # #   # # # # # #         #   #',
    '# ##### # # ### ### # # ##### # ### # # ##### # ####### ### #',
    '# #   #     #   # #   #     #   #             #   # # # #   #',
    '# # ### ### # ### # ### ### ### ##### ### ######### # # # # #',
    '#   #   # # # # # # #   # #       #     #     # # #       # #',
    '##### ### # # # # ### ### ####### ##### ### ### # # # # #####',
    '#       # # #   #   #       #     #     # #   #   # # #     #',
    '# ### # # # # # ### # # # ### # ##### ### # ### ####### ### #',
    '#   # #   #   # #     # # # # # #   # #           #   #   # #',
    '##### ### # # ####### # ### # ### ##### ### # # # ### ##### #',
    '# #   #   # # #     # #     #     #     #   # # #   #     # #',
    '# ##### # # ### ##### ################### ####### # ### # # #',
    '#     # # #     #         # #               #     #     # # #',
    '### # ##### ####### # # ### ######### # # ############# #####',
    '#   # # #         # # #     #       # # #     # # # #   #   #',
    '# ### # ######### ####### # ### ### # ##### ### # # # ### ###',
    '#   # #   #   # # #     # # #     # #   #     #   # # #   # #',
    '### ### ### # # # ### ####### ##### # ##### ### # # # # ### #',
    '#       #   # # #     #     # # # #   # #   #   #     #     #',
    '# ##### ##### # ### # # ### ### # # ### ####### ######### # #',
    '# # #     #       # #     #     #   #       #   # #       # #',
    '# # ### ##### # # ### ### # # ### ####### ##### # # ### # # #',
    '#   #         # #   # #   # #   # #       # #   #   # # # # #',
    '# # # ### ##### ######### # ####### ##### # # # ### # # # ###',
    '# # #   # #               # #   #     # # #   # # # # # #   #',
    '### ################# ### # ### ##### # ### ##### # # ### ###',
    '#       #       #   # # # #   # #       #         #   # #   #',
    '# # ##### ####### # # # ####### ##### ##### ##### ### # # # #',
    '# # #     #       # #   #     #     #     #   #         # # #',
    '# ### ### ##### ### # ##### ####### ##### # ####### # #######',
    '#   #   #     # # # #     # # #       #           # #     # #',
    '######### # ### # # # ### # # # ### ##### # ##### # # # # # #',
    '#         #   #   # #   # # #   #   # # # # #   # # # # #   #',
    '# ##### ##### ##### ##### # # ##### # # # # ### # # # ##### #',
    '#     #     #                   #         # #     # # #    G#',
    '#############################################################',
]
