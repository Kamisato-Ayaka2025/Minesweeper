#pragma once

#ifdef _WIN32
    #define MS_API __declspec(dllexport)
#else
    #define MS_API
#endif

#ifdef _cplusplus
extern "C"{
#endif

// TODO

#ifdef _cplusplus
};
#endif