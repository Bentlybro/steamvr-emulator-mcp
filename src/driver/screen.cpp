#include "screen.h"
#include <windows.h>
#include <cmath>

Screen::Screen(SharedState* link, float hertz) : link_(link), hertz_(hertz)
{
    LARGE_INTEGER f, t;
    QueryPerformanceFrequency(&f);
    QueryPerformanceCounter(&t);
    ticks_ = static_cast<double>(f.QuadPart);
    start_ = t.QuadPart;
}

double Screen::Now() const
{
    LARGE_INTEGER t;
    QueryPerformanceCounter(&t);
    return (t.QuadPart - start_) / ticks_ * hertz_;
}

void Screen::Present(const vr::PresentInfo_t*, uint32_t)
{
    link_->presented++;
}

void Screen::WaitForPresent()
{
    double next = std::floor(Now()) + 1;
    double left = (next - Now()) / hertz_ * 1000;
    if (left > 1.5)
        Sleep(static_cast<DWORD>(left - 1));
    while (Now() < next)
        YieldProcessor();
}

bool Screen::GetTimeSinceLastVsync(float* seconds, uint64_t* frame)
{
    double now = Now(), beat = std::floor(now);
    *seconds = static_cast<float>((now - beat) / hertz_);
    *frame = static_cast<uint64_t>(beat);
    return true;
}
