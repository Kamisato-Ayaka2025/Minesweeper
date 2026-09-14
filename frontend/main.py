import tkinter as tk
from tkinter import messagebox
from backend_api import Minesweeper

class StartScreen(tk.Frame):
    def __init__(self , parent , app):
        super().__init__(parent)
        self.app = app

        body = tk.Frame(self)
        body.pack(expand = True)

        tk.Label(body , text = "扫雷").pack()
        tk.Button(body , text = "点击开始游戏" , 
                  command = self.app.show_SetUp).pack()
        tk.Button(body , text = "退出游戏" , 
                  command = self.app.quit).pack()

class SetUpBoard(tk.Frame):
    def __init__(self , parent , app):
        super().__init__(parent)
        self.app = app

        body = tk.Frame(self)
        body.pack(expand = True)

        tk.Label(body , text = "设置棋盘").pack()

        self.row_text = tk.StringVar()
        self.col_text = tk.StringVar()
        self.total_bomb = tk.StringVar()

        tk.Label(body , text = "行数(5 ~ 30)").pack()
        tk.Entry(body , textvariable = self.row_text).pack()

        tk.Label(body , text = "列数(5 ~ 30)").pack()
        tk.Entry(body , textvariable = self.col_text).pack()

        tk.Label(body , text = "总雷数").pack()
        tk.Entry(body , textvariable = self.total_bomb).pack()

        self.hint = tk.Label(body , text = "请填写三个参数")
        self.hint.pack()

        self.continue_button = tk.Button(body , text = "继续" , state = tk.DISABLED 
                  , command = self.continue_game)
        self.continue_button.pack()

        tk.Button(body , text = "返回" , 
                  command = self.app.show_start).pack()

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
                 else "行列须为 5～30，雷数须为 1～总格数的 1/3"
        )
        
    def continue_game(self):
        values = self.read_Value()
        if values is None:
            return
        rows , cols , bombs = values
        self.app.show_GameScreen(rows , cols , bombs)
        
class GameScreen(tk.Frame):
    def __init__(self , parent , app , row , col , total_bomb):
        super().__init__(parent)
        self.app = app
        self.rows = row
        self.cols = col
        self.total_bombs = total_bomb
        # 这里默认已经传好了三个参数
        self.board = Minesweeper(row , col , total_bomb)
        self.hit_cell = None
        self.result = 0 # 0 代表还在进行，1代表胜利 , -1代表失败

        self.status = tk.Label(self , text = "游戏进行中")
        self.status.pack()

        board_frame = tk.Frame(self)
        board_frame.pack()

        # 将棋盘上的格子化作按钮
        self.buttons = []
        for r in range(self.rows):
            buttons_row = []
            for c in range(self.cols):
                button = tk.Button(board_frame , text = "" , width = 2
                                   , command = lambda r=r , c=c : self.on_left(r , c))
                button.grid(row=r , column = c)

                button.bind("<Button-3>" , lambda event , r=r , c=c : self.on_right(r ,c))
                buttons_row.append(button)
            self.buttons.append(buttons_row)

        # 在游戏结束后返回，所以先不pack
        self.confirm_button = tk.Button(
            self, text="确认，返回开始页",
            command=self.app.show_start
        )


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
            button.config(text="", relief=tk.RAISED, bg="SystemButtonFace")
        elif state == "flag":
            button.config(text="F", relief=tk.RAISED, bg="yellow")
        elif state == "empty":
            button.config(text="", relief=tk.SUNKEN, bg="white")
        elif state == "number":
            count = self.board.get_bomb_count(row, col)
            button.config(text=str(count), relief=tk.SUNKEN, bg="white")
        elif state == "mine":
            button.config(text="*", relief=tk.SUNKEN, bg="orange")
        elif state == "hit":
            button.config(text="*", relief=tk.SUNKEN, bg="red")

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
                     f"得分 {self.board.get_score()}"
            )
            # 给出结束栏
            self.confirm_button.pack()

    def destroy(self):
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
        self.current.pack()

    def quit(self):
        # 摧毁tk.TK，表示退出游戏
        self.root.destroy()

    def show_start(self):
        self._swap(StartScreen)

    def show_SetUp(self):
        self._swap(SetUpBoard)

    def show_GameScreen(self , rows , cols , total_bombs):
        self._swap(GameScreen , row=rows , col=cols , total_bomb=total_bombs)


root = tk.Tk()    

App(root)
root.mainloop()
