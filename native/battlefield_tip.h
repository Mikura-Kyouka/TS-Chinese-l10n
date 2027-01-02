#pragma once
#include "renderer.h"
#include <cstring>

namespace battlefield_tip {
struct Rect { int x, y, w, h; };
struct Tip { Rect box; char text[256]; };
// Match the native frame placement. A straddling box has no single drawing surface.
enum class Target { none, tactical, sidebar };
inline Target locate(Rect& box, bool right, int edge, bool sidebarActive) {
    if (right) {
        if (box.x + box.w <= edge) return Target::tactical;
        if (!sidebarActive || box.x <= edge) return Target::none;
        box.x -= edge;
        return Target::sidebar;
    }
    if (box.x >= edge) {
        box.x -= edge;
        return Target::tactical;
    }
    return sidebarActive && box.x + box.w < edge ? Target::sidebar : Target::none;
}

// EA 2.03 uses two sidebar columns, with the visible row in the low byte.
inline bool sidebar(unsigned id) {
    return id >= 1000 && id < 1000 + 2*256;
}

struct Label {
    unsigned w = 0, h = 0;
    unsigned char pixels[128 * 32];

    bool power(const char* text) {
        if (std::strncmp(text, "Power = ", 8)) return false;
        const char* values[2];
        unsigned lengths[2];
        const char* cursor = text + 8;
        for (unsigned i = 0; i < 2; ++i) {
            if (i) {
                if (std::strncmp(cursor, "\rDrain = ", 9)) return false;
                cursor += 9;
            }
            values[i] = cursor;
            if (*cursor == '-') ++cursor;
            auto digits = std::strspn(cursor, "0123456789");
            if (!digits || digits > 10) return false;
            cursor += digits;
            lengths[i] = unsigned(cursor - values[i]);
        }
        if (*cursor) return false;
        unsigned char labels[48*32], strip[66*12];
        unsigned width, height;
        if (!ts_render(nullptr, "HOVER/249", ~0u, labels, sizeof(labels), &width, &height) ||
            width != 48 || height != 32 ||
            !ts_render(nullptr, "HOVER/DIGITS", ~0u, strip, sizeof(strip), &width, &height) ||
            width != 66 || height != 12) return false;
        w = 48 + 6 * (lengths[0] > lengths[1] ? lengths[0] : lengths[1]);
        h = 26;
        std::memset(pixels, 0, w*h);
        for (unsigned i = 0; i < 2; ++i) {
            for (unsigned y = 0; y < 12; ++y) {
                auto row = pixels + (14*i+y)*w;
                std::memcpy(row, labels + (20*i+y)*48, 48);
                for (unsigned j = 0; j < lengths[i]; ++j) {
                    char ch = values[i][j];
                    unsigned index = ch == '-' ? 10 : ch-'0';
                    std::memcpy(row + 48 + j*6, strip + y*66 + index*6, 6);
                }
            }
        }
        return true;
    }

    bool render(const char* map, unsigned id, const char* text) {
        if (!text || !*text || strnlen(text, 256) == 256)
            return false;
        if (id == 999) return power(text);
        if (sidebar(id)) {
            // Type 0x1f returns a bare rules name at 0x5f4e89. Never consume
            // a price, a partially matching name or an unrelated sidebar label.
            if (!map) return false;
            static constexpr struct { const char* name; const char* key; } powers[] = {
                {"Hunter Seeker", "UNIT/HUNTSEEKSPECIAL"},
                {"E.M. Pulse", "UNIT/EMPULSESPECIAL"},
                {"Firestorm Defense", "UNIT/FIRESTORMSPECIAL"},
                {"Ion Cannon", "UNIT/IONCANNONSPECIAL"},
                {"Multi-Missile", "UNIT/MULTISPECIAL"},
                {"Chemical Missile", "UNIT/CHEMICALSPECIAL"},
                {"Drop Pod", "UNIT/DROPPODSPECIAL"},
            };
            for (const auto& item : powers) {
                if (_stricmp(text, item.name)) continue;
                return ts_render(map, item.key, ~0u, pixels, sizeof(pixels), &w, &h)
                    && h == 12 && w && w <= 256;
            }
            return false;
        }
        if (id < 500 || id > 900) return false;
        // Use the final string after the game's visibility and alliance checks.
        // A generic enemy description must never resolve to a specific unit.
        const char* generic = !std::strcmp(text, "Enemy Soldier") ? "HOVER/50" :
                              !std::strcmp(text, "Enemy Unit") ? "HOVER/51" :
                              !std::strcmp(text, "Enemy Structure") ? "HOVER/52" :
                              !std::strcmp(text, "Unrevealed Terrain") ? "HOVER/130" : nullptr;
        if (!_strnicmp(text, "Tiberium ", 9)) {
            char ore[260] = "ORE/";
            const char* kind = text + 9;
            for (unsigned i = 0; kind[i]; ++i) {
                char c = kind[i];
                ore[i+4] = c >= 'a' && c <= 'z' ? char(c - 'a' + 'A') : c;
            }
            if (ts_render(nullptr, ore, ~0u, pixels, sizeof(pixels), &w, &h))
                return h == 12 && w && w <= 256;
        }
        if (!generic && !map) return false;
        char key[260] = "TIP/";
        std::memcpy(key + 4, text, std::strlen(text) + 1);
        return ts_render(generic ? nullptr : map, generic ? generic : key, ~0u,
                         pixels, sizeof(pixels), &w, &h) && h == 12 && w && w <= 256;
    }

    template<class Fill> void paint(Rect box, Fill fill) const {
        int left = box.x + (box.w - int(w)) / 2;
        int top = box.y + (box.h - int(h)) / 2;
        for (unsigned y = 0; y < h; ++y) {
            for (unsigned x = 0; x < w;) {
                if (!pixels[y*w+x]) { ++x; continue; }
                unsigned start = x++;
                while (x < w && pixels[y*w+x]) ++x;
                fill(Rect{left + int(start), top + int(y), int(x-start), 1});
            }
        }
    }
};
}
