#pragma once
#include <intrin.h>
#include "map_hover.h"

// The small score font uses the non-owning cache
// path. Its private copy outlives the score objects, including delayed labels.
namespace score_live {
struct Label { DWORD caller, id; unsigned char bytes[32]; };
#include "score.inc"
constexpr unsigned prefix = 71960, bank = 50976;
namespace campaign {
static_assert(sizeof(pixels) <= bank);
alignas(16) static unsigned char page[prefix+bank];
static bool ready = false;
}
namespace multi {
static_assert(sizeof(pixels) <= bank);
alignas(16) static unsigned char page[prefix+bank];
static bool ready = false;
}

static const char* lookup(DWORD caller, DWORD id) {
    if (campaign::ready)
        for (const auto& label : campaign::labels)
            if (caller == label.caller && id == label.id)
                return reinterpret_cast<const char*>(label.bytes);
    if (multi::ready)
        for (const auto& label : multi::labels)
            if (caller == label.caller && id == label.id)
                return reinterpret_cast<const char*>(label.bytes);
    return nullptr;
}

template<size_t N>
static bool prepare(const unsigned char* source, unsigned char* page, const unsigned char (&pixels)[N]) {
    constexpr char tag[] = "TSZH-FULLFNT3-v1";
    char signature[16]{};
    if (!source || !sample(DWORD(source)+prefix+bank, signature) ||
        std::memcmp(signature, tag, sizeof(signature)) ||
        !ReadProcessMemory(GetCurrentProcess(), source, page, prefix, nullptr)) return false;
    std::memcpy(page+prefix, pixels, sizeof(pixels));
    return true;
}

using Cached = const unsigned char* (__fastcall*)(const char*);
using Resource = const char* (__fastcall*)(DWORD);
static auto cached = reinterpret_cast<Cached>(0x559DE0);
static auto resource = reinterpret_cast<Resource>(0x472350);

static const unsigned char* __fastcall font(const char* name) {
    auto source = cached(name);
    if (DWORD(_ReturnAddress()) != 0x5E6E10) return source;
    campaign::ready = prepare(source, campaign::page, campaign::pixels);
    record("score-font", campaign::ready, 12, 12);
    return campaign::ready ? campaign::page : source;
}

// MultiScore constructs its own MSFont. Only replace a borrowed, tagged SHP.
// Other callers include the briefing and region animations.
using Construct = map_hover::Face* (__thiscall*)(map_hover::Face*, int);
static auto construct = reinterpret_cast<Construct>(0x571E50);
static map_hover::Face* __fastcall scoreFace(map_hover::Face* self, void*, int mode) {
    const bool selected = DWORD(_ReturnAddress()) == 0x5685AE;
    auto face = construct(self, mode);
    if (!selected) return face;
    multi::ready = face && face == self && face->table == 0x6D4B14 &&
                   !(face->palette[1] & 0xff) &&
                   prepare(face->shp, multi::page, multi::pixels);
    if (multi::ready) face->shp = multi::page;
    record("multi-score-font", multi::ready, 12, 12);
    return face;
}

static const char* __fastcall text(DWORD id) {
    auto value = lookup(DWORD(_ReturnAddress()), id);
    if (!value) return resource(id);
    record("score-label", id, 12, 12);
    return value;
}

static void install() {
    static bool attempted = false;
    if (attempted) return;
    attempted = true;
    if (DetourTransactionBegin() != NO_ERROR) return;
    if (DetourUpdateThread(GetCurrentThread()) != NO_ERROR ||
        DetourAttach(reinterpret_cast<PVOID*>(&map_hover::original),
                     reinterpret_cast<PVOID>(map_hover::create)) != NO_ERROR ||
        DetourAttach(reinterpret_cast<PVOID*>(&construct), reinterpret_cast<PVOID>(scoreFace)) != NO_ERROR ||
        DetourAttach(reinterpret_cast<PVOID*>(&cached), reinterpret_cast<PVOID>(font)) != NO_ERROR ||
        DetourAttach(reinterpret_cast<PVOID*>(&resource), reinterpret_cast<PVOID>(text)) != NO_ERROR) {
        DetourTransactionAbort();
        return;
    }
    record("score-init", unsigned(DetourTransactionCommit()), 12, 12);
}
}
