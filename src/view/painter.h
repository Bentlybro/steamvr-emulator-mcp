#pragma once
#include <windows.h>

// Draws what the left eye sees, as SteamVR's compositor has it, into a window of any size.

// 0, or a number that says what is missing.
int OpenPainter(HWND on);
void ClosePainter();

// The window has another size now.
void Resized();

// |whole|: all of the picture instead of filling the window. False: there is nothing to draw on, or nobody can see it.
bool Paint(bool whole);
