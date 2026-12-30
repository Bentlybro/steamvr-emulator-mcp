#include "shaders.h"
#include <d3dcompiler.h>
#include <cstring>

static const char* kDraw = R"(
Texture2D eye : register(t0);
SamplerState smooth : register(s0);
cbuffer Cut : register(b0) { float2 part; float2 middle; };
struct V { float4 at : SV_Position; float2 uv : TEXCOORD0; };
V vs(uint i : SV_VertexID)
{
    V o;
    float2 c = float2(i & 1, i >> 1) * 2;
    o.at = float4(c.x * 2 - 1, 1 - c.y * 2, 0, 1);
    o.uv = middle + (c - .5) * part;
    return o;
}
float4 ps(V i) : SV_Target
{
    if (any(i.uv < 0) || any(i.uv > 1)) return float4(0, 0, 0, 1);
    return float4(eye.Sample(smooth, i.uv).rgb, 1);
}
)";

ID3D11Buffer* OpenShaders(ID3D11Device* device, ID3D11DeviceContext* context)
{
    ID3DBlob *v = nullptr, *p = nullptr;
    ID3D11VertexShader* vs = nullptr;
    ID3D11PixelShader* ps = nullptr;
    D3DCompile(kDraw, strlen(kDraw), nullptr, nullptr, nullptr, "vs", "vs_5_0", 0, 0, &v, nullptr);
    D3DCompile(kDraw, strlen(kDraw), nullptr, nullptr, nullptr, "ps", "ps_5_0", 0, 0, &p, nullptr);
    if (!v || !p)
        return nullptr;
    device->CreateVertexShader(v->GetBufferPointer(), v->GetBufferSize(), nullptr, &vs);
    device->CreatePixelShader(p->GetBufferPointer(), p->GetBufferSize(), nullptr, &ps);
    CD3D11_BUFFER_DESC room(16, D3D11_BIND_CONSTANT_BUFFER);
    ID3D11Buffer* cut = nullptr;
    device->CreateBuffer(&room, nullptr, &cut);
    CD3D11_SAMPLER_DESC smooth(D3D11_DEFAULT);
    ID3D11SamplerState* sampler = nullptr;
    device->CreateSamplerState(&smooth, &sampler);
    context->IASetPrimitiveTopology(D3D11_PRIMITIVE_TOPOLOGY_TRIANGLELIST);
    context->VSSetShader(vs, nullptr, 0);
    context->PSSetShader(ps, nullptr, 0);
    context->VSSetConstantBuffers(0, 1, &cut);
    context->PSSetSamplers(0, 1, &sampler);
    return cut;
}
