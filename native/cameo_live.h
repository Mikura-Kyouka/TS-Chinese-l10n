#pragma once
#include <intrin.h>
#include "detours/detours.h"

namespace cameo_live {
struct Point { int x, y; };
struct Rect { int x, y, w, h; };
using Label = void (__fastcall*)(const char*, const Point*, const Rect*, int);
static Label original = reinterpret_cast<Label>(0x5f66e0);

static bool draw(const char* name, const Point* position, const Rect* clip, int width) {
    DWORD scenario, surface, table, fill;
    char map[16]{};
    if (!name || !position || !clip || width != 62 ||
        !sample(0x7e2438, scenario) || !scenario || scenario > 0x7ffff000 ||
        !sample(scenario+0x800, map) || !std::memchr(map, 0, sizeof(map)) ||
        !sample(0x74c5d0, surface) || !sample(surface, table) ||
        !sample(table+0x14, fill) || fill < 0x401000 || fill >= 0x6ca000) return false;
    auto ext = std::strchr(map, '.');
    if (!ext || _stricmp(ext, ".MAP")) return false;
    *ext = 0;
    _strupr_s(map);
    unsigned char mask[10][62];
    if (!ts_cameo(map, name, mask[0], sizeof(mask))) return false;
    const int x = clip->x + position->x + 1, y = clip->y + position->y - 4;
    static unsigned logged = 0;
    if (logged < 6) {
        record("cameo", logged++, x, y);
        record("clip", unsigned(clip->y), clip->w, clip->h);
    }
    if (x < clip->x || y < clip->y || x+62 > clip->x+clip->w ||
        y+10 > clip->y+clip->h) return false;
    // Use the sidebar surface's own Fill_Rect, before progress and ready indicators.
    using Fill = bool (__thiscall*)(void*, Rect*, unsigned);
    auto rect = reinterpret_cast<Fill>(fill);
    for (int shadow = 1; shadow >= 0; --shadow)
        for (int row = 0; row < 10; ++row)
            for (int col = 0; col < 62;) {
                if (!mask[row][col]) { ++col; continue; }
                int start = col++;
                while (col < 62 && mask[row][col]) ++col;
                Rect run{x+start+shadow, y+row+shadow, col-start, 1};
                if (run.x+run.w <= clip->x+clip->w && run.y < clip->y+clip->h)
                    rect(reinterpret_cast<void*>(surface), &run, shadow ? 0 : 0xffff);
            }
    return true;
}

static void __fastcall label(const char* name, const Point* p, const Rect* clip, int width) {
    BYTE enabled = 0;
    if (sample(0x74a01c, enabled) && enabled == 1 && draw(name, p, clip, width)) return;
    original(name, p, clip, width);
}

// Both sidebar formatters pass the formatted string to the same native renderer.
// Use their fixed frames only on the supported executable. Leave counts alone.
using Render = Point* (__fastcall*)(Point*, const char*, DWORD, const Rect*, const Point*,
                                    DWORD, DWORD, DWORD, DWORD);
static Render render = reinterpret_cast<Render>(0x474a50);
static Point* __fastcall status(Point* result, const char* text, DWORD surface, const Rect* clip,
                               const Point* pos, DWORD palette, DWORD bg, DWORD style, DWORD flag) {
    const DWORD caller = DWORD(_ReturnAddress());
    DWORD outer, sidebar, table, fill;
    // 0x208 bytes of locals, seven stack arguments and the inner return address.
    if ((caller == 0x474ed3 || caller == 0x474df8) && (style == 0x142 || style == 0x42) &&
        sample(DWORD(_AddressOfReturnAddress()) + 0x228, outer) &&
        ((caller == 0x474ed3 && outer == 0x5f5488) || (caller == 0x474df8 && outer == 0x5f55d2)) &&
        text && result && clip && pos && sample(0x74c5d0, sidebar) && sidebar == surface &&
        sample(surface, table) && sample(table+0x14, fill) && fill >= 0x401000 && fill < 0x6ca000) {
        struct State { const char* english; int width; unsigned long long rows[10]; };
        static constexpr State states[] = {
#include "status.inc"
        };
        for (const auto& state : states) {
            if (std::strcmp(text, state.english)) continue;
            const int x = pos->x - ((style & 0x100) ? state.width/2 : 0);
            if (x < 0 || x+state.width+1 > clip->w || pos->y < 0 || pos->y+11 > clip->h) break;
            using Fill = bool (__thiscall*)(void*, Rect*, unsigned);
            const unsigned ink = !std::strcmp(text, "On Hold") ? 0xf800 : 0xffe0;
            for (int shadow = 1; shadow >= 0; --shadow)
                for (int y = 0; y < 10; ++y)
                    for (int i = 0; i < state.width;) {
                        if (!(state.rows[y] & (1ULL << i))) { ++i; continue; }
                        int start = i++;
                        while (i < state.width && (state.rows[y] & (1ULL << i))) ++i;
                        Rect run{clip->x+x+start+shadow, clip->y+pos->y+y+shadow, i-start, 1};
                        reinterpret_cast<Fill>(fill)(reinterpret_cast<void*>(surface), &run, shadow ? 0 : ink);
                    }
            *result = *pos;
            return result;
        }
    }
    return render(result, text, surface, clip, pos, palette, bg, style, flag);
}

static void installStatus() {
    static bool attempted = false;
    if (attempted) return;
    attempted = true;
    if (DetourTransactionBegin() != NO_ERROR) return;
    if (DetourUpdateThread(GetCurrentThread()) != NO_ERROR ||
        DetourAttach(reinterpret_cast<PVOID*>(&render), reinterpret_cast<PVOID>(status)) != NO_ERROR) {
        DetourTransactionAbort();
        return;
    }
    record("status-init", unsigned(DetourTransactionCommit()), 0, 0);
}

static void install() {
    static bool attempted = false;
    if (attempted) return;
    attempted = true;
    if (DetourTransactionBegin() != NO_ERROR) return;
    if (DetourUpdateThread(GetCurrentThread()) != NO_ERROR ||
        DetourAttach(reinterpret_cast<PVOID*>(&original), reinterpret_cast<PVOID>(label)) != NO_ERROR) {
        DetourTransactionAbort();
        return;
    }
    record("cameo-init", unsigned(DetourTransactionCommit()), 62, 10);
}
}
