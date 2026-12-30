#pragma once
#include <d3d11.h>

// Compiles the two shaders of the window and sets them. The buffer says which part of the eye is drawn; null: it didn't work.
ID3D11Buffer* OpenShaders(ID3D11Device* device, ID3D11DeviceContext* context);
