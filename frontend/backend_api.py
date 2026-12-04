import ctypes
import sys
from pathlib import Path


if getattr(sys, "frozen", False):
    _ROOT = Path(sys._MEIPASS)
else:
    _ROOT = Path(__file__).resolve().parents[1]

_LIBRARY_NAMES = {
    "win32": "minesweeper.dll",
    "linux": "libminesweeper.so",
    "darwin": "libminesweeper.dylib",
}
_DLL = _ROOT / "backend" / _LIBRARY_NAMES[sys.platform]

_lib = ctypes.CDLL(_DLL)

# 映射所有函数
_lib.my_create.argtypes = [ctypes.c_int , ctypes.c_int , ctypes.c_int]
_lib.my_create.restype = ctypes.c_void_p

_lib.my_free.argtypes = [ctypes.c_void_p]
_lib.my_free.restype = None

_lib.get_state_bomb.argtypes = [ctypes.c_void_p , ctypes.c_int , ctypes.c_int]
_lib.get_state_bomb.restype = ctypes.c_int

_lib.get_state_bomb_count.argtypes = [ctypes.c_void_p , ctypes.c_int , ctypes.c_int]
_lib.get_state_bomb_count.restype = ctypes.c_int

_lib.get_state_clicked.argtypes = [ctypes.c_void_p , ctypes.c_int , ctypes.c_int]
_lib.get_state_clicked.restype = ctypes.c_int

_lib.get_state_flags.argtypes = [ctypes.c_void_p , ctypes.c_int , ctypes.c_int]
_lib.get_state_flags.restype = ctypes.c_int


_lib.on_left.argtypes = [ctypes.c_void_p , ctypes.c_int , ctypes.c_int]
_lib.on_left.restype = ctypes.c_int

_lib.on_right.argtypes = [ctypes.c_void_p , ctypes.c_int , ctypes.c_int]
_lib.on_right.restype = ctypes.c_int

_lib.check_game_result.argtypes = [ctypes.c_void_p]
_lib.check_game_result.restype = ctypes.c_int

_lib.get_time.argtypes = [ctypes.c_void_p]
_lib.get_time.restype = ctypes.c_int

_lib.get_score.argtypes = [ctypes.c_void_p]
_lib.get_score.restype = ctypes.c_int

# 最后一层封装
class Minesweeper:
    def __init__(self , r , c , total_bomb):
        self.game = None
        g = _lib.my_create(r , c , total_bomb)
        if(not g):
            raise Exception("Fail to create game instance")
        self.game = g

    def close(self):
        if self.game:
            _lib.my_free(self.game)
            self.game = None

    def __del__(self): #顺便解释一下这个函数有什么用，关于特殊attribute我只了解过__init__
        try:
            self.close()
        except:
            pass

    def get_bomb(self , x , y):
        if self.game:
            result = _lib.get_state_bomb(self.game , x , y)
            if(result == -1):
                raise ValueError("访问越界")
            return result
        else:
            raise Exception("Game实例未创建")

    def get_bomb_count(self , x , y):
        if self.game:
            result = _lib.get_state_bomb_count(self.game , x , y)
            if(result == -1):
                raise ValueError("访问越界")
            return result
        else:
            raise Exception("Game实例未创建")

    def get_clicked(self , x , y):
        if self.game:
            result = _lib.get_state_clicked(self.game , x , y)
            if(result == -1):
                raise ValueError("访问越界")
            return result
        else:
            raise Exception("Game实例未创建")

    def get_flags(self , x , y):
        if self.game:
            result = _lib.get_state_flags(self.game , x , y)
            if(result == -1):
                raise ValueError("访问越界")
            return result
        else:
            raise Exception("Game实例未创建")

    def on_left(self , x , y):
        if self.game:
            result = _lib.on_left(self.game , x , y)
            # 似乎不用做额外封装，我们的逻辑在cpp里写的已经很完备了.
            # 注意一下前端的调用顺序即可
            return result
        else:
            raise Exception("Game实例未创建")

    def on_right(self , x , y):
        if self.game:
            result = _lib.on_right(self.game , x , y)
            return result
        else:
            raise Exception("Game实例未创建")

    def check_result(self):
        if self.game:
            return _lib.check_game_result(self.game)
        else:
            raise Exception("Game实例未创建")

    def get_time(self):
        if self.game:
            return _lib.get_time(self.game)
        else:
            raise Exception("Game实例未创建")

    def get_score(self):
        if self.game:
            return _lib.get_score(self.game)
        else:
            raise Exception("Game实例未创建")


# 测试一下
# game = Minesweeper(9, 9, 10)
# print(game.get_clicked(0, 0))  # 应得到 0 或 1，不应是 None
# print(game.on_left(4, 4))      # 应得到 -1、0 或 1
# print(game.on_left(4, 4)) 
# print(game.check_result())     # 应得到 -1、0 或 1
# game.close()