#include "headset.h"
#include "pose.h"
#include "settings.h"
#include <dxgi.h>
#include <cstring>

using namespace vr;

// Tangents of a Quest 2's left eye, roughly; the right eye is its mirror image.
// Games get kUp and kDown the other way round from SteamVR: the tools count with that (vremu/body/lens.py).
static const float kOuter = 1.28f, kInner = .93f, kUp = 1.03f, kDown = 1.19f;

// A flat floor of 3 x 3 m around the start, so SteamVR never asks for a room setup.
static const uint64_t kUniverse = 5150;
static const char* kRoom =
    "{\"jsonid\":\"chaperone_info\",\"version\":5,\"universes\":[{\"universeID\":\"5150\",\"time\":\"\","
    "\"collision_bounds\":[],\"play_area\":[3.0,3.0],"
    "\"seated\":{\"translation\":[0.0,1.7,0.0],\"yaw\":0.0},"
    "\"standing\":{\"translation\":[0.0,0.0,0.0],\"yaw\":0.0}}]}";

static uint64_t FirstAdapter()
{
    IDXGIFactory1* factory = nullptr;
    IDXGIAdapter* adapter = nullptr;
    uint64_t id = 0;
    if (SUCCEEDED(CreateDXGIFactory1(__uuidof(IDXGIFactory1), reinterpret_cast<void**>(&factory))))
    {
        if (SUCCEEDED(factory->EnumAdapters(0, &adapter)))
        {
            DXGI_ADAPTER_DESC about = {};
            adapter->GetDesc(&about);
            std::memcpy(&id, &about.AdapterLuid, sizeof(id));
            adapter->Release();
        }
        factory->Release();
    }
    return id;
}

Headset::Headset(SharedState* link)
    : link_(link), width_(Int("eyeWidth", 1512)), height_(Int("eyeHeight", 1680)), hertz_(Float("hertz", 72)),
      ipd_(Float("ipd", .063f)), virtual_(Bool("noWindow", true)), screen_(link, hertz_)
{
}

EVRInitError Headset::Activate(uint32_t id)
{
    id_ = id;
    auto* p = VRProperties();
    auto c = p->TrackedDeviceToPropertyContainer(id);
    p->SetStringProperty(c, Prop_ModelNumber_String, "Dream VR Emulator");
    p->SetStringProperty(c, Prop_ManufacturerName_String, "Dream VR");
    p->SetStringProperty(c, Prop_TrackingSystemName_String, "dreamvr");
    p->SetStringProperty(c, Prop_RenderModelName_String, "generic_hmd");
    p->SetFloatProperty(c, Prop_UserIpdMeters_Float, ipd_);
    p->SetFloatProperty(c, Prop_UserHeadToEyeDepthMeters_Float, 0);
    p->SetFloatProperty(c, Prop_DisplayFrequency_Float, hertz_);
    p->SetFloatProperty(c, Prop_SecondsFromVsyncToPhotons_Float, .011f);
    p->SetBoolProperty(c, Prop_IsOnDesktop_Bool, !virtual_);
    p->SetBoolProperty(c, Prop_HasVirtualDisplayComponent_Bool, virtual_);
    p->SetBoolProperty(c, Prop_DisplayDebugMode_Bool, !virtual_);
    p->SetBoolProperty(c, Prop_ContainsProximitySensor_Bool, true);
    p->SetUint64Property(c, Prop_GraphicsAdapterLuid_Uint64, FirstAdapter());
    p->SetUint64Property(c, Prop_CurrentUniverseId_Uint64, kUniverse);
    p->SetStringProperty(c, Prop_DriverProvidedChaperoneJson_String, kRoom);
    p->SetBoolProperty(c, Prop_DriverProvidedChaperoneVisibility_Bool, false);
    VRDriverInput()->CreateBooleanComponent(c, "/proximity", &worn_);
    VRDriverInput()->UpdateBooleanComponent(worn_, true, 0);
    return VRInitError_None;
}

void* Headset::GetComponent(const char* name)
{
    if (!std::strcmp(name, IVRDisplayComponent_Version))
        return static_cast<IVRDisplayComponent*>(this);
    if (virtual_ && !std::strcmp(name, IVRVirtualDisplay_Version))
        return static_cast<IVRVirtualDisplay*>(&screen_);
    return nullptr;
}

DriverPose_t Headset::ToPose() const
{
    return ToDriverPose(link_->head, true);
}

void Headset::Send()
{
    if (id_ == k_unTrackedDeviceIndexInvalid)
        return;
    auto pose = ToPose();
    VRServerDriverHost()->TrackedDevicePoseUpdated(id_, pose, sizeof(pose));
    VRDriverInput()->UpdateBooleanComponent(worn_, link_->worn != 0, 0);
}

void Headset::GetWindowBounds(int32_t* x, int32_t* y, uint32_t* width, uint32_t* height)
{
    *x = *y = 0;
    *width = width_ * 2;
    *height = height_;
}

void Headset::GetRecommendedRenderTargetSize(uint32_t* width, uint32_t* height)
{
    *width = width_;
    *height = height_;
}

void Headset::GetEyeOutputViewport(EVREye eye, uint32_t* x, uint32_t* y, uint32_t* width, uint32_t* height)
{
    *x = eye == Eye_Left ? 0 : width_;
    *y = 0;
    *width = width_;
    *height = height_;
}

void Headset::GetProjectionRaw(EVREye eye, float* left, float* right, float* top, float* bottom)
{
    *left = eye == Eye_Left ? -kOuter : -kInner;
    *right = eye == Eye_Left ? kInner : kOuter;
    *top = -kUp;
    *bottom = kDown;
}

DistortionCoordinates_t Headset::ComputeDistortion(EVREye, float u, float v)
{
    return { { u, v }, { u, v }, { u, v } };   // no lens
}

bool Headset::ComputeInverseDistortion(HmdVector2_t* result, EVREye, uint32_t, float u, float v)
{
    result->v[0] = u;
    result->v[1] = v;
    return true;
}
