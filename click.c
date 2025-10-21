#include <windows.h>

extern void left_click_with_timing(double interval_ms); // 左键点击+计时+等待
extern void right_click_with_timing(double interval_ms); // 右键点击+计时+等待

// 高精度等待函数（从sleep.c复制过来）
void __fastcall precise_wait(double ms) {
    if (ms <= 0) return;

    LARGE_INTEGER frequency;
    LARGE_INTEGER start;
    LARGE_INTEGER end;
    
    QueryPerformanceFrequency(&frequency);
    QueryPerformanceCounter(&start);
    
    const double target = (ms / 1000.0) * frequency.QuadPart;
    
    do {
        QueryPerformanceCounter(&end);
    } while ((double)(end.QuadPart - start.QuadPart) < target);
}

void __fastcall left_click_with_timing(double interval_ms) {
    LARGE_INTEGER freq, start, end;
    QueryPerformanceFrequency(&freq);
    
    QueryPerformanceCounter(&start);
    
    // 执行左键点击
    mouse_event(MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0);
    mouse_event(MOUSEEVENTF_LEFTUP, 0, 0, 0, 0);
    
    QueryPerformanceCounter(&end);
    double elapsed = (double)(end.QuadPart - start.QuadPart) * 1000.0 / freq.QuadPart;
    
    // 精确等待剩余时间
    if (interval_ms > elapsed) {
        precise_wait(interval_ms - elapsed);
    }
}

void __fastcall right_click_with_timing(double interval_ms) {
    LARGE_INTEGER freq, start, end;
    QueryPerformanceFrequency(&freq);
    
    QueryPerformanceCounter(&start);
    
    // 执行右键点击
    mouse_event(MOUSEEVENTF_RIGHTDOWN, 0, 0, 0, 0);
    mouse_event(MOUSEEVENTF_RIGHTUP, 0, 0, 0, 0);
    
    QueryPerformanceCounter(&end);
    double elapsed = (double)(end.QuadPart - start.QuadPart) * 1000.0 / freq.QuadPart;
    
    // 精确等待剩余时间
    if (interval_ms > elapsed) {
        precise_wait(interval_ms - elapsed);
    }
}

