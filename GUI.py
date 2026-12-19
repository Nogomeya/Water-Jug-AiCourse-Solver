"""Water Jug Studio. All search logic lives in the shared solver modules."""
import csv
import json
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from comparison import compare_algorithms, build_comparison_table, run_search
from console import print_full_report, print_solution_steps
from problem import INITIAL_STATE, get_successors, validate_inputs, is_goal
from visualization import draw_jugs
from welcome import WelcomeScreen

HISTORY = Path(__file__).with_name("water_jug_history.json")
PAGES = ("Dashboard", "Simulator", "Battle Mode", "Search Explorer", "Analytics", "History")
DARK = dict(bg="#091322", card="#122238", text="#edf5ff", muted="#a3b8d3",
            accent="#53cafa", green="#42e0ac", goal="#ffbf55", soft="#213954")
LIGHT = dict(bg="#edf3fa", card="#ffffff", text="#112943", muted="#48637c",
             accent="#0075ae", green="#007553", goal="#bf6100", soft="#deecfa")


class WaterJugStudio(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Water Jug Studio")
        self.geometry(f"{min(self.winfo_screenwidth()-32,1280)}x{min(self.winfo_screenheight()-85,800)}")
        self.minsize(920, 610)
        self.theme = DARK
        self.args = (4, 3, 2)
        self.algo = tk.StringVar(self, "BFS")
        self.speed = tk.IntVar(self, 750)
        self.job = None
        self.result = None
        self.index = 0
        self.jug_state = INITIAL_STATE
        try:
            self.history = json.loads(HISTORY.read_text(encoding="utf8"))
            if not isinstance(self.history, list):
                self.history = []
        except (ValueError, OSError):
            self.history = []
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.show("Welcome")

    def frame(self, parent, side="top", grow=False, card=False, pad=0):
        f = tk.Frame(parent, bg=self.theme["card"] if card else parent["bg"],
                     padx=pad, pady=pad)
        f.pack(side=side, fill="both" if grow else ("x" if side in ("top","bottom") else "y"),
               expand=grow, padx=4, pady=4)
        return f

    def label(self, parent, text, size=12, color="text", bold=False, side="top"):
        widget = tk.Label(parent, text=text, bg=parent["bg"], fg=self.theme[color],
                          font=("Helvetica", size, "bold" if bold else "normal"),
                          anchor="w", justify="left")
        widget.pack(side=side, fill="x", padx=4, pady=3)
        return widget

    def button(self, parent, text, fn, primary=False, side="left"):
        # A keyboard-accessible label keeps custom colors on macOS and Windows.
        bg = "#076eaf" if primary else self.theme["soft"]
        b = tk.Label(parent, text=text, bg=bg, fg="white" if primary else self.theme["text"],
                     font=("Helvetica", 11, "bold"), cursor="hand2", padx=10, pady=7,
                     takefocus=True, highlightthickness=1, highlightbackground=bg,
                     highlightcolor=self.theme["accent"])
        b.pack(side=side, fill="x", padx=3, pady=3)
        for event in ("<ButtonRelease-1>", "<Return>", "<space>"):
            b.bind(event, lambda e: fn())
        b.bind("<Enter>", lambda e: b.configure(highlightbackground=self.theme["accent"]))
        b.bind("<Leave>", lambda e: b.configure(highlightbackground=bg))
        return b

    def stop(self):
        if self.job is not None:
            self.after_cancel(self.job)
            self.job = None

    def close(self):
        self.stop()
        self.destroy()

    def toggle(self):
        self.theme = LIGHT if self.theme is DARK else DARK
        self.show(self.page)

    def show(self, name):
        self.stop()
        self.page = name
        if hasattr(self, "root_panel"):
            self.root_panel.destroy()
        self.configure(bg=self.theme["bg"])
        self.root_panel = self.frame(self, grow=True)
        if name == "Welcome":
            WelcomeScreen(self.root_panel, lambda: self.show("Dashboard"))
            return
        nav = self.frame(self.root_panel, "left", card=True, pad=10)
        self.label(nav, "WATER JUG", 17, "accent", True)
        self.label(nav, "STUDIO    /    AI  07", 10, "muted")
        self.frame(nav, pad=6)
        self.button(nav, "Welcome", lambda: self.show("Welcome"), side="top")
        for item in PAGES:
            self.button(nav, item, lambda p=item: self.show(p), name==item, "top")
        self.button(nav, "Light mode" if self.theme is DARK else "Dark mode", self.toggle, side="bottom")
        self.body = self.frame(self.root_panel, grow=True, pad=6)
        header = self.frame(self.body)
        self.label(header, name, 21, bold=True, side="left")
        self.label(header, "A  {} L     /     B  {} L     /     Target  {} L".format(*self.args),
                   11, "muted", side="right")
        builders = (self.dashboard, self.simulator, self.battle, self.explorer,
                    self.analytics, self.history_page)
        builders[PAGES.index(name)]()

    def canvas(self, parent, paint):
        c = tk.Canvas(parent, bg=self.theme["card"], highlightthickness=0, width=1, height=1)
        c.pack(fill="both", expand=True, padx=3, pady=3)
        c.bind("<Configure>", lambda e: paint(c))
        return c

    def dashboard(self):
        row = self.frame(self.body)
        for title, value in [("CAPACITIES", f"{self.args[0]} L / {self.args[1]} L"),
                             ("TARGET", f"{self.args[2]} L"), ("SAVED RUNS", len(self.history))]:
            card = self.frame(row, "left", True, True, 9)
            self.label(card, title, 10, "muted", True)
            self.label(card, str(value), 18, bold=True)
        buttons = self.frame(self.body)
        self.button(buttons, "Open simulator", lambda: self.show("Simulator"), True)
        self.button(buttons, "Compare BFS vs DFS", lambda: self.show("Battle Mode"))
        recent = self.frame(self.body, "bottom", card=True, pad=7)
        self.label(recent, "Recent experiments", 12, bold=True)
        if not self.history:
            self.label(recent, "Run a search to start your local history.", 11, "muted")
        for r in self.history[:2]:
            self.label(recent, self.describe(r), 10, "muted")
        middle = self.frame(self.body, grow=True)
        hero = self.frame(middle, "left", grow=True, card=True, pad=8)
        self.label(hero, "Current state   •   dashed line = target", 11, "muted")
        self.canvas(hero, lambda c: self.draw(c, self.jug_state))

        compare = self.frame(middle, "left", grow=True, card=True, pad=8)
        self.label(compare, "Solution moves   /   current puzzle", 11, "muted")
        pair = compare_algorithms(*self.args)
        def paint(c):
            c.delete("all")
            w, h = c.winfo_width(), c.winfo_height()
            if not pair[0]["found"]:
                c.create_text(w/2, h/2, text="No solution", fill=self.theme["text"])
                return
            scale = max(r["steps"] for r in pair) or 1
            for i, result in enumerate(pair):
                y = h*(.28+.42*i)
                color = self.theme["accent" if i==0 else "green"]
                c.create_text(10, y-18, text=result["algorithm"], anchor="w", fill=color)
                c.create_text(w-10, y-18, text=str(result["steps"]), anchor="e", fill=self.theme["text"])
                c.create_rectangle(10,y,w-10,y+12,fill=self.theme["soft"],outline="")
                c.create_rectangle(10,y,10+(w-20)*result["steps"]/scale,y+12,fill=color,outline="")
        self.canvas(compare, paint)

    def draw(self, c, state, moving=False):
        draw_jugs(c, state, self.args[:2], self.args[2], self.theme, moving)

    def pick_algorithm(self, row):
        ttk.Combobox(row, values=("BFS", "DFS"), width=5, textvariable=self.algo,
                     state="readonly").pack(side="left", padx=5)

    def simulator(self):
        row = self.frame(self.body, card=True, pad=5)
        self.inputs = []
        for title, value in zip(("A", "B", "Target"), self.args):
            self.label(row, title, 11, side="left")
            entry = ttk.Entry(row, width=5)
            entry.insert(0, str(value))
            entry.pack(side="left", padx=2)
            self.inputs.append(entry)
        self.pick_algorithm(row)
        self.button(row, "Apply", self.apply)
        self.button(row, "Solve", self.solve, True)
        self.button(row, "Reset", self.reset)
        controls = self.frame(self.body, "bottom", card=True, pad=4)
        self.status = self.label(controls, "", 12, "accent", True)
        row = self.frame(controls)
        for title, fn in [("Start", lambda: self.go(0)), ("Previous", lambda: self.go(self.index-1)),
                          ("Next", lambda: self.go(self.index+1)), ("Play", self.play),
                          ("Pause", self.pause)]:
            self.button(row, title, fn, title=="Play")
        self.label(row, "ms / step", 10, "muted", side="left")
        ttk.Combobox(row, values=(350, 500, 750, 1000, 1500), textvariable=self.speed,
                     state="readonly", width=5).pack(side="left")
        row = self.frame(controls)
        for name in ("Fill Jug A", "Fill Jug B", "Empty Jug A", "Empty Jug B", "Pour A into B", "Pour B into A"):
            self.button(row, name.replace("Jug ", "").replace("into", "→"), lambda n=name: self.manual(n))
        row = self.frame(controls)
        self.button(row, "Export CSV", lambda: self.export("csv"))
        self.button(row, "Export TXT", lambda: self.export("txt"))
        self.label(row, "Dashed line = target", 10, "muted", side="right")
        self.view = self.canvas(self.body, lambda c: self.draw(c, self.jug_state))
        self.update_status()

    def apply(self):
        try:
            args = tuple(int(e.get()) for e in self.inputs)
            if not validate_inputs(*args):
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid input", "Use positive integer capacities and a nonnegative integer target.")
            return False
        self.args = args
        self.result, self.jug_state, self.index = None, INITIAL_STATE, 0
        self.show("Simulator")
        return True

    def reset(self):
        self.stop()
        self.result, self.jug_state, self.index = None, INITIAL_STATE, 0
        self.show("Simulator")

    def solve(self):
        if not self.apply():
            return
        self.result = run_search(*self.args, self.algo.get())
        print_solution_steps(self.result)
        self.save(self.result)
        self.update_status()

    def update_status(self, action="Manual mode"):
        r = self.result
        if r and not r["found"]:
            text = "No solution. Check the maximum capacity and the GCD."
        elif r:
            move = r["actions"][self.index-1] if self.index else "Start"
            text = f"{r['algorithm']}    {self.index} / {r['steps']}    {move}    {self.jug_state}"
        else:
            text = f"{action}    {self.jug_state}"
        if is_goal(self.jug_state, self.args[2]):
            text += "    •    Target reached"
        self.status.configure(text=text)

    def pause(self):
        self.stop()
        self.draw(self.view, self.jug_state)

    def animate(self, old, auto=False):
        self.stop()
        self.update_status()
        # Smoothly interpolate only the display. The actual state stays integral.
        def tick(frame):
            self.job = None
            if frame < 12:
                t = frame/12
                t = t*t*(3-2*t)
                levels = [x+(y-x)*t for x, y in zip(old, self.jug_state)]
                self.draw(self.view, levels, True)
                self.job = self.after(18, tick, frame+1)
            else:
                self.draw(self.view, self.jug_state)
                if auto and self.index < self.result["steps"]:
                    self.job = self.after(max(10, self.speed.get()-216), self.go, self.index+1, True)
        tick(0)

    def go(self, i, auto=False):
        if self.result and self.result["found"] and 0 <= i <= self.result["steps"]:
            old = self.jug_state
            self.index = i
            self.jug_state = self.result["path"][i]
            self.animate(old, auto)

    def play(self):
        if not self.result or not self.result["found"]:
            messagebox.showinfo("Playback", "Select Solve first.")
        elif self.result["steps"]:
            if self.index == self.result["steps"]:
                self.index, self.jug_state = 0, INITIAL_STATE
            self.go(self.index+1, True)

    def manual(self, action):
        for state, name in get_successors(self.jug_state, *self.args[:2]):
            if action == name:
                old = self.jug_state
                self.jug_state, self.result, self.index = state, None, 0
                self.animate(old)
                self.update_status(action)
                return
        self.status.configure(text="That move would leave both jugs unchanged.")

    def battle(self):
        row = self.frame(self.body)
        self.button(row, "Run BFS vs DFS", self.race, True)
        self.button(row, "Pause", self.stop)
        self.button(row, "Replay", lambda: self.race(False))
        self.note = self.label(self.body, "One move per tick. Animation speed is independent of computation time.", 11, "muted")
        self.board = self.frame(self.body, grow=True)
        self.race(False)

    def race(self, record=True):
        self.stop()
        for child in self.board.winfo_children():
            child.destroy()
        pair = compare_algorithms(*self.args)
        if record:
            print_full_report(pair, build_comparison_table(pair))
            for r in pair:
                self.save(r)
        best = min(r["steps"] for r in pair)
        views = []
        for r in pair:
            card = self.frame(self.board, "left", True, True, 6)
            self.label(card, r["algorithm"], 17, "accent", True)
            moves = f"{r['steps']} moves" if r["found"] else "No solution"
            if r["found"] and r["steps"] == best:
                moves += "   /   shortest"
            self.label(card, moves, 13, "green" if r["found"] else "goal", True)
            self.label(card, f"{r['expanded_nodes']} expanded   •   {r['time_ms']:.4f} ms", 11)
            self.label(card, f"{r['visited_count']} visited   •   Peak frontier {r['max_frontier']}", 10, "muted")
            status = self.label(card, "Start", 11)
            c = self.canvas(card, lambda canvas: None)
            views.append((r, c, status))

        def tick(step):
            self.job = None
            for r, c, status in views:
                i = min(step, r["steps"])
                state = r["path"][i] if r["found"] else INITIAL_STATE
                move = r["actions"][i-1] if i else "Start"
                status.configure(text=f"{i} / {r['steps']}    {move}" if r["found"] else "GCD or capacity check failed")
                c.bind("<Configure>", lambda e, view=c, s=state: self.draw(view, s))
                self.draw(c, state)
            if step < max(r["steps"] for r in pair):
                self.job = self.after(self.speed.get(), tick, step+1)
        tick(0)

    def table(self, columns, rows):
        panel = self.frame(self.body, grow=True)
        table = ttk.Treeview(panel, columns=columns, show="headings")
        bar = ttk.Scrollbar(panel, command=table.yview)
        table.configure(yscrollcommand=bar.set)
        bar.pack(side="right", fill="y")
        table.pack(fill="both", expand=True)
        for name in columns:
            table.heading(name, text=name)
            table.column(name, anchor="center", width=155 if name=="Date" else 76, minwidth=45)
        for row in rows:
            table.insert("", "end", values=row)
        return table

    def explorer(self):
        row = self.frame(self.body)
        self.pick_algorithm(row)
        self.button(row, "Explore", lambda: self.show("Search Explorer"), True)
        r = run_search(*self.args, self.algo.get())
        text = f"{r['visited_count']} discovered   •   {r['expanded_nodes']} expanded   •   {r['steps']} moves"
        self.label(self.body, text if r["found"] else "No solution. Search skipped after the feasibility check.")
        states = r["expanded_order"] + ([r["goal_state"]] if r["found"] else [])
        moves = dict(zip(r["path"], ["Start"]+r["actions"]))
        self.table(["Order", "Jug A", "Jug B", "Status", "Solution path"],
                   [(i, a, b, "Goal" if (a,b)==r["goal_state"] else "Expanded", moves.get((a,b), ""))
                    for i, (a,b) in enumerate(states, 1)])

    def analytics(self):
        pair = compare_algorithms(*self.args)
        self.label(self.body, "Current problem   /   Each chart uses its own scale", 11, "muted")
        for title, key in [("Solution moves", "steps"), ("Expanded states", "expanded_nodes"),
                           ("Maximum frontier", "max_frontier"), ("Execution time (ms)", "time_ms")]:
            panel = self.frame(self.body, grow=True, card=True, pad=3)
            self.label(panel, title, 11, bold=True)
            limit = max(r[key] for r in pair) or 1
            def chart(c, metric=key, maximum=limit):
                c.delete("all")
                w, h = c.winfo_width(), c.winfo_height()
                for i, r in enumerate(pair):
                    y = h*(.25+i*.5)
                    value = r[metric]
                    color = self.theme["accent" if i==0 else "green"]
                    c.create_text(7, y, text=r["algorithm"], anchor="w", fill=color)
                    c.create_rectangle(66, y-5, w-105, y+5, fill=self.theme["soft"], outline="")
                    c.create_rectangle(66, y-5, 66+(w-171)*value/maximum, y+5, fill=color, outline="")
                    text = f"{value:.4f}" if metric=="time_ms" else str(value)
                    if metric=="steps" and not r["found"]:
                        text = "N/A"
                    c.create_text(w-8, y, text=text, anchor="e", fill=self.theme["text"])
            self.canvas(panel, chart)

    def save(self, r):
        a, b, goal = self.args
        self.history.insert(0, dict(timestamp=datetime.now().isoformat(timespec="seconds"),
            algorithm=r["algorithm"], capacity_a=a, capacity_b=b, target=goal,
            moves=r["steps"] if r["found"] else None, found=r["found"],
            expanded=r["expanded_nodes"], generated=r["visited_count"],
            max_frontier=r["max_frontier"], time_ms=round(r["time_ms"], 5),
            path=[dict(state=s, action=m) for s,m in zip(r["path"], ["Start"]+r["actions"])]))
        self.history = self.history[:250]
        self.persist()

    def persist(self):
        try:
            HISTORY.write_text(json.dumps(self.history, indent=2), encoding="utf8")
        except OSError as exc:
            messagebox.showwarning("Cannot save history", str(exc))

    def describe(self, r):
        result = f"{r['moves']} moves" if r["found"] else "No solution"
        return f"{r['algorithm']}    •    {r['capacity_a']} L / {r['capacity_b']} L    •    Target {r['target']} L    •    {result}"

    def history_page(self):
        row = self.frame(self.body)
        self.button(row, "Export history CSV", lambda: self.export("history"), True)
        self.button(row, "Clear history", self.clear_history)
        self.table(["Date", "Search", "A / B", "Goal", "Moves", "Expanded", "ms"],
                   [(r["timestamp"].replace("T"," "), r["algorithm"],
                     f"{r['capacity_a']} / {r['capacity_b']}", r["target"],
                     r["moves"] if r["found"] else "N/A", r["expanded"], r["time_ms"])
                    for r in self.history])

    def clear_history(self):
        if messagebox.askyesno("Clear history", "Remove all saved experiments?"):
            self.history = []
            self.persist()
            self.show("History")

    def export(self, kind):
        r = self.result
        if kind != "history" and not (r and r["found"]):
            messagebox.showinfo("Export", "Find a solution first.")
            return
        ext = "txt" if kind=="txt" else "csv"
        path = filedialog.asksaveasfilename(defaultextension="."+ext, initialfile=f"water_jug_{kind}.{ext}")
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8-sig", newline="") as f:
                writer = csv.writer(f)
                if kind=="history":
                    fields = "timestamp algorithm capacity_a capacity_b target found moves expanded generated max_frontier time_ms".split()
                    writer.writerow(fields)
                    writer.writerows([item.get(k) for k in fields] for item in self.history)
                else:
                    if kind=="csv":
                        writer.writerow(["Step", "Action", "Jug A", "Jug B"])
                    else:
                        print(r["algorithm"], "A / B / target", self.args, file=f)
                    for i, (state, action) in enumerate(zip(r["path"], ["Start"]+r["actions"])):
                        if kind=="csv":
                            writer.writerow([i, action, *state])
                        else:
                            print(i, action, state, file=f)
        except OSError as exc:
            messagebox.showerror("Export failed", str(exc))


if __name__ == "__main__":
    WaterJugStudio().mainloop()
