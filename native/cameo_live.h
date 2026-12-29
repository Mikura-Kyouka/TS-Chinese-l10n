#pragma once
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
