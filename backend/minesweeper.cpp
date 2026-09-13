#include "minesweeper.h"

#include <vector>
#include <queue>
#include <algorithm>
#include <random>
#include <chrono>

// 棋盘大小
const int MIN_DIM = 5;
const int MAX_DIM = 30;


struct Game{
    int row , col;
    int bomb_total; // 总雷数
    bool bomb_initialize; // 是否已经生成雷

    bool game_over; // 游戏结束
    bool player_win; // 玩家获胜

    bool timer_started; // 计时器是否开始
    std::chrono::steady_clock::time_point start_time;
    std::chrono::steady_clock::time_point end_time;
    

    // 用来显示雷的位置，如果一个地方没有雷，则为0 , 如果有，则为1
    std::vector<std::vector<int>> bomb;
    // 用来显示一个方格3x3范围内拥有雷的数量。
    std::vector<std::vector<int>> bomb_count;
    // 用来显示一个地方有没有被鼠标点到。没有则为0，点过则为1（连锁点开了也算）。
    // 要用这个来算一个格子的状态，点开的格子和没点开的格子是不一样的
    std::vector<std::vector<int>> clicked; 
    // 用来显示一个地方有没有插上旗子 , 0 就是没有，1就是有
    std::vector<std::vector<int>> flags;

    // TODO 不够再加
};

// 赋予棋盘长宽，并初始化雷为空
// 成功创建返回1，没有成功返回0 这是因为输入可能不对
static int init_board(Game &g , int r , int c , int bomb_total)
{   // 棋盘长度检测
    if(r < MIN_DIM || r > MAX_DIM || c < MIN_DIM || c > MAX_DIM) return 0;
    if(bomb_total < 1 || bomb_total > r * c / 3) return 0;

    g.row = r , g.col = c;
    g.bomb_total = bomb_total;
    g.bomb_initialize = false;
    g.game_over = false;
    g.player_win = false;
    g.timer_started = false;

    g.bomb.assign(r , std::vector<int>(c , 0));
    g.bomb_count.assign(r , std::vector<int>(c , 0));
    g.clicked.assign(r , std::vector<int>(c , 0));
    g.flags.assign(r , std::vector<int>(c , 0));
    return 1;
}

// 在分配了bomb后，我们计算bomb_count上的计数
static void init_bomb_count(Game &g)
{
    int dx[8] = {0 , 1 , 0 , -1 , 1 , 1 , -1 , -1};
    int dy[8] = {1 , 0 , -1 , 0 , -1 , 1 , -1 , 1};
    for(int i = 0 ; i < g.row ; i++)
    {
        for(int j = 0 ; j < g.col ; j++)
        {
            int count = 0;
            for(int k = 0 ; k < 8 ; k++)
            {
                int nx = i + dx[k] , ny = j + dy[k];
                if(nx < 0 || ny < 0 || nx >= g.row || ny >= g.col) continue;
                count += g.bomb[nx][ny];
            }
            g.bomb_count[i][j] = count;
        }
    }
}

// 这里默认点击有效。在点击(x , y)后，我们要连锁点击所有与之相连，且bomb_count为0的格子
// 注意，点击格子本身不能预先处理
// 暂定用bfs来实现
static void spread_eliminate(Game &g , int x , int y)
{
    int dx[8] = {0 , 1 , 0 , -1 , 1 , 1 , -1 , -1};
    int dy[8] = {1 , 0 , -1 , 0 , 1 , -1 , 1 , -1};
    
    if(g.bomb_count[x][y] != 0){
        g.clicked[x][y] = 1;
        return;
    }

    std::queue<std::pair<int , int>> q;
    q.push({x , y});

    while(!q.empty())
    {
        auto t = q.front();
        q.pop();

        int x = t.first , y = t.second;
        if(g.clicked[x][y]) continue; // 你不可能点击一个你已经点了的格子
        g.clicked[x][y] = 1;

        for(int i = 0 ; i < 8;  i++)
        {
            int nx = x + dx[i] , ny = y + dy[i];
            if(nx < 0 || ny < 0 || nx >= g.row || ny >= g.col) continue;
            if(g.bomb[nx][ny] || g.flags[nx][ny]) continue;

            if(g.bomb_count[nx][ny] != 0){
                g.clicked[nx][ny] = 1;
                continue;
            }
            
            if(!g.clicked[nx][ny]) q.push({nx , ny});
        }
    }
}

// 判断在(x , y)放雷后是否会形成某个3 x 3区域的雷数超过5
static bool can_place_bomb(Game &g , int x , int y)
{
    if(g.bomb[x][y]) return false;

    for(int top = std::max(0 , x - 2) ; top <= std::min(x , g.row - 3) ; top++)
    {
        for(int left = std::max(0 , y - 2) ; left <= std::min(y , g.col - 3) ; left++)
        {
            int count = 0;

            for(int row = top ; row < top + 3 ; row++)
            {
                for(int col = left ; col < left + 3 ; col++)
                {
                    count += g.bomb[row][col];
                }
            }

            if(count >= 5){
                return false;
            }
        }
    }
    return true;
}

// 在人第一次点击时，会根据人的点击分配bomb
// 棋盘，与人类点击的坐标
// 成功创建返回1 , 没成功返回0
static int init_bomb(Game &g , int x , int y)
{   
    if(x < 0 || x >= g.row || y < 0 || y >= g.col){
        return 0;
    }

    if(g.bomb_initialize){
        return 0;
    }

    std::vector<std::pair<int , int>> positions;

    for(int i = 0 ; i < g.row ; i++){
        for(int j = 0 ; j < g.col ; j++){
            if(i == x && j == y){
                continue;
            }
            positions.push_back({i , j});
        }
    }

    // 初始化随机数
    std::random_device device;
    std::mt19937 random_engine(device());

    const int MAX_ATTEMPTS = 500;
    for(int attempt = 0 ; attempt < MAX_ATTEMPTS ; attempt++)
    {
        // 清空棋盘
        for(auto &row : g.bomb){
            std::fill(row.begin() , row.end() , 0);
        }

        std::shuffle(positions.begin() , positions.end() , random_engine);

        int placed = 0;
        for(const auto &position : positions)
        {
            int row = position.first , col = position.second;

            if(!can_place_bomb(g , row , col)) continue;
            g.bomb[row][col] = 1;
            ++placed;

            if(placed == g.bomb_total){
                init_bomb_count(g);
                g.bomb_initialize = true;
                return 1;
            }
        }
    }
    
    // 只能最后尝试一次
    for(auto &row : g.bomb){
        std::fill(row.begin() , row.end() , 0);
    }
    std::shuffle(positions.begin() , positions.end() , random_engine);

    for(int i = 0 ; i < g.bomb_total ; i++)
    {
        int row = positions[i].first , col = positions[i].second;
        g.bomb[row][col] = 1;
    }

    init_bomb_count(g);
    g.bomb_initialize = true;
    return 1;
}

// 查询棋盘上x , y的地方有没有雷
// -1代表无效 ， 0 代表没有 ，1代表有
static int get_bomb(Game &g , int x , int y)
{
    if(x < 0 || x >= g.row || y < 0 || y >= g.col) return -1; // 无效点击
    return g.bomb[x][y];
}

// 终结游戏（仅仅打上game_over标识，不做胜负判断）
static void Finalize_game(Game &g)
{
    if(!g.timer_started) return;
    
    g.end_time = std::chrono::steady_clock::now();
    g.timer_started = false; // 结束计时
    g.game_over = true;
}

// 左键点击棋盘上(x , y)
// -1表示无效地点 0表示点到雷了 1表示没点到雷，正常行使消除功能
static int left_click(Game &g , int x , int y)
{
    if(x < 0 || x >= g.row || y < 0 || y >= g.col){
        return -1;
    }

    if(g.flags[x][y] || g.clicked[x][y]) return -1;

    if(!g.bomb_initialize)
    {
        if(!init_bomb(g , x , y))
        {
            return -1;
        }
    }

    if(get_bomb(g , x , y))
    {
        return 0;
    }
    spread_eliminate(g , x , y);
    return 1;
}

// 右键点击棋盘上(x , y)
// -1表示无效地点 ， 1 表示正常行使功能 ，0 无意义

static int right_click(Game &g , int x , int y)
{
    if(x < 0 || x >= g.row || y < 0 || y >= g.col){
        return -1;
    }
    if(g.clicked[x][y]) return -1;

    // 反转flags的状态，因为可能有多次点击
    g.flags[x][y] = !g.flags[x][y];
    return 1;
}

// 0为还没赢 1为赢
static int check_win(Game &g)
{
    for(int row = 0 ; row < g.row ; row++)
    {
        for(int col = 0 ; col < g.col ; col++)
        {
            // 揭开所有非雷格
            if(!g.bomb[row][col] && !g.clicked[row][col]){
                return 0;
            }
        }
    }

    for(int row = 0 ; row < g.row ; row++)
    {
        for(int col = 0 ; col < g.col ; col++)
        {
            // 凡是雷，必须插旗；凡是空格，不准插旗
            if(g.bomb[row][col])
            {
                if(!g.flags[row][col]){
                    return 0;
                }
            }
            else
            {
                if(g.flags[row][col]){
                    return 0;
                }
            }
        }
    }

    Finalize_game(g);
    g.player_win = true;
    return 1;
}

static int calculate_time(Game &g)
{
    if(!g.timer_started && !g.game_over) return 0;
    auto end = g.game_over ? g.end_time : std::chrono::steady_clock::now();

    auto milliseconds = std::chrono::duration_cast<std::chrono::milliseconds>(
        end - g.start_time
    ).count();

    return static_cast<int>(milliseconds / 1000);
}

static int calculate_score(Game &g , int elapsed_seconds)
{
    const int base_score = 100;
    if(!g.player_win){
        return base_score;
    }

    return base_score + (1000 * g.bomb_total) / (elapsed_seconds + 1);
}

// cpp内部实现和接口分开
//------------接口函数-------------

// 创建Game对象，并初始化
MS_API void* my_create(int r , int c , int total_bomb)
{
    Game *g = new Game();
    if(!init_board(*g , r , c , total_bomb))
    {
        delete g;
        return nullptr;
    }
    return g;
}

// 删除Game对象
MS_API void my_free(void *g)
{
    delete static_cast<Game*>(g);
}

// 获取棋盘的状态，方便前端打印
// 如果访问越界，则返回-1
MS_API int get_state_bomb(void *g , int x , int y)
{
    Game *game = static_cast<Game*>(g);
    if(x < 0 || x >= game->row || y < 0 || y >= game->col) return -1;
    return game->bomb[x][y];
}

MS_API int get_state_bomb_count(void *g , int x , int y)
{
    Game *game = static_cast<Game*>(g);
    if(x < 0 || x >= game->row || y < 0 || y >= game->col) return -1;
    return game->bomb_count[x][y];
}

MS_API int get_state_clicked(void *g , int x , int y)
{
    Game *game = static_cast<Game*>(g);
    if(x < 0 || x >= game->row || y < 0 || y >= game->col) return -1;
    return game->clicked[x][y];
}

MS_API int get_state_flags(void *g , int x , int y)
{
    Game *game = static_cast<Game*>(g);
    if(x < 0 || x >= game->row || y < 0 || y >= game->col) return -1;
    return game->flags[x][y];
}

// 处理左键逻辑
// -1代表无效点击 0代表失败 1代表点击成功
MS_API int on_left(void *g , int x , int y)
{
    Game *game = static_cast<Game*>(g);
    if(game->game_over) return -1;

    int signal = left_click(*game , x , y);
    // 所有连锁消除的格子，在left_click中全部都已经做好处理了

    if(signal == -1){ // 无效点击，不作任何修改
        return signal;
    }

    if(!game->timer_started)
    {   // 第一次左键后开始计时
        game->start_time = std::chrono::steady_clock::now();
        game->timer_started = true;
    }

    if(signal == 0){ // 点到雷了，游戏失败！
        Finalize_game(*game);
        game->player_win = false;
        return 0;
    }
    else{ // 无事发生，继续点击，顺手检查一下是否成功
        check_win(*game);
        return 1;
    }   
}

// 处理右键逻辑
// -1代表无效点击，1代表有效
MS_API int on_right(void *g , int x , int y)
{
    Game *game = static_cast<Game*>(g);
    if(game->game_over) return -1;
    int signal = right_click(*game , x , y);
    if(signal == 1 && game->bomb_initialize)
    {
        check_win(*game);
    }
    return signal;
}

// 检查游戏目前结果，-1为失败，0为还没结果，1为胜利
MS_API int check_game_result(void *g)
{
    Game *game = static_cast<Game*>(g);
    if(!game->game_over){
        return 0;
    }
    return game->player_win ? 1 : -1;
}

// 计算当前秒数
MS_API int get_time(void *g)
{
    Game *game = static_cast<Game*>(g);
    return calculate_time(*game);
}

MS_API int get_score(void *g , int elapsed_time)
{   // 计算最终得分
    Game *game = static_cast<Game*>(g);

    if(!game->game_over) return -1; // 还没结束，无效计分
    return calculate_score(*game , calculate_time(*game));
}