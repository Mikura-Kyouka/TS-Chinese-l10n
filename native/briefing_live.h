#pragma once
#ifdef TS_CAMPAIGN
#include "dialog_pages.h"
#include "mission_start.h"
#include "drag_live.h"
#include "battlefield_tip_live.h"
#endif
#ifdef TS_SPEECH_PROBE
#include "speech_probe.h"
#endif
// English 2.03 MIX cache. Only the pixel banks of the two private tagged assets are mutable.
namespace briefing_live {
constexpr unsigned maps = 57;
struct Entry { char map[16]; unsigned index; };
struct Asset {
    DWORD id;
    unsigned original, bank, banks;
    const char* tag;
    const char* label;
};
constexpr Asset fonts[] = {
    {0xe6c623c0, 71960, 50976, 56, "TSZH-FULLFNT3-v1", "brief"},
    {0x474404d7, 14796, 16992, 57, "TSZH-GRAD6FNT-v1", "prompt"}
};
struct Mix { DWORD reserved, next, prev, name, flags, count, unknown, offset, index, data; };
struct Item { DWORD id, offset, length; };

static unsigned char* font(const Asset& asset) {
    const unsigned size = asset.original+asset.bank+16+maps*sizeof(Entry)+asset.banks*asset.bank;
    DWORD node = 0;
    if (!sample(0x806b30, node)) return nullptr;
    for (unsigned i = 0; i < 512 && node; ++i) {
        Mix mix{};
        if (!sample(node, mix) || !mix.next || !mix.prev) break;
        node = mix.next;
        if (!mix.data || !mix.index || !mix.count || mix.count > 64) continue;
        for (unsigned j = 0; j < mix.count; ++j) {
            Item item{};
            if (!sample(mix.index+j*sizeof(Item), item)) break;
            if (item.id != asset.id || item.length != size || item.offset > 16*1024*1024) continue;
            const DWORD base = mix.data+item.offset;
            char tag[16]{};
            if (base < mix.data || base >= 0x80000000-size ||
                !sample(base+asset.original+asset.bank, tag) || std::memcmp(tag, asset.tag, 16)) continue;
            auto p = reinterpret_cast<unsigned char*>(base);
            MEMORY_BASIC_INFORMATION region{};
            if (VirtualQuery(p, &region, sizeof(region)) && region.State == MEM_COMMIT &&
                region.Protect == PAGE_READWRITE &&
                base-DWORD(region.BaseAddress)+size <= region.RegionSize) return p;
        }
    }
    return nullptr;
}

static void select() {
    static DWORD next = 0;
    DWORD now = GetTickCount();
    if (next && LONG(now-next) < 0) return;
    next = now+100;
    DWORD scenario = 0;
    char map[16]{};
    if (!sample(0x7e2438, scenario) || !scenario || scenario > 0x7ffff000 ||
        !sample(scenario+0x800, map) || !std::memchr(map, 0, sizeof(map)) || !map[0]) return;
    static char last[16]{};
    static DWORD recheck = 0;
    bool unchanged = !std::strcmp(map, last);
    if (unchanged && LONG(now-recheck) < 0) return;
    recheck = now+2000;
    unsigned ready = 0;
    for (const auto& asset : fonts) {
        auto p = font(asset);
        if (!p) continue;
        const auto directory = p+asset.original+asset.bank+16;
        for (unsigned i = 0; i < maps; ++i) {
            Entry entry{};
            std::memcpy(&entry, directory+i*sizeof(entry), sizeof(entry));
            if (entry.index >= asset.banks || _strnicmp(entry.map, map, sizeof(map))) continue;
            const auto block = directory+maps*sizeof(entry)+entry.index*asset.bank;
            if (!unchanged || std::memcmp(p+asset.original, block, asset.bank)) {
                std::memcpy(p+asset.original, block, asset.bank);
                char label[32]{};
                std::snprintf(label, sizeof(label), "%s-%s", asset.label, map);
                record(label, entry.index, 12, 12);
            }
            ++ready;
            break;
        }
    }
    if (ready) std::memcpy(last, map, sizeof(last));
}
}

extern "C" void ts_briefing_tick() noexcept {
    try {
        static const bool supportedGame = englishGame();
#ifdef TS_CAMPAIGN
        if (supportedGame) cameo_live::install();
        if (supportedGame && ts_files::mounted) {
            mission_start::prepare();
            drag_live::prepare();
            battlefield_tip::install();
            score_live::install();
            cameo_live::installStatus();
            dialog_pages::install();
#ifdef TS_SPEECH_PROBE
            if (ts_files::rootLayout) speech_probe::tick();
#endif
        }
#endif
        if (supportedGame) briefing_live::select();
    } catch (...) {}
}
