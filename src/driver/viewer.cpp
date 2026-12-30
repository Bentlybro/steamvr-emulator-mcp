#include "viewer.h"
#include <windows.h>
#include <string>

void OpenViewer()
{
    HMODULE self = nullptr;
    char path[MAX_PATH] = {};
    GetModuleHandleExA(GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS | GET_MODULE_HANDLE_EX_FLAG_UNCHANGED_REFCOUNT,
        reinterpret_cast<LPCSTR>(&OpenViewer), &self);
    GetModuleFileNameA(self, path, MAX_PATH);
    std::string folder = path;
    for (int up = 0; up < 4; up++)   // driver/bin/win64/driver_dreamvr.dll
        folder.resize(folder.find_last_of("\\/"));
    std::string tool = folder + "\\bin\\view.exe", line = "\"" + tool + "\"";
    STARTUPINFOA how = { sizeof(how) };
    PROCESS_INFORMATION made = {};
    if (!CreateProcessA(tool.c_str(), &line[0], nullptr, nullptr, FALSE, 0, nullptr, folder.c_str(), &how, &made))
        return;
    CloseHandle(made.hThread);
    CloseHandle(made.hProcess);
}
