#pragma once
#include <openvr_driver.h>
#include "../shared_state.h"

vr::DriverPose_t ToDriverPose(const Pose& from, bool tracked);
