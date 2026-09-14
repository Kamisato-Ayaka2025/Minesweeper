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
        # 这里默认已经传好了三个参数
        self.Minesweeper = Minesweeper(row , col , total_bomb)
        
    
        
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