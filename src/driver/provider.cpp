#include <openvr_driver.h>
#include <windows.h>
#include <atomic>
#include <cstring>
#include <memory>
#include <thread>
#include "controller.h"
#include "headset.h"
#include "link.h"
#include "settings.h"
#include "viewer.h"

using namespace vr;

class Provider : public IServerTrackedDeviceProvider
{
public:
    EVRInitError Init(IVRDriverContext* context) override
    {
        VR_INIT_SERVER_DRIVER_CONTEXT(context);
        link_ = OpenLink();
        if (!link_)
            return VRInitError_Init_Internal;
        headset_ = std::make_unique<Headset>(link_);
        if (!VRServerDriverHost()->TrackedDeviceAdded("DREAMVR-HEADSET", TrackedDeviceClass_HMD, headset_.get()))
            return VRInitError_Driver_Failed;
        for (int i = 0; i < 2; i++)
        {
            hands_[i] = std::make_unique<Controller>(link_, i);
            VRServerDriverHost()->TrackedDeviceAdded(hands_[i]->Serial(), TrackedDeviceClass_Controller, hands_[i].get());
        }
        VRDriverLog()->Log("dreamvr: a headset and two controllers that aren't there");
        going_ = true;
        beat_ = std::thread([this] { Beat(); });
        if (VRSettings()->GetBool("driver_dreamvr", "viewer"))
            OpenViewer();
        return VRInitError_None;
    }

    void Cleanup() override
    {
        going_ = false;
        if (beat_.joinable())
            beat_.join();
        for (auto& h : hands_)
            h.reset();
        headset_.reset();
        CloseLink();
        VR_CLEANUP_SERVER_DRIVER_CONTEXT();
    }

    const char* const* GetInterfaceVersions() override { return k_InterfaceVersions; }

    void RunFrame() override
    {
        VREvent_t e;
        while (VRServerDriverHost()->PollNextEvent(&e, sizeof(e)))
            for (auto& h : hands_)
                h->Heard(e);
    }

    bool ShouldBlockStandbyMode() override { return true; }
    void EnterStandby() override {}
    void LeaveStandby() override {}

private:
    void Beat()
    {
        while (going_)
        {
            headset_->Send();
            for (auto& h : hands_)
                h->Send();
            link_->running++;
            Sleep(5);
        }
    }

    SharedState* link_ = nullptr;
    std::unique_ptr<Headset> headset_;
    std::unique_ptr<Controller> hands_[2];
    std::atomic<bool> going_{ false };
    std::thread beat_;
};

static Provider provider;

extern "C" __declspec(dllexport) void* HmdDriverFactory(const char* name, int* error)
{
    if (!std::strcmp(name, IServerTrackedDeviceProvider_Version))
        return static_cast<IServerTrackedDeviceProvider*>(&provider);
    if (error)
        *error = VRInitError_Init_InterfaceNotFound;
    return nullptr;
}
