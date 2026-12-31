#pragma once
#include <intrin.h>
#include "map_hover.h"

// Private root preview only. The small score font uses the non-owning cache
// path. Its private copy outlives the score objects, including delayed labels.
namespace score_live {
struct Label { DWORD caller, id; unsigned char bytes[32]; };
#include "score.inc"
constexpr unsigned prefix = 71960, bank = 50976;
static_assert(sizeof(pixels) <= bank);
alignas(16) static unsigned char page[prefix+bank];
static bool ready = false;

static const char* lookup(DWORD caller, DWORD id) {
    if (ready)
        for (const auto& label : labels)
            if (caller == label.caller && id == label.id)
                return reinterpret_cast<const char*>(label.bytes);
    return nullptr;
}

static bool prepare(const unsigned char* source) {
    ready = false;
    constexpr char tag[] = "TSZH-FULLFNT3-v1";
    char signature[16]{};
    if (!source || !sample(DWORD(source)+prefix+bank, signature) ||
        std::memcmp(signature, tag, sizeof(signature)) ||
        !ReadProcessMemory(GetCurrentProcess(), source, page, prefix, nullptr)) return false;
    std::memcpy(page+prefix, pixels, sizeof(pixels));
    ready = true;
    return true;
}

using Cached = const unsigned char* (__fastcall*)(const char*);
using Resource = const char* (__fastcall*)(DWORD);
static auto cached = reinterpret_cast<Cached>(0x559DE0);
static auto resource = reinterpret_cast<Resource>(0x472350);

static const unsigned char* __fastcall font(const char* name) {
    auto source = cached(name);
    if (DWORD(_ReturnAddress()) != 0x5E6E10) return source;
    bool valid = prepare(source);
    record("score-font", valid, 12, 12);
    return valid ? page : source;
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
        DetourAttach(reinterpret_cast<PVOID*>(&cached), reinterpret_cast<PVOID>(font)) != NO_ERROR ||
        DetourAttach(reinterpret_cast<PVOID*>(&resource), reinterpret_cast<PVOID>(text)) != NO_ERROR) {
        DetourTransactionAbort();
        return;
    }
    record("score-init", unsigned(DetourTransactionCommit()), 12, 12);
}
}
