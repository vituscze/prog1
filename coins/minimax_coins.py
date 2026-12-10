"""
Minimax a alfa-beta prořezávání, vizualizované krok za krokem.

Hra
---
Na stole leží řada mincí, např.  5 1 9 2.
Hráči MAX a MIN se střídají na tahu. Hráč na tahu vezme jednu nebo dvě
mince z LEVÉHO nebo z PRAVÉHO konce řady:

    L1 = vezmi 1 minci zleva       P1 = vezmi 1 minci zprava
    L2 = vezmi 2 mince zleva       P2 = vezmi 2 mince zprava

Hra končí, když na stole nezbude žádná mince. Výsledkem hry je

    (součet mincí hráče MAX) - (součet mincí hráče MIN)

MAX táhne první a chce, aby bylo toto číslo co největší,
MIN chce, aby bylo co nejmenší.

Program
-------
1. sestaví celý herní strom,
2. spustí na něm obyčejný minimax nebo alfa-beta a každý krok výpočtu
   zaznamená do seznamu "událostí",
3. v okně tkinteru pak umožní tyto události procházet jednu po druhé.

Spuštění:   python minimax_coins.py
            python minimax_coins.py --verbose   (nebo -v)
            Ve verbose režimu se navíc zobrazuje slovní vysvětlení
            aktuálního kroku a výpis všech dosavadních kroků.
Klávesy:    šipka vpravo = krok, šipka vlevo = zpět,
            mezerník = přehrát/pauza, Home = znovu od začátku
            (při psaní do pole s mincemi zkratky nefungují;
             Enter v tomto poli spustí novou hru)
"""

import argparse
import math
import tkinter as tk
from tkinter import messagebox
from tkinter import font as tkfont

START_COINS = [5, 1, 9, 2]
INF = math.inf


# =========================================================================
# 1. Herní strom
# =========================================================================

class Node:
    """Jedna pozice ve hře."""

    def __init__(self, remaining, max_to_move, score, path):
        self.remaining = remaining      # n-tice mincí, které ještě leží na stole
        self.max_to_move = max_to_move  # True, pokud je na tahu MAX
        self.score = score              # dosavadní mince MAX - mince MIN
        self.path = path                # tahy, které sem vedly, např. ("L2", "P1")
        self.children = []              # seznam trojic (tah, zisk, potomek)

    def is_leaf(self):
        return not self.children

    def player(self):
        return "MAX" if self.max_to_move else "MIN"

    def name(self):
        """Krátký popis uzlu pro výpis průběhu výpočtu."""
        where = " ".join(self.path) if self.path else "kořen"
        coins = " ".join(map(str, self.remaining)) or "prázdno"
        return f"uzel {self.player()} {where} [{coins}]"


def possible_moves(row):
    """Všechny tahy z dané řady mincí: seznam (název, vzaté mince, zbytek)."""
    n = len(row)
    moves = []
    if n >= 1:
        moves.append(("L1", row[:1], row[1:]))
    if n >= 2:
        moves.append(("L2", row[:2], row[2:]))
        moves.append(("P1", row[-1:], row[:-1]))
    if n >= 3:          # při dvou mincích je P2 totéž co L2
        moves.append(("P2", row[-2:], row[:-2]))
    return moves


def build_tree(remaining, max_to_move=True, score=0, path=()):
    node = Node(remaining, max_to_move, score, path)
    for move, taken, rest in possible_moves(remaining):
        gain = sum(taken)
        new_score = score + gain if max_to_move else score - gain
        child = build_tree(rest, not max_to_move, new_score, path + (move,))
        node.children.append((move, gain, child))
    return node


# Uspořádání tahů ----------------------------------------------------------
# Alfa-beta prochází potomky zleva doprava, takže na jejich pořadí záleží.
# Použijeme jednoduchou heuristiku: "tah, který hned teď přinese víc peněz,
# je nejspíš dobrý tah". Je to jen odhad - nedívá se dál než o jeden tah.

def order_tree(node, mode):
    if mode == "good":      # nejcennější tah první
        node.children.sort(key=lambda c: c[1], reverse=True)
    elif mode == "bad":     # nejméně cenný tah první
        node.children.sort(key=lambda c: c[1])
    for _, _, child in node.children:
        order_tree(child, mode)


def all_nodes(node):
    yield node
    for _, _, child in node.children:
        yield from all_nodes(child)


# =========================================================================
# 2. Prohledávací algoritmy
#
# Obě funkce jsou obyčejný rekurzivní minimax / alfa-beta. Navíc jen
# přidávají do seznamu `trace` událost (Event) pokaždé, když se stane něco
# zajímavého, aby si grafické rozhraní mohlo výpočet přehrát.
# =========================================================================

class Event:
    def __init__(self, kind, node, text, value=None, alpha=None, beta=None,
                 bound="", pruned=()):
        self.kind = kind        # "enter", "leaf", "update", "prune", "return"
        self.node = node
        self.text = text        # vysvětlení zobrazené uživateli
        self.value = value      # nejlepší dosud nalezená hodnota v uzlu `node`
        self.alpha = alpha
        self.beta = beta
        self.bound = bound      # "", "≥" nebo "≤" (vrácená hodnota je jen mez)
        self.pruned = pruned    # potomci, které alfa-beta přeskočila


def fmt(v):
    if v == INF:
        return "+∞"
    if v == -INF:
        return "−∞"
    return str(v)


def moves_count(n):
    """Správný český tvar: 1 tah, 2 tahy, 5 tahů."""
    if n == 1:
        return "1 tah"
    if 2 <= n <= 4:
        return f"{n} tahy"
    return f"{n} tahů"


def minimax(node, trace):
    if node.is_leaf():
        trace.append(Event("leaf", node, value=node.score,
                           text=f"List: konec hry, MAX − MIN = {node.score}"))
        return node.score

    trace.append(Event("enter", node, text=f"Vstup do: {node.name()}"))
    best = -INF if node.max_to_move else INF
    for move, gain, child in node.children:
        v = minimax(child, trace)
        old = best
        best = max(best, v) if node.max_to_move else min(best, v)
        op = "max" if node.max_to_move else "min"
        trace.append(Event("update", node, value=best,
                           text=f"{node.player()}: tah {move} má hodnotu {v}  →  "
                                f"hodnota = {op}({fmt(old)}, {v}) = {best}"))
    trace.append(Event("return", node, value=best,
                       text=f"Návrat {best} z: {node.name()}"))
    return best


def alphabeta(node, alpha, beta, trace):
    # alpha = MAX má někde výše v cestě jistotu, že získá aspoň tolik
    # beta  = MIN má někde výše v cestě jistotu, že MAX získá nejvýš tolik
    if node.is_leaf():
        trace.append(Event("leaf", node, value=node.score, alpha=alpha,
                           beta=beta,
                           text=f"List: konec hry, MAX − MIN = {node.score}"))
        return node.score

    trace.append(Event("enter", node, alpha=alpha, beta=beta,
                       text=f"Vstup do: {node.name()},  "
                            f"α = {fmt(alpha)}, β = {fmt(beta)}"))
    alpha0, beta0 = alpha, beta
    first_event = len(trace)

    best = -INF if node.max_to_move else INF
    for i, (move, gain, child) in enumerate(node.children):
        v = alphabeta(child, alpha, beta, trace)
        old = best
        if node.max_to_move:
            best = max(best, v)
            alpha = max(alpha, best)
            text = (f"MAX: tah {move} má hodnotu {v}  →  hodnota = "
                    f"max({fmt(old)}, {v}) = {best},  α = {fmt(alpha)}")
        else:
            best = min(best, v)
            beta = min(beta, best)
            text = (f"MIN: tah {move} má hodnotu {v}  →  hodnota = "
                    f"min({fmt(old)}, {v}) = {best},  β = {fmt(beta)}")
        trace.append(Event("update", node, value=best, alpha=alpha, beta=beta,
                           text=text))

        if alpha >= beta:
            rest = [c for _, _, c in node.children[i + 1:]]
            if rest:
                if node.max_to_move:
                    why = (f"MAX tu získá ≥ {best}, ale MIN výše už má "
                           f"způsob, jak výsledek udržet ≤ {fmt(beta)}")
                else:
                    why = (f"MIN tu umí vynutit ≤ {best}, ale MAX výše už má "
                           f"způsob, jak získat ≥ {fmt(alpha)}")
                trace.append(Event("prune", node, value=best, alpha=alpha,
                                   beta=beta, pruned=rest,
                                   text=f"ŘEZ (α ≥ β): {why}. "
                                        f"Přeskakuji {moves_count(len(rest))}."))
            break

    # Pokud se v tomto podstromu něco prořezalo, vrácená hodnota nemusí být
    # skutečná minimaxová hodnota. Přesná je stále, pokud leží ostře uvnitř
    # původního okna (alpha0, beta0); jinak je to jen mez:
    #   best >= beta0  ->  skutečná hodnota >= best
    #   best <= alpha0 ->  skutečná hodnota <= best
    # Rodič se v obou případech rozhodne stejně, jako kdyby znal přesnou hodnotu.
    pruned_below = any(e.kind == "prune" for e in trace[first_event:])
    bound = ""
    if pruned_below and best >= beta0:
        bound = "≥"
    elif pruned_below and best <= alpha0:
        bound = "≤"
    note = {"": "", "≥": " (pouze dolní mez)",
            "≤": " (pouze horní mez)"}[bound]
    trace.append(Event("return", node, value=best, alpha=alpha, beta=beta,
                       bound=bound,
                       text=f"Návrat {bound}{best} z: {node.name()}{note}"))
    return best


def run_search(root, mode):
    trace = []
    if mode == "none":
        minimax(root, trace)
    else:
        alphabeta(root, -INF, INF, trace)
    return trace


# =========================================================================
# 3. Rozložení stromu: listy dostanou po sobě jdoucí x-ové souřadnice,
#    rodič leží uprostřed nad svými potomky.
# =========================================================================

LEAF_GAP = 62       # vodorovná vzdálenost sousedních listů
LEVEL_GAP = 118     # svislá vzdálenost úrovní
NODE_W, NODE_H = 56, 74
MARGIN_X, MARGIN_Y = 90, 62


def layout(root):
    counter = [0]

    def place(node, depth):
        node.depth = depth
        if node.is_leaf():
            node.x = counter[0]
            counter[0] += 1
        else:
            for _, _, child in node.children:
                place(child, depth + 1)
            first = node.children[0][2]
            last = node.children[-1][2]
            node.x = (first.x + last.x) / 2

    place(root, 0)
    for node in all_nodes(root):
        node.px = MARGIN_X + node.x * LEAF_GAP
        node.py = MARGIN_Y + node.depth * LEVEL_GAP


# =========================================================================
# 4. Grafické rozhraní
# =========================================================================

COLORS = {
    "unseen": ("white", "#999999", "#999999"),   # výplň, obrys, text
    "open":   ("#fff3b0", "#333333", "#000000"),
    "done":   ("#d3f0d8", "#333333", "#000000"),
    "pruned": ("#e4e4e4", "#bbbbbb", "#aaaaaa"),
}
CURRENT_OUTLINE = "#e8590c"

def trace_font(size):
    """Neproporcionální písmo, které má i znaky α, β, ≤, ≥, ∞ a →.

    Tk na Windows pod jménem "Courier" použije staré bitmapové písmo bez
    těchto znaků, proto vybereme první dostupné z několika lepších písem.
    """
    available = set(tkfont.families())
    for name in ("Consolas", "DejaVu Sans Mono", "Menlo", "Courier New"):
        if name in available:
            return (name, size)
    return ("Helvetica", size)


MODES = [("a) minimax bez prořezávání", "none"),
         ("b) alfa-beta, nejdřív dobré tahy", "good"),
         ("c) alfa-beta, nejdřív špatné tahy", "bad")]


class App:
    def __init__(self, master, verbose=False):
        self.master = master
        self.verbose = verbose  # zobrazovat vysvětlení kroků a jejich výpis?
        master.title("Minimax a alfa-beta prořezávání: hra s mincemi")
        self.coins = list(START_COINS)
        self.mode = tk.StringVar(value="none")
        self.step = 0           # počet již zobrazených událostí
        self.playing = False
        self.build_widgets()
        self.new_search()

    # ----- ovládací prvky ---------------------------------------------------

    def build_widgets(self):
        top = tk.Frame(self.master)
        top.pack(side=tk.TOP, fill=tk.X, padx=6, pady=4)

        tk.Label(top, text="Mince:").pack(side=tk.LEFT)
        self.coin_entry = tk.Entry(top, width=14)
        self.coin_entry.insert(0, " ".join(map(str, self.coins)))
        self.coin_entry.pack(side=tk.LEFT)
        self.coin_entry.bind("<Return>", lambda e: self.new_game())
        tk.Button(top, text="Nová hra", command=self.new_game).pack(
            side=tk.LEFT, padx=(4, 16))

        for text, value in MODES:
            tk.Radiobutton(top, text=text, value=value, variable=self.mode,
                           command=self.new_search).pack(side=tk.LEFT)

        controls = tk.Frame(self.master)
        controls.pack(side=tk.TOP, fill=tk.X, padx=6)
        tk.Button(controls, text="⏮ Znovu", command=self.reset).pack(side=tk.LEFT)
        tk.Button(controls, text="◀ Zpět", command=self.back).pack(side=tk.LEFT)
        tk.Button(controls, text="Krok ▶", command=self.forward).pack(side=tk.LEFT)
        self.play_button = tk.Button(controls, text="▶▶ Přehrát", width=10,
                                     command=self.toggle_play)
        self.play_button.pack(side=tk.LEFT)
        tk.Button(controls, text="⏭ Konec", command=self.to_end).pack(side=tk.LEFT)
        tk.Label(controls, text="  rychlost:").pack(side=tk.LEFT)
        self.speed = tk.Scale(controls, from_=1, to=10, orient=tk.HORIZONTAL,
                              showvalue=False, length=100)
        self.speed.set(4)
        self.speed.pack(side=tk.LEFT)
        self.counter = tk.Label(controls, font=("Helvetica", 11, "bold"))
        self.counter.pack(side=tk.LEFT, padx=16)

        if self.verbose:
            self.build_explanations()

        # strom
        frame = tk.Frame(self.master)
        frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=6)
        self.canvas = tk.Canvas(frame, bg="white")
        xs = tk.Scrollbar(frame, orient=tk.HORIZONTAL, command=self.canvas.xview)
        ys = tk.Scrollbar(frame, orient=tk.VERTICAL, command=self.canvas.yview)
        self.canvas.config(xscrollcommand=xs.set, yscrollcommand=ys.set)
        xs.pack(side=tk.BOTTOM, fill=tk.X)
        ys.pack(side=tk.RIGHT, fill=tk.Y)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.master.bind("<Right>", self.shortcut(self.forward))
        self.master.bind("<Left>", self.shortcut(self.back))
        self.master.bind("<space>", self.shortcut(self.toggle_play))
        self.master.bind("<Home>", self.shortcut(self.reset))
        # kliknutím do stromu se vrátí fokus z pole s mincemi
        self.canvas.bind("<Button-1>", lambda e: self.canvas.focus_set())

    def build_explanations(self):
        """Panely, které se zobrazují jen s přepínačem --verbose."""
        # vysvětlení aktuálního kroku
        self.status = tk.Label(self.master, anchor="w", justify=tk.LEFT,
                               font=("Helvetica", 12), wraplength=1300,
                               bg="#f4f4f4", padx=8, pady=6)
        self.status.pack(side=tk.TOP, fill=tk.X, padx=6, pady=4)

        # historie všech dosavadních kroků (kliknutím na řádek se na něj skočí)
        bottom = tk.Frame(self.master)
        bottom.pack(side=tk.BOTTOM, fill=tk.X, padx=6, pady=4)
        self.history = tk.Listbox(bottom, height=7, font=trace_font(10))
        scroll = tk.Scrollbar(bottom, command=self.history.yview)
        self.history.config(yscrollcommand=scroll.set)
        self.history.pack(side=tk.LEFT, fill=tk.X, expand=True)
        scroll.pack(side=tk.LEFT, fill=tk.Y)
        self.history.bind("<<ListboxSelect>>", self.jump_from_history)

    def shortcut(self, action):
        """Klávesová zkratka, která se nespustí při psaní do pole s mincemi."""
        def handler(event):
            if isinstance(event.widget, tk.Entry):
                return      # mezerník a šipky tu slouží k úpravě textu
            action()
        return handler

    # ----- (nový) začátek ---------------------------------------------------

    def new_game(self):
        text = self.coin_entry.get().replace(",", " ")
        try:
            coins = [int(t) for t in text.split()]
        except ValueError:
            messagebox.showerror("Mince", "Zadejte prosím celá čísla.")
            return
        if not 1 <= len(coins) <= 6:
            messagebox.showerror("Mince", "Použijte 1 až 6 mincí "
                                 "(4 se vejdou na obrazovku, u 5 je potřeba "
                                 "posouvat).")
            return
        self.coins = coins
        self.canvas.focus_set()     # aby zase fungovaly klávesové zkratky
        self.new_search()

    def new_search(self):
        """Sestaví strom pro zvolený režim a zaznamená průběh prohledávání."""
        self.pause()
        self.root = build_tree(tuple(self.coins))
        order_tree(self.root, self.mode.get())
        layout(self.root)
        self.nodes = list(all_nodes(self.root))
        self.events = run_search(self.root, self.mode.get())
        self.step = 0
        self.redraw()
        self.canvas.xview_moveto(0)

    # ----- pohyb v záznamu ---------------------------------------------------

    def forward(self):
        if self.step < len(self.events):
            self.step += 1
            self.redraw()
        else:
            self.pause()

    def back(self):
        self.pause()
        if self.step > 0:
            self.step -= 1
            self.redraw()

    def reset(self):
        self.pause()
        self.step = 0
        self.redraw()

    def to_end(self):
        self.pause()
        self.step = len(self.events)
        self.redraw()

    def jump_from_history(self, _event):
        selection = self.history.curselection()
        if selection:
            self.pause()
            self.step = selection[0] + 1
            self.redraw()

    def toggle_play(self):
        if self.playing:
            self.pause()
        else:
            if self.step == len(self.events):
                self.step = 0
            self.playing = True
            self.play_button.config(text="⏸ Pauza")
            self.tick()

    def pause(self):
        self.playing = False
        if hasattr(self, "play_button"):
            self.play_button.config(text="▶▶ Přehrát")

    def tick(self):
        if not self.playing:
            return
        self.forward()
        if self.step < len(self.events):
            delay = int(2200 / self.speed.get())
            self.master.after(delay, self.tick)
        else:
            self.pause()

    # ----- přehrání událostí -------------------------------------------------

    def replay(self):
        """Jak vypadá každý uzel po prvních `self.step` událostech."""
        state = {node: {"status": "unseen", "value": None, "alpha": None,
                        "beta": None, "bound": ""} for node in self.nodes}
        for ev in self.events[:self.step]:
            s = state[ev.node]
            s["value"], s["alpha"], s["beta"] = ev.value, ev.alpha, ev.beta
            if ev.kind == "enter":
                s["status"] = "open"
            elif ev.kind in ("leaf", "return"):
                s["status"] = "done"
                s["bound"] = ev.bound
            elif ev.kind == "prune":
                for child in ev.pruned:
                    for n in all_nodes(child):
                        state[n]["status"] = "pruned"
        return state

    # ----- kreslení ----------------------------------------------------------

    def redraw(self):
        state = self.replay()
        current = self.events[self.step - 1] if self.step > 0 else None
        c = self.canvas
        c.delete("all")

        self.draw_header()
        self.draw_level_labels()
        for node in self.nodes:
            for move, gain, child in node.children:
                # hrana je "uříznutá" tam, kde začíná prořezaný podstrom
                cut = (state[child]["status"] == "pruned"
                       and state[node]["status"] != "pruned")
                self.draw_edge(node, child, move, state[child]["status"], cut)
        for node in self.nodes:
            is_current = current is not None and current.node is node
            self.draw_node(node, state[node], is_current)

        c.config(scrollregion=c.bbox("all"))
        self.update_texts(state, current)
        if current is not None:
            self.scroll_to(current.node)

    def draw_header(self):
        text = ("Mince: " + "  ".join(map(str, self.coins)) +
                "        hodnota = mince hráče MAX − mince hráče MIN        "
                "L1/L2 = vezmi 1/2 mince zleva,  "
                "P1/P2 = zprava")
        self.canvas.create_text(10, 12, text=text, anchor="w",
                                font=("Helvetica", 11))

    def draw_level_labels(self):
        depth = max(n.depth for n in self.nodes)
        for d in range(depth + 1):
            y = MARGIN_Y + d * LEVEL_GAP
            who = "MAX" if d % 2 == 0 else "MIN"
            self.canvas.create_text(10, y, text=who, anchor="w",
                                    font=("Helvetica", 11, "bold"),
                                    fill="#1864ab" if who == "MAX" else "#c92a2a")

    def draw_edge(self, parent, child, move, status, cut):
        c = self.canvas
        x1, y1 = parent.px, parent.py + NODE_H / 2
        x2, y2 = child.px, child.py - NODE_H / 2
        if status == "pruned":
            c.create_line(x1, y1, x2, y2, fill="#bbbbbb", dash=(4, 3))
        elif status == "unseen":
            c.create_line(x1, y1, x2, y2, fill="#cccccc")
        else:
            c.create_line(x1, y1, x2, y2, fill="#333333", width=2)
        # popisek tahu, umístěný o něco blíž k potomkovi
        lx, ly = x1 + 0.6 * (x2 - x1), y1 + 0.6 * (y2 - y1)
        label = c.create_text(lx, ly, text=move, font=("Helvetica", 10),
                              fill="#aaaaaa" if status == "pruned" else "#555555")
        box = c.create_rectangle(c.bbox(label), fill="white", outline="")
        c.tag_lower(box, label)
        if cut:
            mx, my = x1 + 0.35 * (x2 - x1), y1 + 0.35 * (y2 - y1)
            c.create_text(mx, my, text="✂", fill="#e03131",
                          font=("Helvetica", 14, "bold"))

    def draw_node(self, node, s, is_current):
        c = self.canvas
        fill, outline, text_color = COLORS[s["status"]]
        width = 1
        if is_current:
            outline, width = CURRENT_OUTLINE, 4
        dash = (3, 2) if s["status"] == "pruned" else None

        x, y, w, h = node.px, node.py, NODE_W / 2, NODE_H / 2
        if node.max_to_move:          # MAX: obyčejný obdélník
            c.create_rectangle(x - w, y - h, x + w, y + h, fill=fill,
                               outline=outline, width=width, dash=dash)
        else:                         # MIN: obdélník se zkosenými rohy
            k = 9
            points = [x - w + k, y - h, x + w - k, y - h, x + w, y - h + k,
                      x + w, y + h - k, x + w - k, y + h, x - w + k, y + h,
                      x - w, y + h - k, x - w, y - h + k]
            c.create_polygon(points, fill=fill, outline=outline, width=width,
                             dash=dash)

        # horní řádek: mince, které ještě leží na stole
        coins = " ".join(map(str, node.remaining)) or "–"
        c.create_text(x, y - 25, text=coins, fill="#888888",
                      font=("Helvetica", 9))

        # uprostřed: (dosavadní) hodnota uzlu
        v = s["value"]
        if v is None or v in (INF, -INF):
            value_text = "?" if s["status"] == "open" else ""
        else:
            value_text = s["bound"] + str(v)
        weight = "bold" if s["status"] == "done" else "normal"
        c.create_text(x, y - 7, text=value_text, fill=text_color,
                      font=("Helvetica", 15, weight))

        # dole: alfa a beta, každá na svém řádku (jen v režimech s alfa-beta)
        if s["alpha"] is not None and s["status"] != "pruned":
            c.create_text(x, y + 11, text=f"α {fmt(s['alpha'])}",
                          fill="#1864ab", font=("Helvetica", 11, "bold"))
            c.create_text(x, y + 25, text=f"β {fmt(s['beta'])}",
                          fill="#c92a2a", font=("Helvetica", 11, "bold"))

    def update_texts(self, state, current):
        visited = sum(1 for s in state.values()
                      if s["status"] in ("open", "done"))
        pruned = sum(1 for s in state.values() if s["status"] == "pruned")
        self.counter.config(
            text=f"krok {self.step}/{len(self.events)}     "
                 f"navštívené uzly: {visited} z {len(self.nodes)}     "
                 f"prořezané: {pruned}")

        if not self.verbose:
            return

        if current is None:
            self.status.config(text="Stiskněte Krok ▶ (nebo šipku vpravo) "
                                    "a prohledávání začne v kořeni.")
        else:
            node = current.node
            mine = self.status_line(node)
            self.status.config(text=f"{current.text}\n{mine}")

        self.history.delete(0, tk.END)
        for i, ev in enumerate(self.events[:self.step], start=1):
            indent = "  " * ev.node.depth
            self.history.insert(tk.END, f"{i:3}  {indent}{ev.text}")
        if self.step:
            self.history.see(tk.END)

    def status_line(self, node):
        coins = " ".join(map(str, node.remaining)) or "žádné"
        moves = " ".join(node.path) or "(začátek)"
        return (f"Dosavadní tahy: {moves}    mince na stole: {coins}    "
                f"MAX − MIN zatím: {node.score}    "
                + ("konec hry" if node.is_leaf()
                   else f"na tahu je {node.player()}"))

    def scroll_to(self, node):
        """Posune plátno vodorovně tak, aby byl uzel `node` vidět."""
        c = self.canvas
        left = c.canvasx(0)
        right = left + c.winfo_width()
        if left + 40 <= node.px <= right - 40:
            return
        x0, _, x1, _ = c.bbox("all")
        target = node.px - c.winfo_width() / 2
        c.xview_moveto(max(0.0, (target - x0) / (x1 - x0)))


def main():
    parser = argparse.ArgumentParser(
        description="Minimax a alfa-beta prořezávání: hra s mincemi")
    parser.add_argument("-v", "--verbose", action="store_true",
                        help="zobrazit slovní vysvětlení kroků a jejich výpis")
    args = parser.parse_args()

    root = tk.Tk()
    width = min(1500, root.winfo_screenwidth() - 40)
    height = min(900, root.winfo_screenheight() - 80)
    root.geometry(f"{width}x{height}")
    App(root, verbose=args.verbose)
    root.mainloop()


if __name__ == "__main__":
    main()
