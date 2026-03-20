import tkinter as tk
from tkinter import filedialog, messagebox
import copy


class RosterEditor:
    def __init__(self, root):
        self.root = root
        self.root.title("TSB Roster Editor (Depth Chart Edition)")

        self.lines = []
        self.history = []
        self.filtered_indices = []
        self.teams = []
        self.selected_index = None

        tk.Button(root, text="Load File", command=self.load_file).pack()

        self.team_var = tk.StringVar()
        self.team_menu = tk.OptionMenu(root, self.team_var, "")
        self.team_menu.pack(fill="x")

        tk.Button(root, text="Apply Team Filter", command=self.filter_team).pack()

        self.search_var = tk.StringVar()
        tk.Entry(root, textvariable=self.search_var).pack(fill="x")
        tk.Button(root, text="Search", command=self.search).pack()

        frame = tk.Frame(root)
        frame.pack()

        scrollbar = tk.Scrollbar(frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.listbox = tk.Listbox(
            frame,
            width=120,
            height=18,
            yscrollcommand=scrollbar.set,
            selectbackground="lightblue"
        )
        self.listbox.pack(side=tk.LEFT, fill=tk.BOTH)
        scrollbar.config(command=self.listbox.yview)

        self.listbox.bind("<Double-Button-1>", self.quick_select)
        self.listbox.bind("<MouseWheel>", self.on_mousewheel)

        tk.Button(root, text="Undo", command=self.undo).pack()
        tk.Button(root, text="Delete Player", command=self.delete_player).pack()

        tk.Label(root, text="Trade Mode:").pack()
        self.trade_mode = tk.StringVar(value="MOVE")
        tk.OptionMenu(root, self.trade_mode, "MOVE", "SWAP", "BALANCED").pack()

        tk.Label(root, text="Trade (name -> team):").pack()
        self.trade_text = tk.Text(root, height=6)
        self.trade_text.pack(fill="x")

        tk.Button(root, text="Execute Trade", command=self.run_trade).pack()
        tk.Button(root, text="Save New File", command=self.save_file).pack()

    # ---------- BASIC ----------
    def save_state(self):
        self.history.append(copy.deepcopy(self.lines))

    def undo(self):
        if self.history:
            self.lines = self.history.pop()
            self.refresh_view()

    def load_file(self):
        path = filedialog.askopenfilename()
        if not path:
            return
        with open(path, "r") as f:
            self.lines = f.readlines()

        self.history.clear()
        self.extract_teams()
        self.populate_list(range(len(self.lines)))

    def extract_teams(self):
        self.teams = []
        for line in self.lines:
            if line.startswith("TEAM"):
                name = line.split("=")[1].split()[0].strip()
                self.teams.append(name)

        menu = self.team_menu["menu"]
        menu.delete(0, "end")
        for t in self.teams:
            menu.add_command(label=t, command=lambda v=t: self.team_var.set(v))

    def populate_list(self, indices):
        self.listbox.delete(0, tk.END)
        self.filtered_indices = []

        for i in indices:
            if "," in self.lines[i]:
                self.listbox.insert(tk.END, self.lines[i].strip())
                self.filtered_indices.append(i)

    def refresh_view(self):
        self.populate_list(range(len(self.lines)))

    def on_mousewheel(self, event):
        self.listbox.yview_scroll(int(-1 * (event.delta / 120)), "units")

    # ---------- SEARCH ----------
    def filter_team(self):
        team = self.team_var.get().lower()
        indices = []
        capture = False

        for i, line in enumerate(self.lines):
            if line.startswith("TEAM"):
                capture = team in line.lower()
            elif capture and "," in line:
                indices.append(i)

        self.populate_list(indices)

    def search(self):
        term = self.search_var.get().lower()
        indices = [i for i, l in enumerate(self.lines) if term in l.lower()]
        self.populate_list(indices)

    # ---------- POSITION ----------
    def get_position(self, line):
        return line.split(",")[0].strip()

    def get_position_group(self, pos):
        if pos.startswith("QB"):
            return "QB"
        if pos.startswith("RB"):
            return "RB"
        if pos.startswith("WR"):
            return "WR"
        if pos.startswith("TE"):
            return "TE"
        return pos

    # ---------- DEPTH SHIFT ----------
    def insert_with_shift(self, team, new_line):
        pos = self.get_position(new_line)
        group = self.get_position_group(pos)

        # find team start/end
        start = None
        for i, line in enumerate(self.lines):
            if line.startswith("TEAM") and team in line.lower():
                start = i
                break

        if start is None:
            return

        end = len(self.lines)
        for i in range(start + 1, len(self.lines)):
            if self.lines[i].startswith("TEAM"):
                end = i
                break

        # collect same group players
        group_indices = []
        for i in range(start, end):
            if "," in self.lines[i]:
                p = self.get_position(self.lines[i])
                if self.get_position_group(p) == group:
                    group_indices.append(i)

        # insert at top of group
        insert_index = group_indices[0] if group_indices else start + 2

        self.lines.insert(insert_index, new_line)

    # ---------- QUICK SWAP ----------
    def quick_select(self, event):
        sel = self.listbox.curselection()
        if not sel:
            return

        idx = self.filtered_indices[sel[0]]

        if self.selected_index is None:
            self.selected_index = idx
            self.listbox.selection_clear(0, tk.END)
            self.listbox.selection_set(sel[0])
        else:
            self.save_state()
            self.lines[self.selected_index], self.lines[idx] = \
                self.lines[idx], self.lines[self.selected_index]
            self.selected_index = None
            self.refresh_view()

    # ---------- DELETE ----------
    def delete_player(self):
        sel = self.listbox.curselection()
        if not sel:
            return
        idx = self.filtered_indices[sel[0]]
        self.save_state()
        self.lines.pop(idx)
        self.refresh_view()

    # ---------- MOVE ----------
    def move_trade(self, trades):
        player_map = {}

        for name, _ in trades:
            for i, line in enumerate(self.lines):
                if name in line.lower():
                    player_map[name] = (i, line)
                    break

        indices = sorted([i for i, _ in player_map.values()], reverse=True)
        for i in indices:
            self.lines.pop(i)

        for name, team in trades:
            self.insert_with_shift(team, player_map[name][1])

    # ---------- SWAP ----------
    def swap_trade(self, trades):
        for name, team in trades:
            for i, line in enumerate(self.lines):
                if name in line.lower():
                    idx = i
                    break
            else:
                return

            pos = self.get_position(self.lines[idx])

            for i, line in enumerate(self.lines):
                if line.startswith("TEAM") and team in line.lower():
                    start = i
                    break

            for j in range(start, len(self.lines)):
                if "," in self.lines[j] and self.get_position(self.lines[j]) == pos:
                    self.lines[idx], self.lines[j] = self.lines[j], self.lines[idx]
                    break

    # ---------- BALANCED ----------
    def balanced_trade(self, trades):
        incoming = []

        for name, team in trades:
            for i, line in enumerate(self.lines):
                if name in line.lower():
                    incoming.append((i, line, team))
                    break

        indices = sorted([i for i, _, _ in incoming], reverse=True)
        for i in indices:
            self.lines.pop(i)

        for _, line, team in incoming:
            self.insert_with_shift(team, line)

    # ---------- RUN ----------
    def run_trade(self):
        self.save_state()

        trades = []
        text = self.trade_text.get("1.0", tk.END)

        for line in text.strip().split("\n"):
            if "->" in line:
                n, t = line.split("->")
                trades.append((n.strip().lower(), t.strip().lower()))

        mode = self.trade_mode.get()

        if mode == "MOVE":
            self.move_trade(trades)
        elif mode == "SWAP":
            self.swap_trade(trades)
        else:
            self.balanced_trade(trades)

        self.refresh_view()

    # ---------- SAVE ----------
    def save_file(self):
        path = filedialog.asksaveasfilename(defaultextension=".txt")
        if not path:
            return
        with open(path, "w") as f:
            f.writelines(self.lines)


root = tk.Tk()
app = RosterEditor(root)
root.mainloop()