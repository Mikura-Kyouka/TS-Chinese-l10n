#pragma once
// English 2.03 MIX cache. Only the private tagged FULLFNT3 pixel bank is mutable.
namespace briefing_live {
constexpr unsigned original = 71960, bank = 50976, maps = 57, banks = 56;
struct Entry { char map[16]; unsigned index; };
constexpr unsigned size = original+bank+16+maps*sizeof(Entry)+banks*bank;
struct Mix { DWORD reserved, next, prev, name, flags, count, unknown, offset, index, data; };
struct Item { DWORD id, offset, length; };

static unsigned char* font() {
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
            if (item.id != 0xe6c623c0 || item.length != size || item.offset > 16*1024*1024) continue;
            const DWORD base = mix.data+item.offset;
            char tag[16]{};
            if (base < mix.data || base >= 0x80000000-size ||
                !sample(base+original+bank, tag) || std::memcmp(tag, "TSZH-FULLFNT3-v1", 16)) continue;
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
    auto p = font();
    if (!p) {
        static bool logged = false;
        if (!logged) { record("font-pending", 0, 0, 0); logged = true; }
        return;
    }
    const auto directory = p+original+bank+16;
    for (unsigned i = 0; i < maps; ++i) {
        Entry entry{};
        std::memcpy(&entry, directory+i*sizeof(entry), sizeof(entry));
        if (entry.index >= banks || _strnicmp(entry.map, map, sizeof(map))) continue;
        const auto block = directory+maps*sizeof(entry)+entry.index*bank;
        if (unchanged && !std::memcmp(p+original, block, bank)) return;
        std::memcpy(p+original, block, bank);
        std::memcpy(last, map, sizeof(last));
        record(map, entry.index, 12, 12);
        return;
    }
}
}

extern "C" void ts_briefing_tick() noexcept {
    try {
        static const bool supportedGame = englishGame();
        if (supportedGame) briefing_live::select();
    } catch (...) {}
}
