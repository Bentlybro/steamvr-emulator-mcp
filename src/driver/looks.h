#pragma once

// What a kind of controller calls itself and its buttons, as SteamVR's own profiles do. l and r: left, right.
struct Look
{
    const char *system, *maker, *model[2], *shape[2], *kind, *profile, *lower[2], *upper[2], *stick;
    bool index;
};

constexpr Look kTouch = {
    "oculus", "Oculus", { "Oculus Quest2 (Left Controller)", "Oculus Quest2 (Right Controller)" },
    { "oculus_quest2_controller_left", "oculus_quest2_controller_right" }, "oculus_touch", "{oculus}/input/touch_profile.json",
    { "/input/x", "/input/a" }, { "/input/y", "/input/b" }, "/input/joystick", false };

constexpr Look kIndex = {
    "lighthouse", "Valve", { "Knuckles Left", "Knuckles Right" },
    { "{indexcontroller}valve_controller_knu_1_0_left", "{indexcontroller}valve_controller_knu_1_0_right" }, "knuckles",
    "{indexcontroller}/input/index_controller_profile.json",
    { "/input/a", "/input/a" }, { "/input/b", "/input/b" }, "/input/thumbstick", true };
