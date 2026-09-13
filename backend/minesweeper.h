#pragma once

#ifdef _WIN32
    #define MS_API __declspec(dllexport)
#else
    #define MS_API
#endif

#ifdef __cplusplus
extern "C"{
#endif
// 游戏对象创建
MS_API void* my_create(int r , int c , int total_bomb);
MS_API void my_free(void *g);
// 游戏状态获取
// 访问越界则返回-1
MS_API int get_state_bomb(void *g , int x , int y);
MS_API int get_state_bomb_count(void *g , int x , int y);
MS_API int get_state_clicked(void *g , int x , int y);
MS_API int get_state_flags(void *g , int x , int y);

// -1代表无效点击 0代表失败 1代表点击成功
MS_API int on_left(void *g , int x , int y);
// -1代表无效点击，1代表有效
MS_API int on_right(void *g , int x , int y);

// 检查游戏目前状态，-1为失败，0为还在进行，1为胜利
MS_API int check_game_result(void *g);

// 返回当前秒数
MS_API int get_time(void *g);
// 计算最终得分 没结束会返回-1
MS_API int get_score(void *g);

#ifdef __cplusplus
}
#endif