import tkinter as tk
import random

class SudokuGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Sudoku Game")
        self.root.geometry("500x650")
        self.root.resizable(False, False)
        self.root.configure(bg="#f4f6f9")

        # Game Variables
        self.mistakes = 0
        self.max_mistakes = 3
        self.seconds = 0
        self.timer_running = True
        self.notes_mode = False
        self.game_over_shown = False
        self.selected_cell = None  # (row, col)
        self.end_overlay = None

        self.reset_game_state(first_run=True)

    def reset_game_state(self, first_run=False):
        if self.end_overlay is not None:
            self.end_overlay.destroy()
            self.end_overlay = None

        self.mistakes = 0
        self.seconds = 0
        self.timer_running = True
        self.notes_mode = False
        self.game_over_shown = False
        self.selected_cell = None

        self.solution, self.board = self.generate_sudoku(empty_cells=35)
        self.fixed_cells = [[self.board[r][c] != 0 for c in range(9)] for r in range(9)]
        self.notes = [[set() for _ in range(9)] for _ in range(9)]

        if first_run:
            self.setup_ui()
            self.update_timer()
        else:
            self.next_btn.pack_forget()
            self.mistakes_label.config(text=f"Mistakes: {self.mistakes}/{self.max_mistakes}")
            self.timer_label.config(text="Time: 00:00")
            self.solve_btn.config(text="Solve", state="normal")
            self.notes_btn.config(text="Notes: OFF", bg="#e0e6ed", fg="#2c3e50")
            self.notes_line.config(bg="#f4f6f9")
            self.refresh_board()
            self.update_timer()

    def generate_sudoku(self, empty_cells=35):
        """Generates a valid 9x9 Sudoku solution and removes cells to create a puzzle."""
        base = 3
        side = base * base

        def pattern(r, c):
            return (base * (r % base) + r // base + c) % side

        def shuffle(s):
            return random.sample(s, len(s))

        rBase = range(base)
        rows = [g * base + r for g in shuffle(rBase) for r in shuffle(rBase)]
        cols = [g * base + c for g in shuffle(rBase) for c in shuffle(rBase)]
        nums = shuffle(range(1, base * base + 1))

        solution = [[nums[pattern(r, c)] for c in cols] for r in rows]
        puzzle = [row[:] for row in solution]

        squares = side * side
        for p in random.sample(range(squares), empty_cells):
            puzzle[p // side][p % side] = 0

        return solution, puzzle

    def setup_ui(self):
        # --- Top Bar: Mistakes (Left) | Solve + Timer (Right) ---
        top_frame = tk.Frame(self.root, bg="#f4f6f9")
        top_frame.pack(pady=12, fill="x", padx=25)

        self.mistakes_label = tk.Label(
            top_frame,
            text=f"Mistakes: {self.mistakes}/{self.max_mistakes}",
            font=("Arial", 13, "bold"),
            fg="#d9534f",
            bg="#f4f6f9"
        )
        self.mistakes_label.pack(side="left")

        # Timer on the far right
        self.timer_label = tk.Label(
            top_frame,
            text="Time: 00:00",
            font=("Arial", 13, "bold"),
            fg="#2c3e50",
            bg="#f4f6f9"
        )
        self.timer_label.pack(side="right")

        # Solve Button immediately to the LEFT of Timer
        self.solve_btn = tk.Button(
            top_frame,
            text="Solve",
            font=("Arial", 11, "bold"),
            bg="#27ae60",
            fg="white",
            activebackground="#219150",
            activeforeground="white",
            relief="flat",
            padx=12,
            pady=2,
            cursor="hand2",
            command=self.solve_puzzle
        )
        self.solve_btn.pack(side="right", padx=(0, 12))

        # --- Sudoku 9x9 Grid ---
        grid_container = tk.Frame(self.root, bg="#2c3e50", bd=3)
        grid_container.pack(pady=5)

        self.cells = [[None for _ in range(9)] for _ in range(9)]
        self.subgrids = [[None for _ in range(3)] for _ in range(3)]

        for br in range(3):
            for bc in range(3):
                frame = tk.Frame(grid_container, bg="#2c3e50", bd=1)
                frame.grid(row=br, column=bc, padx=1, pady=1)
                self.subgrids[br][bc] = frame

        for r in range(9):
            for c in range(9):
                parent_box = self.subgrids[r // 3][c // 3]
                cell_wrapper = tk.Frame(parent_box, width=48, height=48, bg="#2c3e50")
                cell_wrapper.pack_propagate(False)
                cell_wrapper.grid(row=r % 3, column=c % 3)

                cell_label = tk.Label(
                    cell_wrapper,
                    text="",
                    font=("Arial", 16, "bold"),
                    bg="white",
                    fg="#2c3e50",
                    relief="solid",
                    bd=1
                )
                cell_label.pack(fill="both", expand=True)
                cell_label.bind("<Button-1>", lambda e, row=r, col=c: self.select_cell(row, col))
                self.cells[r][c] = cell_label

        # --- Keyboard Binding ---
        self.root.bind("<Key>", self.handle_keypress)

        # --- Bottom Controls: Notes (with Thin Line Indicator), Hint, Erase ---
        controls_frame = tk.Frame(self.root, bg="#f4f6f9")
        controls_frame.pack(pady=15)

        notes_container = tk.Frame(controls_frame, bg="#f4f6f9")
        notes_container.grid(row=0, column=0, padx=8)

        self.notes_btn = tk.Button(
            notes_container,
            text="Notes: OFF",
            font=("Arial", 11, "bold"),
            width=11,
            bg="#e0e6ed",
            fg="#2c3e50",
            activebackground="#e0e6ed",
            relief="flat",
            cursor="hand2",
            command=self.toggle_notes
        )
        self.notes_btn.pack()

        self.notes_line = tk.Frame(notes_container, height=2, bg="#f4f6f9")
        self.notes_line.pack(fill="x", padx=6, pady=(3, 0))

        hint_container = tk.Frame(controls_frame, bg="#f4f6f9")
        hint_container.grid(row=0, column=1, padx=8)

        hint_btn = tk.Button(
            hint_container,
            text="Hint",
            font=("Arial", 11, "bold"),
            width=10,
            bg="#f0ad4e",
            fg="white",
            relief="flat",
            cursor="hand2",
            command=self.use_hint
        )
        hint_btn.pack()
        tk.Frame(hint_container, height=2, bg="#f4f6f9").pack(fill="x", pady=(3, 0))

        erase_container = tk.Frame(controls_frame, bg="#f4f6f9")
        erase_container.grid(row=0, column=2, padx=8)

        erase_btn = tk.Button(
            erase_container,
            text="Erase",
            font=("Arial", 11, "bold"),
            width=10,
            bg="#95a5a6",
            fg="white",
            relief="flat",
            cursor="hand2",
            command=self.erase_cell
        )
        erase_btn.pack()
        tk.Frame(erase_container, height=2, bg="#f4f6f9").pack(fill="x", pady=(3, 0))

        # --- Number Pad (1 to 9) ---
        numpad_frame = tk.Frame(self.root, bg="#f4f6f9")
        numpad_frame.pack(pady=5)

        for num in range(1, 10):
            btn = tk.Button(
                numpad_frame,
                text=str(num),
                font=("Arial", 14, "bold"),
                width=3,
                height=1,
                bg="#3498db",
                fg="white",
                relief="flat",
                cursor="hand2",
                command=lambda n=num: self.enter_number(n)
            )
            btn.grid(row=0, column=num - 1, padx=3)

        # --- Bottom Next Button (shown only after Solve is clicked) ---
        self.next_btn = tk.Button(
            self.root,
            text="Next",
            font=("Arial", 11, "bold"),
            bg="#2ecc71",
            fg="white",
            activebackground="#27ae60",
            activeforeground="white",
            relief="solid",
            bd=1,
            padx=20,
            pady=5,
            cursor="hand2",
            command=lambda: self.show_end_boxes(title="Solved", message="Puzzle solved!")
        )

        self.refresh_board()

    def update_timer(self):
        if self.timer_running:
            mins = self.seconds // 60
            secs = self.seconds % 60
            self.timer_label.config(text=f"Time: {mins:02d}:{secs:02d}")
            self.seconds += 1
            self.root.after(1000, self.update_timer)

    def select_cell(self, row, col):
        if self.game_over_shown:
            return
        self.selected_cell = (row, col)
        self.refresh_board()

    def toggle_notes(self):
        if self.game_over_shown:
            return
        self.notes_mode = not self.notes_mode
        if self.notes_mode:
            self.notes_btn.config(text="Notes: ON", bg="#e0e6ed", fg="#2c3e50")
            self.notes_line.config(bg="#27ae60")
        else:
            self.notes_btn.config(text="Notes: OFF", bg="#e0e6ed", fg="#2c3e50")
            self.notes_line.config(bg="#f4f6f9")

    def handle_keypress(self, event):
        if self.game_over_shown:
            return
        if event.char in "123456789" and event.char != "":
            self.enter_number(int(event.char))
        elif event.keysym in ("BackSpace", "Delete"):
            self.erase_cell()

    def enter_number(self, num):
        if not self.selected_cell or self.game_over_shown:
            return
        r, c = self.selected_cell

        if self.fixed_cells[r][c] or self.board[r][c] == self.solution[r][c]:
            return

        # --- NOTES MODE ---
        if self.notes_mode:
            self.board[r][c] = 0
            if num in self.notes[r][c]:
                self.notes[r][c].remove(num)
            else:
                self.notes[r][c].add(num)
            self.refresh_board()
            return

        # --- NORMAL INPUT MODE ---
        self.notes[r][c].clear()
        self.board[r][c] = num

        if num == self.solution[r][c]:
            self.refresh_board()
            self.check_win()
        else:
            self.mistakes += 1
            self.mistakes_label.config(text=f"Mistakes: {self.mistakes}/{self.max_mistakes}")
            self.refresh_board(wrong_cell=(r, c))

            if self.mistakes >= self.max_mistakes:
                self.timer_running = False
                self.show_end_boxes(title="Out of Moves", message="Game Over!")

    def erase_cell(self):
        if not self.selected_cell or self.game_over_shown:
            return
        r, c = self.selected_cell
        if not self.fixed_cells[r][c] and self.board[r][c] != self.solution[r][c]:
            self.board[r][c] = 0
            self.notes[r][c].clear()
            self.refresh_board()

    def use_hint(self):
        if self.game_over_shown:
            return
        if not self.selected_cell:
            for r in range(9):
                for c in range(9):
                    if self.board[r][c] != self.solution[r][c]:
                        self.selected_cell = (r, c)
                        break
                if self.selected_cell:
                    break

        if self.selected_cell:
            r, c = self.selected_cell
            if self.board[r][c] != self.solution[r][c]:
                self.notes[r][c].clear()
                self.board[r][c] = self.solution[r][c]
                self.refresh_board()
                self.check_win()

    def solve_puzzle(self):
        """Fills all cells with the correct solution, marks Solved, and shows Next at bottom."""
        for r in range(9):
            for c in range(9):
                self.notes[r][c].clear()
                self.board[r][c] = self.solution[r][c]
        self.timer_running = False
        self.solve_btn.config(text="Solved", state="disabled")
        self.refresh_board()
        self.next_btn.pack(pady=(6, 4))

    def show_end_boxes(self, title, message):
        if self.game_over_shown:
            return
        self.game_over_shown = True
        self.next_btn.pack_forget()

        self.end_overlay = tk.Frame(self.root, bg="#f4f6f9", bd=2, relief="ridge")
        self.end_overlay.place(relx=0.5, rely=0.5, anchor="center", width=320, height=170)

        tk.Label(
            self.end_overlay,
            text=title,
            font=("Arial", 15, "bold"),
            fg="#2c3e50",
            bg="#f4f6f9"
        ).pack(pady=(18, 2))

        tk.Label(
            self.end_overlay,
            text=message,
            font=("Arial", 11),
            fg="#555555",
            bg="#f4f6f9"
        ).pack(pady=(0, 14))

        btn_box_frame = tk.Frame(self.end_overlay, bg="#f4f6f9")
        btn_box_frame.pack()

        tk.Button(
            btn_box_frame,
            text="New Game",
            font=("Arial", 11, "bold"),
            bg="#3498db",
            fg="white",
            relief="solid",
            bd=1,
            padx=14,
            pady=6,
            cursor="hand2",
            command=lambda: self.reset_game_state(first_run=False)
        ).pack(side="left", padx=10)

        tk.Button(
            btn_box_frame,
            text="Exit",
            font=("Arial", 11, "bold"),
            bg="#e74c3c",
            fg="white",
            relief="solid",
            bd=1,
            padx=18,
            pady=6,
            cursor="hand2",
            command=self.root.destroy
        ).pack(side="left", padx=10)

    def refresh_board(self, wrong_cell=None):
        for r in range(9):
            for c in range(9):
                lbl = self.cells[r][c]
                val = self.board[r][c]

                bg_color = "white"
                if self.selected_cell == (r, c):
                    bg_color = "#d6eaf8"

                if wrong_cell == (r, c) or (val != 0 and val != self.solution[r][c]):
                    bg_color = "#ff4d4d"

                if val != 0:
                    fg_color = "#1f2d3d" if self.fixed_cells[r][c] else "#0066cc"
                    if bg_color == "#ff4d4d":
                        fg_color = "white"
                    lbl.config(text=str(val), font=("Arial", 16, "bold"), bg=bg_color, fg=fg_color, wraplength=0)
                elif self.notes[r][c]:
                    sorted_notes = " ".join(str(n) for n in sorted(self.notes[r][c]))
                    lbl.config(
                        text=sorted_notes,
                        font=("Arial", 9, "bold"),
                        bg=bg_color,
                        fg="#16a085",
                        wraplength=42
                    )
                else:
                    lbl.config(text="", font=("Arial", 16, "bold"), bg=bg_color, wraplength=0)

    def check_win(self):
        if self.board == self.solution:
            self.timer_running = False
            self.show_end_boxes(title="Congratulations", message="You have completed!")

if __name__ == "__main__":
    root = tk.Tk()
    game = SudokuGame(root)
    root.mainloop()