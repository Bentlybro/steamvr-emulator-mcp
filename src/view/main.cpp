// view.exe: a window on what the left eye sees, sharp and as fast as SteamVR draws. The window may have any size: the eye's picture
// fills it, and what doesn't fit is cut off evenly. F: the whole picture instead. It closes with SteamVR.
#include "painter.h"
#include <openvr.h>

static bool whole;

static LRESULT CALLBACK Heard(HWND window, UINT what, WPARAM w, LPARAM l)
{
    if (what == WM_DESTROY)
        return PostQuitMessage(0), 0;
    if (what == WM_KEYDOWN && w == 'F')
        whole = !whole;
    if (what == WM_SIZE && w != SIZE_MINIMIZED && LOWORD(l) && HIWORD(l))
        Resized();
    return DefWindowProcA(window, what, w, l);
}

// The emulator opens this window while SteamVR itself is still starting.
static bool Begin()
{
    for (int i = 0; i < 120; i++, Sleep(500))
    {
        vr::EVRInitError error;
        vr::VR_Init(&error, vr::VRApplication_Background);
        if (error == vr::VRInitError_None && vr::VRCompositor())
            return true;
        if (error == vr::VRInitError_None)
            vr::VR_Shutdown();
    }
    return false;
}

static HWND Window()
{
    WNDCLASSA kind = {};
    kind.lpfnWndProc = Heard;
    kind.hInstance = GetModuleHandleA(nullptr);
    kind.lpszClassName = "DreamVrView";
    kind.hCursor = LoadCursor(nullptr, IDC_ARROW);
    RegisterClassA(&kind);
    RECT r = { 0, 0, 1600, 900 };
    AdjustWindowRect(&r, WS_OVERLAPPEDWINDOW, FALSE);
    HWND window = CreateWindowExA(0, kind.lpszClassName, "VR emulator: left eye (F: whole picture)", WS_OVERLAPPEDWINDOW,
        CW_USEDEFAULT, CW_USEDEFAULT, r.right - r.left, r.bottom - r.top, nullptr, nullptr, kind.hInstance, nullptr);
    ShowWindow(window, SW_SHOWNOACTIVATE);   // whoever types somewhere else goes on typing there
    return window;
}

int WINAPI WinMain(HINSTANCE, HINSTANCE, LPSTR, int)
{
    SetProcessDpiAwarenessContext(DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2);
    if (HWND open = FindWindowA("DreamVrView", nullptr))   // one is enough
        return ShowWindow(open, SW_SHOWNOACTIVATE), 0;
    if (!Begin())
        return 3;
    HWND window = Window();
    if (int missing = OpenPainter(window))
        return missing;
    for (;;)
    {
        MSG m;
        while (PeekMessageA(&m, nullptr, 0, 0, PM_REMOVE))
        {
            if (m.message == WM_QUIT)
                return ClosePainter(), vr::VR_Shutdown(), 0;
            TranslateMessage(&m);
            DispatchMessageA(&m);
        }
        vr::VREvent_t e;
        while (vr::VRSystem()->PollNextEvent(&e, sizeof(e)))
            if (e.eventType == vr::VREvent_Quit)
                ExitProcess(0);
        if (!Paint(whole) || IsIconic(window))
            Sleep(50);
    }
}
