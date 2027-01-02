#define TS_BUILD
#include "renderer.h"
#include <algorithm>
#include <cstdio>
#include <cstring>
#include <iterator>
#include <fstream>
#include <map>
#include <string>

struct Glyph { unsigned short width, rows[12]; };
struct Entry { const char* key; unsigned offset, length, width, height; };
#include "catalog.inc"

using Names = std::map<std::pair<std::string, std::string>, std::string>;

static Names readNames() {
    std::ifstream input("ts-names.tsv", std::ios::binary | std::ios::ate);
    if (!input || input.tellg() > 2*1024*1024) return {};
    input.seekg(0);
    Names names;
    std::string line;
    while (std::getline(input, line)) {
        auto first = line.find('\t'), last = line.rfind('\t');
        if (first >= last || last-first < 2 || line.compare(last+1, 5, "UNIT/") ||
            line.size() > 512 || line.find('\0') != std::string::npos) return {};
        auto pair = std::make_pair(line.substr(0, first), line.substr(first+1, last-first-1));
        if (!names.emplace(pair, line.substr(last+1)).second) return {};
    }
    return names;
}

static const char* unitKey(const char* map, const char* name) {
    static const Names names = readNames();
    auto row = names.find({map, name});
    return row == names.end() ? nullptr : row->second.c_str();
}

static const Entry* lookup(const char* key) {
    auto item = std::lower_bound(std::begin(entries), std::end(entries), key,
        [](const Entry& e, const char* k) { return std::strcmp(e.key, k) < 0; });
    return item != std::end(entries) && !std::strcmp(item->key, key) ? item : nullptr;
}

static const Entry* resolve(const char* map, const char* key) {
    if (!map) return lookup(key);
    char path[128];
    auto scoped = [&](const char* name) -> const Entry* {
        int size = std::snprintf(path, sizeof(path), "%s/%s", map, name);
        return size > 0 && size < int(sizeof(path)) ? lookup(path) : nullptr;
    };
    if (std::strcmp(map, "SKIRMISH") && std::strcmp(map, "FS_SKIRMISH") && !scoped("TITLE"))
        return nullptr;
    if (auto entry = scoped(key)) return entry;
    if (!std::strncmp(key, "UNIT/", 5)) {
        if (!std::strncmp(map, "FS", 2)) {
            map = "FS";
            if (auto entry = scoped(key)) return entry;
        }
        return lookup(key);
    }
    return !std::strncmp(key, "MSG/", 4) ? lookup(key) : nullptr;
}

// Both rule sets are indexed before any campaign overrides. Shared English
// names must agree in translation. Expansion-only names fall through to FS.
static const Entry* unitEntry(const char* map, const char* name) {
    auto key = unitKey(map, name);
    if (!key && !std::strcmp(map, "SKIRMISH")) {
        map = "FS_SKIRMISH";
        key = unitKey(map, name);
    }
    return key ? resolve(map, key) : nullptr;
}

static void paint(const Glyph& g, unsigned char* mask, unsigned stride, unsigned char ink) {
    for (unsigned j = 0; j < 12; ++j)
        for (unsigned k = 0; k < g.width; ++k)
            if (g.rows[j] & (1u << k)) mask[j*stride+k] = ink;
}

struct Cameo { const char* key; unsigned long long rows[10]; };
static constexpr Cameo cameos[] = {
#include "cameos.inc"
};

bool ts_cameo(const char* map, const char* name, unsigned char* mask, unsigned capacity) {
    if (!map || !name || !mask || capacity < 62*10) return false;
    auto e = unitEntry(map, name);
    if (!e) return false;
    auto item = std::lower_bound(std::begin(cameos), std::end(cameos), e->key,
        [](const Cameo& a, const char* k) { return std::strcmp(a.key, k) < 0; });
    if (item == std::end(cameos) || std::strcmp(item->key, e->key)) return false;
    for (unsigned y = 0; y < 10; ++y)
        for (unsigned x = 0; x < 62; ++x)
            mask[y*62+x] = item->rows[y] & (1ULL << x) ? 255 : 0;
    return true;
}

bool ts_briefing(const char* map, unsigned position, unsigned char* mask,
                 unsigned capacity, unsigned* width, unsigned* height, unsigned* length) {
    if (!map || !width || !height || !length) return false;
    auto entry = resolve(map, "BRIEF");
    if (!entry) return false;
    *width = entry->width;
    *height = entry->height;
    *length = entry->length;
    if (!mask) return true;
    const unsigned size = entry->width * entry->height;
    if (capacity < size) return false;
    std::memset(mask, 0, size);
    unsigned x = 0, y = 0;
    for (unsigned i = 0; i < entry->length && i <= position; ++i) {
        auto id = text[entry->offset + i];
        if (!id) { x = 0; y += 20; continue; }
        auto& g = glyphs[id];
        auto phase = static_cast<unsigned char>(1 + std::min(2u, position-i));
        paint(g, mask + y*entry->width + x, entry->width, phase);
        x += g.width;
    }
    return true;
}

bool ts_render(const char* map, const char* key, unsigned reveal,
               unsigned char* mask, unsigned capacity, unsigned* width, unsigned* height) {
    if (!key || !width || !height) return false;
    auto entry = map && !std::strncmp(key, "TIP/", 4) ? unitEntry(map, key + 4) : resolve(map, key);
    if (!entry) return false;
    *width = entry->width;
    *height = entry->height;
    if (!mask) return true;
    unsigned size = entry->width * entry->height;
    if (capacity < size) return false;
    std::memset(mask, 0, size);
    auto left = [&](unsigned start) {
        if (std::strncmp(entry->key, "SUB/", 4)) return 0u;
        unsigned width = 0;
        for (unsigned j = start; j < entry->length; ++j) {
            unsigned id = text[entry->offset + j];
            if (!id) break;
            width += glyphs[id].width;
        }
        return (entry->width - width) / 2;
    };
    unsigned x = left(0), y = 0;
    for (unsigned i = 0; i < entry->length; ++i) {
        auto id = text[entry->offset + i];
        if (!id) { x = left(i+1); y += 20; continue; }
        if (!reveal) break;
        --reveal;
        auto& g = glyphs[id];
        paint(g, mask + y*entry->width + x, entry->width, 255);
        x += g.width;
    }
    return true;
}
