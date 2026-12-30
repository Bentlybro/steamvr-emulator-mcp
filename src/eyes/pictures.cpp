#include "pictures.h"
#include <openvr.h>
#include <d3d11.h>
#include <cstdio>

static ID3D11Device* device = nullptr;
static ID3D11DeviceContext* context = nullptr;

struct Eye
{
    ID3D11ShaderResourceView* view = nullptr;
    ID3D11Resource* texture = nullptr;
    ID3D11Texture2D* read = nullptr;
    D3D11_TEXTURE2D_DESC about = {};

    bool Open(vr::EVREye which)
    {
        auto error = vr::VRCompositor()->GetMirrorTextureD3D11(which, device, reinterpret_cast<void**>(&view));
        if (error != vr::VRCompositorError_None || !view)
            return false;
        view->GetResource(&texture);
        static_cast<ID3D11Texture2D*>(texture)->GetDesc(&about);
        auto copy = about;
        copy.MipLevels = copy.ArraySize = 1;
        copy.SampleDesc = { 1, 0 };
        copy.Usage = D3D11_USAGE_STAGING;
        copy.BindFlags = copy.MiscFlags = 0;
        copy.CPUAccessFlags = D3D11_CPU_ACCESS_READ;
        return SUCCEEDED(device->CreateTexture2D(&copy, nullptr, &read));
    }

    bool Write(FILE* out)
    {
        D3D11_MAPPED_SUBRESOURCE rows = {};
        context->CopySubresourceRegion(read, 0, 0, 0, 0, texture, 0, nullptr);
        if (FAILED(context->Map(read, 0, D3D11_MAP_READ, 0, &rows)))
            return false;
        for (UINT y = 0; y < about.Height; y++)
            std::fwrite(static_cast<char*>(rows.pData) + y * rows.RowPitch, 4, about.Width, out);
        context->Unmap(read, 0);
        return true;
    }

    void Close()
    {
        if (read) read->Release();
        if (texture) texture->Release();
        if (view) vr::VRCompositor()->ReleaseMirrorTextureD3D11(view);
        *this = Eye();
    }
};

static Eye eyes[2];

static bool Open()
{
    if (eyes[0].read && eyes[1].read)
        return true;
    for (int i = 0; i < 2; i++)
        if (!eyes[i].read && !eyes[i].Open(static_cast<vr::EVREye>(i)))
            return eyes[i].Close(), false;
    Sleep(200);   // the compositor fills them from its next pictures on
    return true;
}

bool OpenGraphics()
{
    D3D11CreateDevice(nullptr, D3D_DRIVER_TYPE_HARDWARE, nullptr, 0, nullptr, 0, D3D11_SDK_VERSION, &device, nullptr, &context);
    return device != nullptr;
}

void Take(const char* path)
{
    FILE* out = nullptr;
    if (!Open())
        return void(std::printf("no picture from the compositor\n"));
    if (fopen_s(&out, path, "wb"))
        return void(std::printf("no such file\n"));
    bool good = eyes[0].Write(out) && eyes[1].Write(out);
    std::fclose(out);
    if (good)
        std::printf("ok %u %u %u\n", eyes[0].about.Width, eyes[0].about.Height, eyes[0].about.Format);
    else
        std::printf("no reading the picture\n");
}
