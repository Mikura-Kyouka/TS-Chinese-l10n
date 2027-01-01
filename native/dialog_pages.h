#pragma once
#include "detours/detours.h"

// Private EA 2.03 preview. Let the game measure, wrap and tint the new page.
namespace dialog_pages {
struct Row { const char *font, *alpha, *ink, *original, *translated; };
static constexpr Row rows[] = {
#include "dialog_pages.inc"
};
using Draw = DWORD (__fastcall*)(DWORD, const char*, DWORD, const char*, DWORD, DWORD, DWORD);
static Draw original = reinterpret_cast<Draw>(0x59e100);

static bool sheet(const char* name, int alpha) {
    using Find = void* (__thiscall*)(void*, const char*, void*);
    using Load = void (__thiscall*)(void*, const char*, int, int);
    auto cache = reinterpret_cast<void*>(0x809360);
    auto find = reinterpret_cast<Find>(0x5fe100);
    if (find(cache, name, nullptr)) return true;
    // Same cache, pixel format and palette arguments as 0x59cd83 and 0x5fe0e0.
    reinterpret_cast<Load>(0x5fdcc0)(cache, name, 1, alpha);
    return find(cache, name, nullptr) != nullptr;
}

static DWORD __fastcall draw(DWORD surface, const char* text, DWORD rect, const char* font,
                             DWORD color, DWORD style, DWORD spacing) {
    if (text && font && !_stricmp(font, "dlgsys")) {
        for (const auto& row : rows) {
            if (std::strcmp(text, row.original)) continue;
            static unsigned logged = 0;
            const bool ready = sheet(row.ink, 0) && sheet(row.alpha, 1);
            if (logged < 20)
                record(ready ? "dialog-page" : "dialog-missing", logged++,
                       int(&row-rows), int(std::strlen(row.translated)));
            if (ready)
                return original(surface, row.translated, rect, row.font, color, style, spacing);
            break;
        }
    }
    return original(surface, text, rect, font, color, style, spacing);
}

static void install() {
    static bool attempted = false;
    if (attempted) return;
    attempted = true;
    if (DetourTransactionBegin() != NO_ERROR) return;
    if (DetourUpdateThread(GetCurrentThread()) != NO_ERROR ||
        DetourAttach(reinterpret_cast<PVOID*>(&original), reinterpret_cast<PVOID>(draw)) != NO_ERROR) {
        DetourTransactionAbort();
        return;
    }
    record("dialog-page-init", unsigned(DetourTransactionCommit()), 0, 0);
}
}
