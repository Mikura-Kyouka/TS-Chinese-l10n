#pragma once
#include <windows.h>
#include <ddraw.h>
#include <new>
#include "movie_surface.h"

// A caller-owned scratch surface isolates the decoder from all caption writes.
// Scratch matches the visible movie, even when the decoder uses a larger surface.
class MovieBlit {
    MovieCaptions captions;

    static bool rgb565(const DDSURFACEDESC& d) {
        const auto& f = d.ddpfPixelFormat;
        return (f.dwFlags & DDPF_RGB) && f.dwRGBBitCount == 16 &&
               f.dwRBitMask == 0xf800 && f.dwGBitMask == 0x07e0 && f.dwBBitMask == 0x001f;
    }

public:
    HRESULT copy(IDirectDrawSurface* dst, RECT* target, IDirectDrawSurface* src,
                 IDirectDrawSurface* scratch, unsigned frames, unsigned frame, bool& drawn,
                 RECT* crop = nullptr) {
        drawn = false;
        auto plain = [&] { return dst->Blt(target, src, crop, DDBLT_WAIT, nullptr); };
        if (!scratch || scratch == src || scratch == dst || !caption_at(frames, frame))
            return plain();
        DDSURFACEDESC a{}, b{};
        a.dwSize = b.dwSize = sizeof(a);
        if (FAILED(src->GetSurfaceDesc(&a)) || FAILED(scratch->GetSurfaceDesc(&b)) ||
            !rgb565(a) || !rgb565(b)) return plain();
        RECT area = crop ? *crop : RECT{0, 0, LONG(a.dwWidth), LONG(a.dwHeight)};
        if (area.left < 0 || area.top < 0 || area.right <= area.left || area.bottom <= area.top ||
            DWORD(area.right) > a.dwWidth || DWORD(area.bottom) > a.dwHeight ||
            DWORD(area.right-area.left) != b.dwWidth || DWORD(area.bottom-area.top) != b.dwHeight ||
            FAILED(scratch->Blt(nullptr, src, crop, DDBLT_WAIT, nullptr))) return plain();
        if (FAILED(scratch->Lock(nullptr, &b, DDLOCK_WAIT, nullptr))) return plain();
        const unsigned pitch = static_cast<unsigned>(b.lPitch);
        HRESULT result = E_FAIL;
        if (b.lPitch <= 0 || b.dwHeight > ~0u / pitch) {
            result = scratch->Unlock(b.lpSurface);
            return FAILED(result) ? result : plain();
        }
        TextSurface pixels{static_cast<unsigned char*>(b.lpSurface), pitch*b.dwHeight,
                           b.dwWidth, b.dwHeight, pitch, 2};
        try {
            drawn = captions.draw(pixels, frames, frame, 0xffff);
        } catch (const std::bad_alloc&) {
            drawn = false;
        }
        result = scratch->Unlock(b.lpSurface);
        if (FAILED(result)) return result;
        if (!drawn) return plain();
        result = dst->Blt(target, scratch, nullptr, DDBLT_WAIT, nullptr);
        if (SUCCEEDED(result)) return result;
        drawn = false;
        return plain();
    }
};
