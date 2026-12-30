#include "speed.h"
#include <openvr.h>
#include <windows.h>
#include <cstdio>

void Speed(double seconds)
{
    vr::Compositor_CumulativeStats a = {}, b = {};
    LARGE_INTEGER tick, from, to;
    QueryPerformanceFrequency(&tick);
    vr::VRCompositor()->GetCumulativeStats(&a, sizeof(a));
    QueryPerformanceCounter(&from);
    double gpu = 0, twice = 0, first = 0, last = 0;
    int samples = 0;
    unsigned one = 0, end = 0;
    for (int i = 0; i < seconds * 20; i++, Sleep(50))
    {
        vr::Compositor_FrameTiming t = {};
        t.m_nSize = sizeof(t);
        if (vr::VRCompositor()->GetFrameTiming(&t, 1))
        {
            gpu += t.m_flTotalRenderGpuMs, twice += t.m_nNumFramePresents > 1, samples++;
            if (samples == 1)
                one = t.m_nFrameIndex, first = t.m_flSystemTimeInSeconds;
            end = t.m_nFrameIndex, last = t.m_flSystemTimeInSeconds;
        }
    }
    vr::VRCompositor()->GetCumulativeStats(&b, sizeof(b));
    QueryPerformanceCounter(&to);
    double time = double(to.QuadPart - from.QuadPart) / tick.QuadPart;
    int shown = b.m_nNumFramePresents - a.m_nNumFramePresents;
    // The compositor shows a slow game's frames twice and does not call them old: only the frames' own numbers tell its speed.
    std::printf("ok the game draws %.1f a second, graphics card %.1f ms, %.0f%% of its frames shown twice or more "
        "(the headset is shown %.1f a second, %d missed)\n",
        last > first ? (end - one) / (last - first) : 0, samples ? gpu / samples : 0, samples ? 100 * twice / samples : 0,
        shown / time, b.m_nNumDroppedFrames - a.m_nNumDroppedFrames);
}
