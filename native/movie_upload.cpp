#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include "supported.h"
#include "movie_surface.h"
#include "movie_scale.h"
#ifdef TS_CAMPAIGN
#include "keyboard_help.h"
#include "resource_routes.h"
#include "speech_surface.h"
#endif

static bool englishGame() {
#ifdef TS_CAMPAIGN
    if (ts_files::rootLayout && !ts_files::mounted) return false;
#endif
    wchar_t path[MAX_PATH];
    DWORD n = GetModuleFileNameW(nullptr, path, MAX_PATH);
    if (!n || n >= MAX_PATH || GetModuleHandleW(nullptr) != reinterpret_cast<HMODULE>(0x400000))
        return false;
    HANDLE file = CreateFileW(path, GENERIC_READ, FILE_SHARE_READ, nullptr, OPEN_EXISTING, 0, nullptr);
    if (file == INVALID_HANDLE_VALUE) return false;
    bool valid = supported(file, true);
    CloseHandle(file);
    return valid;
}

static void record(const char* key, unsigned frame, int w, int h) {
    FILE* f = nullptr;
    if (!fopen_s(&f, "movie-upload.log", "a")) {
        std::fprintf(f, "%s %u %dx%d\n", key, frame, w, h);
        std::fclose(f);
    }
}

template<class T> static bool sample(DWORD address, T& value) {
    return address >= 0x10000 && address < 0x80000000u-sizeof(T) &&
        ReadProcessMemory(GetCurrentProcess(), reinterpret_cast<const void*>(address),
                          &value, sizeof(value), nullptr);
}

#ifdef TS_CAMPAIGN
// Only observe speech handed to the mixer. Ignore queued requests and the
// interval during which the previous index survives without an active channel.
static bool activeSpeech(int& index, char (&map)[16]) {
    int cached = -1, confirm = -1;
    DWORD buffer = 0, scenario = 0;
    if (!sample(0x712614, index) || index < 0 || index >= 575 ||
        !sample(0x80fc88, cached) || cached != index ||
        !sample(0x80fc9c, buffer) || !buffer ||
        !sample(0x7e2438, scenario) || !scenario || scenario > 0x7ffff000 ||
        !sample(scenario+0x800, map) || !std::memchr(map, 0, sizeof(map))) return false;
    for (int i = 0; i < 5; ++i) {
        const DWORD base = 0x7a2448 + 0xa8*i;
        DWORD pointer = 0;
        WORD flags = 0;
        if (sample(base+0x24, pointer) && pointer == buffer &&
            sample(base+0x1c, flags) && flags)
            return sample(0x712614, confirm) && confirm == index;
    }
    return false;
}
#endif

// Called on the cnc-ddraw render thread after copying the primary to the locked texture.
extern "C" void ts_movie_upload(void* pixels, int pitch, int width, int height, int bits) noexcept {
    try {
        static const bool valid = englishGame();
        if (!valid || bits != 16 || width <= 0 || height <= 0 || pitch <= 0 ||
            width > pitch/2 || height > INT_MAX/pitch) return;
        static bool started = false;
        if (!started) { record("texture", pitch, width, height); started = true; }
        static MovieCaptions captions;
        TextSurface view{static_cast<unsigned char*>(pixels), unsigned(height*pitch),
                         unsigned(width), unsigned(height), unsigned(pitch), 2};
        unsigned displayHeight = 400;
        static MovieScale scale;
#ifdef TS_SCALE_PREVIEW
        DWORD owner = 0;
        GetWindowThreadProcessId(GetForegroundWindow(), &owner);
        if (owner == GetCurrentProcessId()) {
            unsigned halves = (GetAsyncKeyState(VK_CONTROL) & 0x8000) ? 4u :
                              (GetAsyncKeyState(VK_SHIFT) & 0x8000) ? 3u : 2u;
            displayHeight = scale.compare(view, halves);
        }
        static unsigned previous = 400;
        if (previous != displayHeight) {
            record("preview", displayHeight, width, height);
            previous = displayHeight;
        }
#endif
        static const Cue* last = nullptr;
        struct Player { DWORD decoder, pad[12]; int x, y, w, h; } movie{};
        struct Clock { unsigned frame, frames; } clock{};
        DWORD player = 0, current = 0;
#ifdef TS_CAMPAIGN
        static speech::Player dialogue;
        if (ts_files::mounted && sample(0x806e1c, player) && !player) {
            int index;
            char map[16]{};
            if (activeSpeech(index, map)) dialogue.draw(view, map, index, GetTickCount());
            else dialogue.reset();
            last = nullptr;
            return;
        }
        dialogue.reset();
#endif
        if (!sample(0x806e1c, player) || !player || !sample(player, movie) ||
            !movie.decoder || movie.decoder > 0x7ffff000 ||
            !sample(movie.decoder+0x4f8, clock) || !sample(0x806e1c, current) || current != player ||
            movie.w != 640 || movie.h != 400 || movie.x < 0 || movie.y < 0 ||
            movie.x > width-movie.w || movie.y > height-movie.h) {
            last = nullptr;
            return;
        }
#ifndef TS_SCALE_PREVIEW
        if (clock.frames && clock.frame < clock.frames) {
            displayHeight = scale.movie(view, movie.x, movie.y, movie.w, movie.h);
            static DWORD previousDecoder = 0;
            if (displayHeight == 800 && previousDecoder != movie.decoder) {
                record("movie-2x", clock.frames, 1280, 800);
                previousDecoder = movie.decoder;
            }
        }
#endif
        auto cue = caption_at(clock.frames, clock.frame);
        if (!cue) { last = nullptr; return; }
        const unsigned top = displayHeight == 400 ? unsigned(movie.y) : (view.height-displayHeight)/2;
        if (captions.upload(view, movie.x, top, clock.frames, clock.frame, displayHeight) && cue != last) {
            record(cue->key, clock.frame, width, height);
            last = cue;
        }
    } catch (...) {
        // Caption errors must not interrupt the game's texture upload.
    }
}

#ifdef TS_CAMPAIGN
#include "cameo_live.h"
#include "score_live.h"
#endif
#include "briefing_live.h"
