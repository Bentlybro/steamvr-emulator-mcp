#include "pose.h"

vr::DriverPose_t ToDriverPose(const Pose& from, bool tracked)
{
    vr::DriverPose_t p = {};
    p.qWorldFromDriverRotation.w = 1;
    p.qDriverFromHeadRotation.w = 1;
    for (int i = 0; i < 3; i++)
        p.vecPosition[i] = from.position[i];
    p.qRotation = { from.rotation[0], from.rotation[1], from.rotation[2], from.rotation[3] };
    p.poseIsValid = tracked;
    p.deviceIsConnected = true;
    p.result = tracked ? vr::TrackingResult_Running_OK : vr::TrackingResult_Running_OutOfRange;
    return p;
}
