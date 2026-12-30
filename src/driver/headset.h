#pragma once
#include <openvr_driver.h>
#include "../shared_state.h"
#include "screen.h"

class Headset : public vr::ITrackedDeviceServerDriver, public vr::IVRDisplayComponent
{
public:
    explicit Headset(SharedState* link);
    void Send();

    vr::EVRInitError Activate(uint32_t id) override;
    void Deactivate() override { id_ = vr::k_unTrackedDeviceIndexInvalid; }
    void EnterStandby() override {}
    void* GetComponent(const char* name) override;
    void DebugRequest(const char*, char* answer, uint32_t size) override { if (size) answer[0] = 0; }
    vr::DriverPose_t GetPose() override { return ToPose(); }

    void GetWindowBounds(int32_t* x, int32_t* y, uint32_t* width, uint32_t* height) override;
    bool IsDisplayOnDesktop() override { return !virtual_; }
    bool IsDisplayRealDisplay() override { return false; }
    void GetRecommendedRenderTargetSize(uint32_t* width, uint32_t* height) override;
    void GetEyeOutputViewport(vr::EVREye eye, uint32_t* x, uint32_t* y, uint32_t* width, uint32_t* height) override;
    void GetProjectionRaw(vr::EVREye eye, float* left, float* right, float* top, float* bottom) override;
    vr::DistortionCoordinates_t ComputeDistortion(vr::EVREye eye, float u, float v) override;
    bool ComputeInverseDistortion(vr::HmdVector2_t* result, vr::EVREye eye, uint32_t channel, float u, float v) override;

private:
    vr::DriverPose_t ToPose() const;

    SharedState* link_;
    uint32_t id_ = vr::k_unTrackedDeviceIndexInvalid;
    vr::VRInputComponentHandle_t worn_ = vr::k_ulInvalidInputComponentHandle;
    int32_t width_, height_;   // of one eye
    float hertz_, ipd_;
    bool virtual_;
    Screen screen_;
};
