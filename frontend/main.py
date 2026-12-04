import tkinter as tk
from backend_api import Minesweeper

# 界面配色集中管理，便于以后调整外观。
BG = "#edf2f7"
PANEL = "#ffffff"
INK = "#243247"
MUTED = "#64748b"
ACCENT = "#087f8c"
ACCENT_DARK = "#066873"

class StartScreen(tk.Frame):
    def __init__(self , parent , app):
        super().__init__(parent, bg=BG)
        self.app = app

        body = tk.Frame(self, bg=PANEL, padx=48, pady=44,
                        highlightbackground="#dce5ee", highlightthickness=1)
        body.pack(expand=True)

        tk.Label(body, text="✦ 经典扫雷", font=("微软雅黑", 30, "bold"),
                 bg=PANEL, fg=INK).pack(pady=(0, 8))
        tk.Label(body, text="找出所有地雷，挑战更快的通关时间",
                 font=("微软雅黑", 11), bg=PANEL, fg=MUTED).pack(pady=(0, 30))
        tk.Button(body, text="开始游戏", command=self.app.show_SetUp,
                  font=("微软雅黑", 13, "bold"), bg=ACCENT, fg="white",
                  activebackground=ACCENT_DARK, activeforeground="white",
                  relief=tk.FLAT, cursor="hand2", width=18, pady=9).pack(pady=6)
        tk.Button(body, text="退出游戏", command=self.app.quit,
                  font=("微软雅黑", 11), bg=PANEL, fg=MUTED,
                  activebackground=PANEL, relief=tk.FLAT,
                  cursor="hand2", width=18, pady=8).pack(pady=6)

class SetUpBoard(tk.Frame):
    def __init__(self , parent , app):
        super().__init__(parent, bg=BG)
        self.app = app

        body = tk.Frame(self, bg=PANEL, padx=42, pady=32,
                        highlightbackground="#dce5ee", highlightthickness=1)
        body.pack(expand=True)

        tk.Label(body, text="设置棋盘", font=("微软雅黑", 23, "bold"),
                 bg=PANEL, fg=INK).pack(pady=(0, 7))
        tk.Label(body, text="选择合适的规模，准备开始挑战",
                 font=("微软雅黑", 10), bg=PANEL, fg=MUTED).pack(pady=(0, 23))

        self.row_text = tk.StringVar()
        self.col_text = tk.StringVar()
        self.total_bomb = tk.StringVar()

        fields = tk.Frame(body, bg=PANEL)
        fields.pack(fill="x")
        for label, variable in (("行数  ·  5～30", self.row_text),
                                ("列数  ·  5～30", self.col_text),
                                ("地雷总数", self.total_bomb)):
            tk.Label(fields, text=label, font=("微软雅黑", 10),
                     bg=PANEL, fg=INK, anchor="w").pack(fill="x", pady=(9, 4))
            tk.Entry(fields, textvariable=variable, font=("微软雅黑", 13),
                     bg="#f8fafc", fg=INK, relief=tk.FLAT,
                     highlightthickness=1, highlightbackground="#cbd5e1",
                     highlightcolor=ACCENT).pack(fill="x", ipady=7)

        self.hint = tk.Label(body, text="请填写三个参数", font=("微软雅黑", 9),
                             bg=PANEL, fg=MUTED, wraplength=280)
        self.hint.pack(pady=(15, 12))

        self.continue_button = tk.Button(
            body, text="继续", state=tk.DISABLED, command=self.continue_game,
            font=("微软雅黑", 12, "bold"), bg=ACCENT, fg="white",
            activebackground=ACCENT_DARK, activeforeground="white",
            disabledforeground="#dce6ec", relief=tk.FLAT,
            cursor="hand2", width=19, pady=8
        )
        self.continue_button.pack(pady=4)

        tk.Button(body, text="返回主菜单", command=self.app.show_start,
                  font=("微软雅黑", 10), bg=PANEL, fg=MUTED,
                  activebackground=PANEL, relief=tk.FLAT,
                  cursor="hand2").pack(pady=(10, 0))

        for variable in (self.row_text , self.col_text , self.total_bomb):
            variable.trace_add("write" , self.validate)

    def read_Value(self):
        try:
            rows = int(self.row_text.get())
            cols = int(self.col_text.get())
            total_bomb = int(self.total_bomb.get())
        except ValueError:
            return None

        if not (5 <= rows <= 30 and 5 <= cols <= 30):
            return None
        if not(1 <= total_bomb <= rows * cols / 3):
            return None
        return rows , cols , total_bomb
    
    def validate(self, *args):
        # trace_add 会给回调传参数；此处用 *args 接收但不需要使用
        values = self.read_Value()
        self.continue_button.config(
            state=tk.NORMAL if values is not None else tk.DISABLED
        )
        self.hint.config(
            text="参数有效，可以继续" if values is not None
                 else "行列须为 5～30，雷数须为 1～总格数的 1/3",
            fg=ACCENT if values is not None else MUTED
        )
        
    def continue_game(self):
        values = self.read_Value()
        if values is None:
            return
        rows , cols , bombs = values
        self.app.show_GameScreen(rows , cols , bombs)
        
class GameScreen(tk.Frame):
    def __init__(self , parent , app , row , col , total_bomb):
        super().__init__(parent, bg=BG)
        self.app = app
        self.rows = row
        self.cols = col
        self.total_bombs = total_bomb
        # 这里默认已经传好了三个参数
        self.board = Minesweeper(row , col , total_bomb)
        self.hit_cell = None
        self.result = 0 # 0 代表还在进行，1代表胜利 , -1代表失败
        self._timer_job = None

        header = tk.Frame(self, bg=PANEL, padx=22, pady=14)
        header.pack(fill="x")
        tk.Label(header, text="✦ 扫雷", font=("微软雅黑", 20, "bold"),
                 bg=PANEL, fg=INK).pack(side="left")
        self.timer_label = tk.Label(header, text="000 秒", font=("Consolas", 13, "bold"),
                                    bg="#e5f4f5", fg=ACCENT, padx=12, pady=6)
        self.timer_label.pack(side="right")
        tk.Label(header, text=f"{row} × {col}  ·  {total_bomb} 雷",
                 font=("微软雅黑", 10), bg=PANEL, fg=MUTED).pack(side="right", padx=18)

        self.status = tk.Label(self, text="左键揭开格子 · 右键插旗",
                               font=("微软雅黑", 11), bg=BG, fg=MUTED,
                               pady=12)
        self.status.pack(fill="x")

        # 棋盘放在可滚动区域中，大棋盘也不会超出屏幕。
        board_shell = tk.Frame(self, bg=BG)
        board_shell.pack(fill="both", expand=True, padx=18, pady=(0, 10))
        board_shell.grid_rowconfigure(0, weight=1)
        board_shell.grid_columnconfigure(0, weight=1)
        canvas = tk.Canvas(board_shell, bg=BG, highlightthickness=0)
        canvas.grid(row=0, column=0, sticky="nsew")
        vertical = tk.Scrollbar(board_shell, orient="vertical", command=canvas.yview)
        vertical.grid(row=0, column=1, sticky="ns")
        horizontal = tk.Scrollbar(board_shell, orient="horizontal", command=canvas.xview)
        horizontal.grid(row=1, column=0, sticky="ew")
        canvas.config(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)
        board_frame = tk.Frame(canvas, bg=BG, padx=4, pady=4)
        board_window = canvas.create_window(0, 0, window=board_frame, anchor="nw")

        def position_board(_event=None):
            # 小棋盘居中；大棋盘保持左上角并允许滚动。
            x = max((canvas.winfo_width() - board_frame.winfo_reqwidth()) // 2, 0)
            y = max((canvas.winfo_height() - board_frame.winfo_reqheight()) // 2, 0)
            canvas.coords(board_window, x, y)
            canvas.config(scrollregion=(0, 0,
                max(canvas.winfo_width(), x + board_frame.winfo_reqwidth()),
                max(canvas.winfo_height(), y + board_frame.winfo_reqheight())))

        canvas.bind("<Configure>", position_board)
        board_frame.bind("<Configure>", position_board)

        # 将棋盘上的格子化作按钮
        self.buttons = []
        for r in range(self.rows):
            buttons_row = []
            for c in range(self.cols):
                button = tk.Button(
                    board_frame, text="", width=2, height=1,
                    font=("Consolas", 10 if max(row, col) > 20 else 11, "bold"),
                    bg="#cbd5e1", fg=INK, activebackground="#b7cad9",
                    relief=tk.RAISED, bd=1, highlightthickness=0,
                    cursor="hand2",
                    command=lambda r=r, c=c: self.on_left(r, c)
                )
                button.grid(row=r, column=c, padx=1, pady=1)

                button.bind("<Button-3>" , lambda event , r=r , c=c : self.on_right(r ,c))
                buttons_row.append(button)
            self.buttons.append(buttons_row)

        # 在游戏结束后返回，所以先不pack
        self.confirm_button = tk.Button(
            self, text="确认 · 返回主菜单", command=self.app.show_start,
            font=("微软雅黑", 11, "bold"), bg=ACCENT, fg="white",
            activebackground=ACCENT_DARK, activeforeground="white",
            relief=tk.FLAT, cursor="hand2", padx=18, pady=8
        )
        self.update_timer()

    def update_timer(self):
        self._timer_job = None
        self.timer_label.config(text=f"{self.board.get_time():03d} 秒")
        if self.result == 0:
            self._timer_job = self.after(300, self.update_timer)


    def cell_state(self , x , y):
        # 判断一个格子的状态
        if self.result == -1 and self.board.get_bomb(x , y) == 1:
            return "hit" if (x , y) == self.hit_cell else "mine"

        if self.board.get_clicked(x , y) == 1:
            count = self.board.get_bomb_count(x , y)
            return "empty" if count == 0 else "number"

        if self.board.get_flags(x , y) == 1:
            return "flag"

        return "hidden"

    def render_cell(self, row, col):
        state = self.cell_state(row, col)
        button = self.buttons[row][col]

        if state == "hidden":
            button.config(text="", relief=tk.RAISED, bg="#cbd5e1", fg=INK)
        elif state == "flag":
            button.config(text="⚑", relief=tk.RAISED, bg="#fef3c7",
                          fg="#a16207", disabledforeground="#a16207")
        elif state == "empty":
            button.config(text="", relief=tk.SUNKEN, bg=PANEL)
        elif state == "number":
            count = self.board.get_bomb_count(row, col)
            number_colors = {1: "#2563eb", 2: "#15803d", 3: "#dc2626",
                             4: "#7c3aed", 5: "#b45309", 6: "#0f766e",
                             7: INK, 8: MUTED}
            color = number_colors.get(count, INK)
            button.config(text=str(count), relief=tk.SUNKEN, bg=PANEL,
                          fg=color, disabledforeground=color)
        elif state == "mine":
            button.config(text="✹", relief=tk.SUNKEN, bg="#fed7aa",
                          fg="#9a3412", disabledforeground="#9a3412")
        elif state == "hit":
            button.config(text="✹", relief=tk.SUNKEN, bg="#fecaca",
                          fg="#991b1b", disabledforeground="#991b1b")

        # 已揭开的格子、以及结束后的全部格子，都不能再点击
        locked = self.result != 0 or state in ("empty", "number")
        button.config(state=tk.DISABLED if locked else tk.NORMAL)

    def refresh_board(self):
        for row in range(self.rows):
            for col in range(self.cols):
                self.render_cell(row , col)

    def on_left(self , row , col):
        # 游戏结束，点击无效
        if self.result != 0:
            return
        signal = self.board.on_left(row , col)
        if signal == -1:
            return
        if signal == 0:
            self.hit_cell = (row , col)

        # 进行一次胜负判定
        self.finish_or_refresh()

    def on_right(self , row , col):
        if self.result != 0:
            return

        signal = self.board.on_right(row , col)
        if signal == -1:
            return
        self.finish_or_refresh()

    def finish_or_refresh(self):
        self.result = self.board.check_result()
        self.refresh_board()

        if self.result != 0:
            outcome = "获胜" if self.result == 1 else "失败"
            self.status.config(
                text=f"{outcome}！用时 {self.board.get_time()} 秒，"
                     f"得分 {self.board.get_score()}",
                fg=ACCENT if self.result == 1 else "#b91c1c",
                font=("微软雅黑", 12, "bold")
            )
            self.timer_label.config(text=f"{self.board.get_time():03d} 秒")
            # 给出结束栏
            self.confirm_button.pack(pady=(0, 14))

    def destroy(self):
        if self._timer_job is not None:
            self.after_cancel(self._timer_job)
        self.board.close()
        super().destroy()

class App:
    def __init__(self , root):
        self.root = root
        self.current = None
        # 立刻开始
        self.show_start()

    def _swap(self , nextPage , **kwargs):
        if(self.current is not None):
            self.current.destroy()
        # 记录翻页并展示
        self.current = nextPage(self.root , self , **kwargs)
        self.current.pack(fill="both", expand=True)

    def quit(self):
        # 摧毁tk.TK，表示退出游戏
        self.root.destroy()

    def show_start(self):
        self._swap(StartScreen)

    def show_SetUp(self):
        self._swap(SetUpBoard)

    def show_GameScreen(self , rows , cols , total_bombs):
        self._swap(GameScreen , row=rows , col=cols , total_bomb=total_bombs)


def main():
    root = tk.Tk()
    root.title("扫雷 · Minesweeper")
    root.configure(bg=BG)
    root.geometry(
        f"{min(850, root.winfo_screenwidth() - 80)}x"
        f"{min(780, root.winfo_screenheight() - 100)}"
    )
    root.minsize(460, 420)

    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
