// What the eyes see, and how fast the game draws, from SteamVR's compositor. Stays open and answers lines from stdin:
//   take <file>     both eyes as rows of 4 bytes a pixel, left first; answers "ok <width> <height> <format>"
//   who             whose picture and laser it is: "ok SteamVR" while its menu is open, or "ok <the game's program>"
//   fps <seconds>   answers "ok <words>"
// Any trouble is answered "no <words>". It leaves when stdin ends or SteamVR closes.
#include "pictures.h"
#include "speed.h"
#include <openvr.h>
#include <windows.h>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <thread>

static void Who()
{
    char path[MAX_PATH] = "nobody";
    DWORD size = sizeof(path);
    if (vr::VROverlay() && vr::VROverlay()->IsDashboardVisible())
        return void(std::printf("ok SteamVR\n"));
    if (HANDLE game = OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, FALSE, vr::VRApplications()->GetCurrentSceneProcessId()))
    {
        QueryFullProcessImageNameA(game, 0, path, &size);
        CloseHandle(game);
    }
    const char* name = std::strrchr(path, '\\');
    std::printf("ok %s\n", name ? name + 1 : path);
}

// SteamVR waits for everyone when it closes: be gone at once
static void LeaveWithSteamVR()
{
    vr::VREvent_t e;
    for (;; Sleep(100))
        while (vr::VRSystem()->PollNextEvent(&e, sizeof(e)))
            if (e.eventType == vr::VREvent_Quit)
                ExitProcess(0);
}

int main()
{
    vr::EVRInitError error;
    vr::VR_Init(&error, vr::VRApplication_Background);
    if (error != vr::VRInitError_None)
        return std::printf("no %s\n", vr::VR_GetVRInitErrorAsEnglishDescription(error)), 3;
    if (!OpenGraphics() || !vr::VRCompositor())
        return std::printf("no compositor\n"), 3;
    std::thread(LeaveWithSteamVR).detach();
    std::printf("ok ready\n");
    std::fflush(stdout);
    char line[1024];
    while (std::fgets(line, sizeof(line), stdin))
    {
        line[std::strcspn(line, "\r\n")] = 0;
        if (!std::strncmp(line, "take ", 5))
            Take(line + 5);
        else if (!std::strcmp(line, "who"))
            Who();
        else if (!std::strncmp(line, "fps ", 4))
            Speed(std::atof(line + 4));
        else
            std::printf("no such word\n");
        std::fflush(stdout);
    }
    std::fflush(stdout);
    ExitProcess(0);
}
