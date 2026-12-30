#include "controller.h"
#include "looks.h"
#include "pose.h"
#include "settings.h"
#include <string>

using namespace vr;

EVRInitError Controller::Activate(uint32_t id)
{
    id_ = id;
    bool left = side_ == 0;
    auto* p = VRProperties();
    auto c = p->TrackedDeviceToPropertyContainer(id);
    const Look& look = Bool("index", false) ? kIndex : kTouch;
    index_ = look.index;
    p->SetStringProperty(c, Prop_TrackingSystemName_String, look.system);
    p->SetStringProperty(c, Prop_ManufacturerName_String, look.maker);
    p->SetStringProperty(c, Prop_ModelNumber_String, look.model[side_]);
    p->SetStringProperty(c, Prop_RenderModelName_String, look.shape[side_]);
    p->SetStringProperty(c, Prop_ControllerType_String, look.kind);
    p->SetStringProperty(c, Prop_InputProfilePath_String, look.profile);
    p->SetInt32Property(c, Prop_ControllerRoleHint_Int32, left ? TrackedControllerRole_LeftHand : TrackedControllerRole_RightHand);

    auto* in = VRDriverInput();
    std::string lower = look.lower[side_], upper = look.upper[side_], stick = look.stick;
    auto button = [&](Part part, const std::string& path) { in->CreateBooleanComponent(c, path.c_str(), &switches_[part]); };
    button(LowerClick, lower + "/click");
    button(LowerTouch, lower + "/touch");
    button(UpperClick, upper + "/click");
    button(UpperTouch, upper + "/touch");
    button(StickClick, stick + "/click");
    button(StickTouch, stick + "/touch");
    button(System, "/input/system/click");
    button(Rest, index_ ? "/input/trackpad/touch" : "/input/thumbrest/touch");
    if (index_)
    {
        button(TriggerClick, "/input/trigger/click");
        button(SystemTouch, "/input/system/touch");
    }
    button(TriggerTouch, "/input/trigger/touch");
    button(GripTouch, "/input/grip/touch");
    auto axis = [&](Axis a, const std::string& path, EVRScalarUnits units)
    {
        in->CreateScalarComponent(c, path.c_str(), &axes_[a], VRScalarType_Absolute, units);
    };
    axis(TriggerValue, "/input/trigger/value", VRScalarUnits_NormalizedOneSided);
    axis(GripValue, "/input/grip/value", VRScalarUnits_NormalizedOneSided);
    axis(StickX, stick + "/x", VRScalarUnits_NormalizedTwoSided);
    axis(StickY, stick + "/y", VRScalarUnits_NormalizedTwoSided);
    if (index_)
    {
        // an Index grip is felt twice: how far the hand is closed, and how hard it squeezes
        axis(GripForce, "/input/grip/force", VRScalarUnits_NormalizedOneSided);
        axis(FingerIndex, "/input/finger/index", VRScalarUnits_NormalizedOneSided);
        axis(FingerMiddle, "/input/finger/middle", VRScalarUnits_NormalizedOneSided);
        axis(FingerRing, "/input/finger/ring", VRScalarUnits_NormalizedOneSided);
        axis(FingerPinky, "/input/finger/pinky", VRScalarUnits_NormalizedOneSided);
    }
    in->CreateHapticComponent(c, "/output/haptic", &buzz_);
    return VRInitError_None;
}

DriverPose_t Controller::GetPose()
{
    return ToDriverPose(Now().pose, Now().tracked != 0);
}

void Controller::Send()
{
    if (id_ == k_unTrackedDeviceIndexInvalid)
        return;
    auto pose = GetPose();
    VRServerDriverHost()->TrackedDevicePoseUpdated(id_, pose, sizeof(pose));
    Hand h = Now();
    uint32_t touched = h.touched | h.pressed;
    bool pushed = h.stick[0] != 0 || h.stick[1] != 0;
    bool on[Switches];
    on[LowerClick] = h.pressed & kLower;
    on[LowerTouch] = touched & kLower;
    on[UpperClick] = h.pressed & kUpper;
    on[UpperTouch] = touched & kUpper;
    on[StickClick] = h.pressed & kStickClick;
    on[StickTouch] = (touched & kStickClick) || pushed;
    on[System] = h.pressed & kSystem;
    on[Rest] = touched & kThumbrest;
    on[TriggerTouch] = h.trigger > 0;
    on[GripTouch] = h.grip > 0;
    on[TriggerClick] = h.trigger > .95f;
    on[SystemTouch] = touched & kSystem;
    for (int i = 0; i < Switches; i++)
        if (switches_[i])
            VRDriverInput()->UpdateBooleanComponent(switches_[i], on[i], 0);
    const float values[Axes] = { h.trigger, h.grip, h.stick[0], h.stick[1], h.grip, h.trigger, h.grip, h.grip, h.grip };
    for (int i = 0; i < Axes; i++)
        if (axes_[i])
            VRDriverInput()->UpdateScalarComponent(axes_[i], values[i], 0);
}

void Controller::Heard(const VREvent_t& e)
{
    if (e.eventType == VREvent_Input_HapticVibration && e.data.hapticVibration.componentHandle == buzz_)
        link_->buzzes[side_]++;
}
