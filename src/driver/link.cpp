#include "link.h"
#include <windows.h>

static HANDLE mapping = nullptr;
static SharedState* state = nullptr;

static void StandStill(SharedState& s)
{
    s = {};
    s.magic = kMagic;
    s.layout = kLayout;
    s.worn = 1;
    s.head = { { 0, 1.7f, 0 }, { 1, 0, 0, 0 } };
    for (int i = 0; i < 2; i++)
    {
        s.hands[i].tracked = 1;
        s.hands[i].pose = { { i == 0 ? -.22f : .22f, 1.15f, -.35f }, { 1, 0, 0, 0 } };
    }
}

SharedState* OpenLink()
{
    if (state)
        return state;
    mapping = CreateFileMappingA(INVALID_HANDLE_VALUE, nullptr, PAGE_READWRITE, 0, sizeof(SharedState), kBlockName);
    if (!mapping)
        return nullptr;
    state = static_cast<SharedState*>(MapViewOfFile(mapping, FILE_MAP_ALL_ACCESS, 0, 0, sizeof(SharedState)));
    if (state && (state->magic != kMagic || state->layout != kLayout))
        StandStill(*state);
    return state;
}

void CloseLink()
{
    if (state) UnmapViewOfFile(state);
    if (mapping) CloseHandle(mapping);
    state = nullptr;
    mapping = nullptr;
}
