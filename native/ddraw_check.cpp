// Exercise the local DirectDraw implementation without opening a campaign.
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>
#include <ddraw.h>
#include "movie_ddraw.h"
#include "movie_scale.h"
#include <algorithm>
#include <cassert>
#include <cstdio>
#include <cstdlib>

static void check(HRESULT result, const char* step) {
    if (FAILED(result)) {
        std::fprintf(stderr, "%s failed (%08lx)\n", step, result);
        std::exit(1);
    }
}

static DDSURFACEDESC lockSurface(IDirectDrawSurface* surface) {
    DDSURFACEDESC d{};
    d.dwSize = sizeof(d);
    check(surface->Lock(nullptr, &d, DDLOCK_WAIT, nullptr), "Lock");
    return d;
}

static void checkScale() {
    MovieScale scale;
    for (unsigned halves : {3u, 4u}) {
        std::vector<unsigned char> pixels(4096*1080);
        TextSurface s{pixels.data(), 4096*1080, 1920, 1080, 4096, 2};
        for (unsigned y = 0; y < 400; ++y)
            for (unsigned x = 0; x < 640; ++x) {
                auto p = s.data+(340+y)*s.pitch+1280+2*x;
                p[0] = static_cast<unsigned char>(x);
                p[1] = static_cast<unsigned char>(y);
            }
        pixels[0] = 1;
        assert(scale.compare(s, halves) == 400);
        pixels[0] = 0;
        assert(scale.compare(s, 2) == 400);
        assert(scale.movie(s, 640, 340, 160, 100) == 400);
        assert(scale.movie(s, 639, 340, 640, 400) == 400);
        auto shortView = s;
        shortView.height = 900;
        assert(scale.movie(shortView, 640, 250, 640, 400) == 400);
        unsigned height = halves == 4 ? scale.movie(s, 640, 340, 640, 400) : scale.compare(s, halves);
        unsigned width = halves*320;
        assert(height == halves*200);
        for (unsigned y = 0; y < height; ++y) {
            auto row = s.data+((1080-height)/2+y)*s.pitch+1920-width;
            assert(!row[-1] && !row[width*2]);
            for (unsigned x = 0; x < width; ++x) {
                assert(row[2*x] == ((2*x+1)/halves)%256);
                assert(row[2*x+1] == ((2*y+1)/halves)%256);
            }
        }
        MovieCaptions captions;
        assert(captions.upload(s, 640, (1080-height)/2, cues[0].frames, cues[0].start, height));
        assert(std::find(pixels.begin()+((1080+height)/2+16)*4096, pixels.end(), 255) != pixels.end());
    }
}

int wmain(int argc, wchar_t** argv) {
    checkScale();
    auto module = argc == 2 ? LoadLibraryExW(argv[1], nullptr, LOAD_WITH_ALTERED_SEARCH_PATH)
                            : LoadLibraryW(L".\\ddraw.dll");
    if (!module) return 2;
    auto proc = GetProcAddress(module, "DirectDrawCreate");
    if (!proc) return 3;
    decltype(&DirectDrawCreate) create;
    std::memcpy(&create, &proc, sizeof(create));
#ifdef TS_DUAL_DRIVER
    auto volatile systemFactory = &DirectDrawCreate;
    if (argc != 2 || systemFactory == create) return 5;
#endif
    IDirectDraw* dd = nullptr;
    check(create(nullptr, &dd, nullptr), "DirectDrawCreate");
    HWND window = CreateWindowW(L"STATIC", L"TS surface test", WS_POPUP, 0, 0, 640, 400,
                                nullptr, nullptr, GetModuleHandle(nullptr), nullptr);
    if (!window) return 4;
    check(dd->SetCooperativeLevel(window, DDSCL_NORMAL), "SetCooperativeLevel");
    DDSURFACEDESC d{};
    d.dwSize = sizeof(d);
    d.dwFlags = DDSD_WIDTH | DDSD_HEIGHT | DDSD_CAPS | DDSD_PIXELFORMAT;
    d.dwWidth = 640;
    d.dwHeight = 400;
    d.ddsCaps.dwCaps = DDSCAPS_OFFSCREENPLAIN | DDSCAPS_SYSTEMMEMORY;
    auto& pf = d.ddpfPixelFormat;
    pf.dwSize = sizeof(pf);
    pf.dwFlags = DDPF_RGB;
    pf.dwRGBBitCount = 16;
    pf.dwRBitMask = 0xf800;
    pf.dwGBitMask = 0x07e0;
    pf.dwBBitMask = 0x001f;
    IDirectDrawSurface *src = nullptr, *dst = nullptr;
    check(dd->CreateSurface(&d, &src, nullptr), "Create source");
    check(dd->CreateSurface(&d, &dst, nullptr), "Create target");
    auto desc = lockSurface(src);
    const auto& format = desc.ddpfPixelFormat;
    std::printf("Surface %lux%lu pitch %ld bits %lu masks %lx/%lx/%lx\n",
                desc.dwWidth, desc.dwHeight, desc.lPitch, format.dwRGBBitCount,
                format.dwRBitMask, format.dwGBitMask, format.dwBBitMask);
    assert(desc.dwWidth == 640 && desc.dwHeight == 400 && desc.lPitch > 0);
    assert(format.dwRGBBitCount == 16 && desc.lPitch >= 1280);
    unsigned pitch = static_cast<unsigned>(desc.lPitch);
    std::vector<unsigned char> original(pitch*400);
    for (unsigned i = 0; i < original.size(); ++i) original[i] = static_cast<unsigned char>(i*37);
    std::memcpy(desc.lpSurface, original.data(), original.size());
    check(src->Unlock(desc.lpSurface), "Unlock source");
    IDirectDrawSurface* scratch = nullptr;
    check(dd->CreateSurface(&d, &scratch, nullptr), "Create scratch");
    MovieBlit blit;
    MovieCaptions captions;
    auto staged = original;
    TextSurface view{staged.data(), pitch*400, 640, 400, pitch, 2};
    unsigned copied = 0;
    std::vector<unsigned char> padded(4096*1080, 55);
    TextSurface texture{padded.data(), 4096*1080, 1920, 1080, 4096, 2};
    for (const auto& cue : cues) {
        bool active = captions.present(view, cue.frames, cue.start, 0xffff, [&] {
            bool drawn = false;
            check(blit.copy(dst, nullptr, src, scratch, cue.frames, cue.start, drawn), "Caption copy");
            assert(drawn);
            auto input = lockSurface(src);
            assert(input.lPitch == desc.lPitch);
            assert(!std::memcmp(input.lpSurface, original.data(), original.size()));
            check(src->Unlock(input.lpSurface), "Unlock source");
            auto out = lockSurface(dst);
            assert(out.lPitch >= 1280);
            for (unsigned y = 0; y < 400; ++y)
                assert(!std::memcmp(static_cast<unsigned char*>(out.lpSurface)+y*out.lPitch,
                                    staged.data()+y*pitch, 1280));
            check(dst->Unlock(out.lpSurface), "Unlock target");
            ++copied;
        });
        assert(active && staged == original);
        assert(captions.upload(texture, 640, 340, cue.frames, cue.start));
        unsigned w, h;
        assert(ts_render(nullptr, cue.key, ~0u, nullptr, 0, &w, &h));
        std::vector<unsigned char> ink(w*h);
        assert(ts_render(nullptr, cue.key, ~0u, ink.data(), w*h, &w, &h));
        for (unsigned j = 0; j < 2*h; ++j) {
            auto line = padded.data()+(756+j)*4096+2*(960-w);
            assert(line[-1] == 55 && line[w*4] == 55);
            for (unsigned k = 0; k < w*4; ++k)
                assert(line[k] == (ink[j/2*w+k/4] ? 255 : 0));
            std::memset(line, 55, w*4);
        }
        assert(captions.upload(view, 0, 0, cue.frames, cue.start));
        auto fallback = lockSurface(dst);
        for (unsigned j = 0; j < 400; ++j)
            assert(!std::memcmp(static_cast<unsigned char*>(fallback.lpSurface)+j*fallback.lPitch,
                                staged.data()+j*pitch, 1280));
        check(dst->Unlock(fallback.lpSurface), "Unlock fallback comparison");
        staged = original;
        view.data = staged.data();
    }
    bool drawn = true;
    check(blit.copy(dst, nullptr, src, scratch, cues[0].frames, cues[0].frames, drawn), "No caption");
    assert(!drawn);
    auto clean = lockSurface(dst);
    assert(clean.lPitch == desc.lPitch && !std::memcmp(clean.lpSurface, original.data(), original.size()));
    check(dst->Unlock(clean.lpSurface), "Unlock clean frame");
    for (auto unavailable : {static_cast<IDirectDrawSurface*>(nullptr), src, dst}) {
        auto dirty = lockSurface(dst);
        assert(dirty.lPitch == desc.lPitch);
        std::memset(dirty.lpSurface, 0, original.size());
        check(dst->Unlock(dirty.lpSurface), "Unlock blank target");
        drawn = true;
        check(blit.copy(dst, nullptr, src, unavailable, cues[0].frames, cues[0].start, drawn),
              "Scratch fallback");
        assert(!drawn);
        clean = lockSurface(dst);
        assert(clean.lPitch == desc.lPitch && !std::memcmp(clean.lpSurface, original.data(), original.size()));
        check(dst->Unlock(clean.lpSurface), "Unlock fallback");
    }
    // English 2.03 GDI intro with StretchMovies=no on a 1920x1080 game surface.
    d.dwWidth = 1920;
    d.dwHeight = 1080;
    IDirectDrawSurface *wide = nullptr, *screen = nullptr;
    check(dd->CreateSurface(&d, &wide, nullptr), "Create decoder surface");
    check(dd->CreateSurface(&d, &screen, nullptr), "Create display surface");
    auto input = lockSurface(wide);
    assert(input.lPitch >= 3840);
    std::memset(input.lpSurface, 37, input.lPitch*1080);
    for (unsigned y = 0; y < 400; ++y)
        std::memcpy(static_cast<unsigned char*>(input.lpSurface)+y*input.lPitch,
                    original.data()+y*pitch, 1280);
    check(wide->Unlock(input.lpSurface), "Unlock decoder surface");
    auto display = lockSurface(screen);
    assert(display.lPitch >= 3840);
    std::memset(display.lpSurface, 91, display.lPitch*1080);
    check(screen->Unlock(display.lpSurface), "Unlock display surface");
    RECT crop{0, 0, 640, 400}, target{640, 340, 1280, 740};
    unsigned tested = 0;
    auto verify = [&](unsigned frame, bool active) {
        staged = original;
        view.data = staged.data();
        assert(captions.draw(view, 2716, frame, 0xffff) == active);
        check(blit.copy(screen, &target, wide, scratch, 2716, frame, drawn, &crop), "Cropped movie");
        assert(drawn == active);
        auto out = lockSurface(screen);
        std::vector<unsigned char> expected(out.lPitch*1080, 91);
        for (unsigned y = 0; y < 400; ++y)
            std::memcpy(expected.data()+(y+340)*out.lPitch+1280, staged.data()+y*pitch, 1280);
        assert(!std::memcmp(out.lpSurface, expected.data(), expected.size()));
        check(screen->Unlock(out.lpSurface), "Unlock cropped output");
    };
    for (const auto& cue : cues) if (cue.frames == 2716) {
        verify(cue.start, true);
        ++tested;
    }
    assert(tested == 46);
    verify(2716, false);
    std::printf("%u GDI intro crops and clean frame verified at 1080p\n", tested);
    screen->Release();
    wide->Release();
    scratch->Release();
    std::printf("%u caption copies verified with untouched source\n", copied);
    dst->Release();
    src->Release();
    dd->Release();
    DestroyWindow(window);
    FreeLibrary(module);
}
