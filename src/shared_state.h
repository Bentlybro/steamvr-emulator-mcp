#pragma once
#include <cstdint>

// What the tools and the driver share: a named block of memory. vremu/body/memory.py has the same layout, keep them alike.
constexpr uint32_t kMagic = 0x56524d55;   // "VRMU"
constexpr uint32_t kLayout = 1;
constexpr const char* kBlockName = "Local\\DreamVrEmulator";

enum Button : uint32_t
{
    kLower = 1,        // X on the left, A on the right
    kUpper = 2,        // Y on the left, B on the right
    kStickClick = 4,
    kSystem = 8,
    kThumbrest = 16,
};

#pragma pack(push, 4)
struct Pose
{
    float position[3];   // metres, standing room: y is up, -z is ahead
    float rotation[4];   // w x y z
};

struct Hand
{
    uint32_t tracked;
    Pose pose;
    uint32_t pressed;
    uint32_t touched;
    float trigger;
    float grip;
    float stick[2];
};

struct SharedState
{
    uint32_t magic;
    uint32_t layout;
    uint32_t worn;        // the headset is on a head
    Pose head;
    Hand hands[2];        // left, right
    // written by the driver
    uint32_t running;     // frames of poses sent
    uint32_t presented;   // pictures the compositor gave to the display
    uint32_t buzzes[2];   // haptic pulses asked for, left and right
};
#pragma pack(pop)
