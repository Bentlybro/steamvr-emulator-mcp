#pragma once
#include <openvr_driver.h>
#include "../shared_state.h"

// A Quest 2 Touch or a Valve Index controller (looks.h), described by SteamVR's own profiles.
class Controller : public vr::ITrackedDeviceServerDriver
{
public:
    Controller(SharedState* link, int side) : link_(link), side_(side) {}
    void Send();
    void Heard(const vr::VREvent_t& e);
    const char* Serial() const { return side_ == 0 ? "DREAMVR-LEFT" : "DREAMVR-RIGHT"; }

    vr::EVRInitError Activate(uint32_t id) override;
    void Deactivate() override { id_ = vr::k_unTrackedDeviceIndexInvalid; }
    void EnterStandby() override {}
    void* GetComponent(const char*) override { return nullptr; }
    void DebugRequest(const char*, char* answer, uint32_t size) override { if (size) answer[0] = 0; }
    vr::DriverPose_t GetPose() override;

private:
    enum Part
    {
        LowerClick, LowerTouch, UpperClick, UpperTouch, StickClick, StickTouch, System, Rest, TriggerTouch, GripTouch,
        TriggerClick, SystemTouch, Switches
    };
    enum Axis { TriggerValue, GripValue, StickX, StickY, GripForce, FingerIndex, FingerMiddle, FingerRing, FingerPinky, Axes };

    const Hand& Now() const { return link_->hands[side_]; }

    SharedState* link_;
    int side_;
    bool index_ = false;
    uint32_t id_ = vr::k_unTrackedDeviceIndexInvalid;
    vr::VRInputComponentHandle_t switches_[Switches] = {}, axes_[Axes] = {}, buzz_ = 0;
};
