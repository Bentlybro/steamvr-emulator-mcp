#pragma once

// The pictures of both eyes, from SteamVR's compositor.

bool OpenGraphics();

// Both eyes to a file as rows of 4 bytes a pixel, left first; prints the answer.
void Take(const char* path);
