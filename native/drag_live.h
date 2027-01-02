#pragma once
#include "drag_clock.h"
#include <intrin.h>

namespace drag_live {
using Poll = int (__thiscall*)(void*, void*, void*, void*);
using Drag = int (__thiscall*)(void*, POINT*);
using Move = bool (__thiscall*)(void*, int, int*, int);
static auto poll = reinterpret_cast<Poll>(0x4b9470);
static auto drag = reinterpret_cast<Drag>(0x5e9660);
static auto moveView = reinterpret_cast<Move>(0x476a60);
static DragClock timing;
static LARGE_INTEGER frequency;
static bool active, previous;

// Only the two committed axis moves of the native right-drag handler.
// Leave direction probes, edge scrolling and other camera moves alone.
static bool __fastcall timedMove(void* self, void*, int dir, int* distance, int commit) {
    unsigned site = reinterpret_cast<unsigned>(_ReturnAddress());
    if (active && commit && (site == 0x5e9969 || site == 0x5e9991)) {
        int amount = timing.step(site == 0x5e9991, dir, *distance, frequency.QuadPart);
        return !amount || moveView(self, dir, &amount, commit);
    }
    return moveView(self, dir, distance, commit);
}

static bool continuous;
static int __fastcall timedDrag(void* self, void*, POINT* pos) {
    LARGE_INTEGER now{};
    active = *reinterpret_cast<const int*>(0x7e4728) == 0 && QueryPerformanceCounter(&now);
    if (active) timing.begin(now.QuadPart, frequency.QuadPart, continuous);
    previous = active;
    int result = drag(self, pos);
    active = false;
    return result;
}

static int __fastcall input(void* self, void*, void* a, void* b, void* c) {
    // A poll without a drag breaks the gesture even on a quick release.
    continuous = previous;
    previous = false;
    return poll(self, a, b, c);
}

static bool install() {
    char path[MAX_PATH], value[16];
    if (!ts_files::join(path, "TS-Chinese\\settings.ini")) return false;
    GetPrivateProfileStringA("Scrolling", "RealTimeDrag", "yes", value, sizeof(value), path);
    if (_stricmp(value, "yes") || !QueryPerformanceFrequency(&frequency)) return false;
    if (DetourTransactionBegin() != NO_ERROR) return false;
    if (DetourUpdateThread(GetCurrentThread()) ||
        DetourAttach(reinterpret_cast<PVOID*>(&moveView), reinterpret_cast<PVOID>(timedMove)) ||
        DetourAttach(reinterpret_cast<PVOID*>(&poll), reinterpret_cast<PVOID>(input)) ||
        DetourAttach(reinterpret_cast<PVOID*>(&drag), reinterpret_cast<PVOID>(timedDrag))) {
        DetourTransactionAbort();
        return false;
    }
    return DetourTransactionCommit() == NO_ERROR;
}

static void prepare() {
    static const bool installed = install();
    (void)installed;
}
}
