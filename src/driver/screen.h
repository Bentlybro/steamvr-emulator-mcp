#pragma once
#include <openvr_driver.h>
#include "../shared_state.h"

// The headset's screen that isn't there: it keeps the beat of one and drops the pictures (eyes.exe takes them from the compositor).
class Screen : public vr::IVRVirtualDisplay
{
public:
    Screen(SharedState* link, float hertz);
    void Present(const vr::PresentInfo_t* info, uint32_t size) override;
    void WaitForPresent() override;
    bool GetTimeSinceLastVsync(float* seconds, uint64_t* frame) override;

private:
    double Now() const;   // in beats since the start

    SharedState* link_;
    double hertz_, ticks_;
    int64_t start_;
};
