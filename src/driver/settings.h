#pragma once
#include <openvr_driver.h>

constexpr const char* kSection = "driver_dreamvr";

inline int32_t Int(const char* key, int32_t otherwise)
{
    vr::EVRSettingsError e = vr::VRSettingsError_None;
    int32_t v = vr::VRSettings()->GetInt32(kSection, key, &e);
    return e == vr::VRSettingsError_None && v > 0 ? v : otherwise;
}

inline float Float(const char* key, float otherwise)
{
    vr::EVRSettingsError e = vr::VRSettingsError_None;
    float v = vr::VRSettings()->GetFloat(kSection, key, &e);
    return e == vr::VRSettingsError_None && v > 0 ? v : otherwise;
}

inline bool Bool(const char* key, bool otherwise)
{
    vr::EVRSettingsError e = vr::VRSettingsError_None;
    bool v = vr::VRSettings()->GetBool(kSection, key, &e);
    return e == vr::VRSettingsError_None ? v : otherwise;
}
