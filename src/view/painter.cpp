#include "painter.h"
#include "shaders.h"
#include <openvr.h>
#include <d3d11.h>
#include <dxgi1_3.h>
#include <algorithm>

// where straight ahead is in the picture, from the top: games draw a little more above it than below (vremu/body/lens.py)
static const float kAhead = 1.19f / (1.19f + 1.03f);

static HWND window;
static ID3D11Device* device;
static ID3D11DeviceContext* context;
static IDXGISwapChain* chain;
static ID3D11RenderTargetView* target;
static DXGI_FORMAT shown = DXGI_FORMAT_R8G8B8A8_UNORM;
static ID3D11ShaderResourceView* eye;
static ID3D11Buffer* cut;
static float eyeAspect;

static void Target()
{
    ID3D11Texture2D* back = nullptr;
    chain->GetBuffer(0, IID_PPV_ARGS(&back));
    D3D11_RENDER_TARGET_VIEW_DESC how = {};
    how.Format = shown;
    how.ViewDimension = D3D11_RTV_DIMENSION_TEXTURE2D;
    device->CreateRenderTargetView(back, &how, &target);
    back->Release();
}

int OpenPainter(HWND on)
{
    window = on;
    DXGI_SWAP_CHAIN_DESC how = {};
    how.BufferCount = 2;
    how.BufferDesc.Format = DXGI_FORMAT_R8G8B8A8_UNORM;
    how.BufferUsage = DXGI_USAGE_RENDER_TARGET_OUTPUT;
    how.OutputWindow = on;
    how.SampleDesc.Count = 1;
    how.Windowed = TRUE;
    how.SwapEffect = DXGI_SWAP_EFFECT_FLIP_DISCARD;
    if (FAILED(D3D11CreateDeviceAndSwapChain(nullptr, D3D_DRIVER_TYPE_HARDWARE, nullptr, 0, nullptr, 0, D3D11_SDK_VERSION, &how,
        &chain, &device, nullptr, &context)))
        return 4;
    if (vr::VRCompositor()->GetMirrorTextureD3D11(vr::Eye_Left, device, reinterpret_cast<void**>(&eye)) || !eye)
        return 5;
    D3D11_SHADER_RESOURCE_VIEW_DESC seen;
    eye->GetDesc(&seen);
    if (seen.Format == DXGI_FORMAT_R8G8B8A8_UNORM_SRGB || seen.Format == DXGI_FORMAT_B8G8R8A8_UNORM_SRGB)
        shown = DXGI_FORMAT_R8G8B8A8_UNORM_SRGB;   // read as light, so written as light
    Target();
    ID3D11Resource* texture = nullptr;
    eye->GetResource(&texture);
    D3D11_TEXTURE2D_DESC size;
    static_cast<ID3D11Texture2D*>(texture)->GetDesc(&size);
    eyeAspect = float(size.Width) / size.Height;
    texture->Release();
    cut = OpenShaders(device, context);
    return cut ? 0 : 6;
}

void ClosePainter() { vr::VRCompositor()->ReleaseMirrorTextureD3D11(eye); }

void Resized()
{
    if (!chain)
        return;
    if (target) target->Release();
    target = nullptr;
    chain->ResizeBuffers(0, 0, 0, DXGI_FORMAT_UNKNOWN, 0);
    Target();
}

bool Paint(bool whole)
{
    RECT r;
    GetClientRect(window, &r);
    if (!target || r.right <= 0 || r.bottom <= 0)
        return false;
    float aspect = float(r.right) / r.bottom / eyeAspect;   // of the window, in eyes
    float w = whole ? std::max(1.f, aspect) : std::min(1.f, aspect), h = w / aspect;
    float y = h < 1 ? std::clamp(kAhead, h / 2, 1 - h / 2) : .5f;
    const float part[4] = { w, h, .5f, y };
    context->UpdateSubresource(cut, 0, nullptr, part, 0, 0);
    D3D11_VIEWPORT port = { 0, 0, float(r.right), float(r.bottom), 0, 1 };
    context->RSSetViewports(1, &port);
    context->OMSetRenderTargets(1, &target, nullptr);
    context->PSSetShaderResources(0, 1, &eye);
    context->Draw(3, 0);
    return chain->Present(1, 0) != DXGI_STATUS_OCCLUDED;
}
