#pragma once
#include "renderer.h"
#include <cstring>

namespace battlefield_tip {
struct Rect { int x, y, w, h; };
struct Tip { Rect box; char text[256]; };
struct Label {
    unsigned w = 0, h = 0;
    unsigned char pixels[256 * 12];

    bool render(const char* map, unsigned id, const char* text) {
        if (id < 500 || id > 900 || !text || !*text || strnlen(text, 256) == 256)
            return false;
        // Use the final string after the game's visibility and alliance checks.
        // A generic enemy description must never resolve to a specific unit.
        const char* generic = !std::strcmp(text, "Enemy Soldier") ? "HOVER/50" :
                              !std::strcmp(text, "Enemy Unit") ? "HOVER/51" :
                              !std::strcmp(text, "Enemy Structure") ? "HOVER/52" : nullptr;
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
