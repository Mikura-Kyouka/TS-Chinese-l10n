#pragma once
#include <intrin.h>
#include "mission_request.h"

// A one-shot request. Leave the campaign table and the scenario's next-map logic intact.
namespace mission_start {
static Request request;
using Run = int (__thiscall*)(void*);
using Start = bool (__fastcall*)(const char*, bool, int);
using Play = void (__fastcall*)(const char*, int, DWORD, DWORD, DWORD);
static auto play = reinterpret_cast<Play>(0x563670);
static auto run = reinterpret_cast<Run>(0x4b7780);
static auto start = reinterpret_cast<Start>(0x5db170);
static void* picker = reinterpret_cast<void*>(0x4e20c3);
static void* accepted = reinterpret_cast<void*>(0x4e2189);

static void __fastcall movie(const char* name, int id, DWORD a, DWORD b, DWORD c) {
    DWORD caller = reinterpret_cast<DWORD>(_ReturnAddress());
    if (request.skipMovie(caller)) {
        record("mission-skip", caller, request.expansion, 0);
        return;
    }
    const char* clip = request.opening(caller, name);
    if (clip != name) record(clip ? clip : "mission-action", caller, request.index, 0);
    if (clip) play(clip, id, a, b, c);
}

static int __fastcall menu(void* self, void*) {
    if ((request.stage == Stage::version || request.stage == Stage::menu ||
         request.stage == Stage::playing) &&
        _ReturnAddress() == reinterpret_cast<void*>(0x58028a)) {
        // 5801B0 still constructs and frees its menu. Its caller is above six saved words.
        DWORD caller = 0;
        if (sample(reinterpret_cast<DWORD>(_AddressOfReturnAddress()) + 28, caller)) {
            int result = request.choose(caller);
            record("mission-menu", caller, result, request.level);
            if (result >= 0) return result;
        }
    }
    return run(self);
}

static int __cdecl selectCampaign() {
    if (request.stage != Stage::campaign) return -1;
    DWORD count = 0, table = 0;
    if (!sample(0x7e2240, count) || count > 4 || !sample(0x7e2234, table)) {
        request.stage = Stage::idle;
        return -1;
    }
    for (DWORD i = 0; i < count; ++i) {
        DWORD entry = 0, addon = 0;
        char first[16]{};
        if (!sample(table + 4*i, entry) || !sample(entry + 0x64, first) ||
            !sample(entry + 0x2e8, addon) ||
            !std::memchr(first, 0, sizeof(first)) ||
            !request.match(first, addon, static_cast<int>(i))) continue;
        *reinterpret_cast<int*>(0x7e4724) = request.level;
        record("mission-campaign", i, request.expansion, request.level);
        return request.index;
    }
    request.stage = Stage::idle;
    record("mission-no-campaign", count, 0, 0);
    return -1;
}

// At 4E20C3 the game has already initialized the dialog result. Resume at the
// normal acceptance branch with its array index in EAX, or run the real picker.
__declspec(naked) static void pick() {
    __asm {
        pushfd
        pushad
        call selectCampaign
        test eax, eax
        js fallback
        mov [esp + 28], eax
        popad
        popfd
        jmp dword ptr [accepted]
    fallback:
        popad
        popfd
        jmp dword ptr [picker]
    }
}

static void initializeRegion() {
    // MAPSEL indexes the faction's ordered section list, not the mission number.
    // The normal restart path restores the stage from the campaign snapshot.
    if (request.expansion || request.region <= 0) return;
    DWORD current = 0;
    char filename[16]{};
    WORD stage = 0, saved = 0;
    if (!sample(0x7e2438, current) || !current || current > 0x7fffd000 ||
        !sample(current + 0x800, filename) || !std::memchr(filename, 0, sizeof(filename)) ||
        _stricmp(filename, request.map) || !sample(current + 0x1e48, stage) ||
        !sample(0x7a2ed0 + 0x40, saved)) {
        record("mission-region-mismatch", unsigned(request.region), 0, 0);
        return;
    }
    *reinterpret_cast<WORD*>(current + 0x1e48) = static_cast<WORD>(request.region);
    *reinterpret_cast<WORD*>(0x7a2ed0 + 0x40) = static_cast<WORD>(request.region);
    record("mission-region", unsigned(request.region), stage, saved);
}

static bool __fastcall scenario(const char* map, bool intro, int index) {
    const bool selected = request.consume(reinterpret_cast<DWORD>(_ReturnAddress()), map, index);
    if (selected) {
        map = request.map;
        record(map, unsigned(index), request.level, intro);
    }
    bool loaded = start(map, intro, index);
    if (selected && loaded) initializeRegion();
    if (selected) request.stage = loaded ? Stage::playing : Stage::idle;
    return loaded;
}

static bool install() {
    char value[32]{};
    DWORD n = GetEnvironmentVariableA("TS_CHINESE_MISSION", value, sizeof(value));
    if (!n || n >= sizeof(value) || !request.parse(value)) return false;
    if (DetourTransactionBegin() != NO_ERROR) return false;
    if (DetourUpdateThread(GetCurrentThread()) ||
        DetourAttach(reinterpret_cast<PVOID*>(&play), reinterpret_cast<PVOID>(movie)) ||
        DetourAttach(reinterpret_cast<PVOID*>(&run), reinterpret_cast<PVOID>(menu)) ||
        DetourAttach(&picker, reinterpret_cast<PVOID>(pick)) ||
        DetourAttach(reinterpret_cast<PVOID*>(&start), reinterpret_cast<PVOID>(scenario))) {
        DetourTransactionAbort();
        return false;
    }
    return DetourTransactionCommit() == NO_ERROR;
}

static void prepare() noexcept {
    if (!ts_files::mounted) return;
    try {
        static const bool active = GetEnvironmentVariableA("TS_CHINESE_MISSION", nullptr, 0) &&
                                   englishGame() && install();
        (void)active;
    } catch (...) {}
}
}
