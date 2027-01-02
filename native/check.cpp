#include "renderer.h"
#include "subtitles.h"
#include <iterator>
#ifdef NDEBUG
#error The verification program requires active assertions.
#endif
#include <cassert>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>

static_assert(sizeof(void*) == 4, "Use the x86 toolchain");
using Mask = std::vector<unsigned char>;

static Mask render(const char* map, const char* key, unsigned reveal = ~0u) {
    unsigned w, h;
    if (!ts_render(map, key, reveal, nullptr, 0, &w, &h)) return {};
    Mask pixels(w*h, 123);
    assert(!ts_render(map, key, reveal, pixels.data(), w*h-1, &w, &h));
    assert(pixels.front() == 123);
    assert(ts_render(map, key, reveal, pixels.data(), w*h, &w, &h));
    return pixels;
}

int main() {
    std::ifstream input("reference.bin", std::ios::binary);
    std::string key;
    unsigned count = 0;
    while (std::getline(input, key, '\0')) {
        unsigned w, h, actual_w, actual_h;
        assert(input.read(reinterpret_cast<char*>(&w), 4));
        assert(input.read(reinterpret_cast<char*>(&h), 4));
        assert(ts_render(nullptr, key.c_str(), ~0u, nullptr, 0, &actual_w, &actual_h));
        assert(w == actual_w && h == actual_h);
        Mask expected(w*h);
        assert(input.read(reinterpret_cast<char*>(expected.data()), w*h));
        assert(expected == render(nullptr, key.c_str()));
        ++count;
    }
    assert(count == 865 + std::size(cues));
    assert(!caption_at(0, 0));
    for (const auto& cue : cues) {
        assert(caption_at(cue.frames, cue.start) == &cue);
        assert(caption_at(cue.frames, cue.stop-1) == &cue);
        assert(caption_at(cue.frames, cue.stop) != &cue);
        assert(!render(nullptr, cue.key).empty());
    }
    assert(render("NOD3A", "UNIT/SLAV") == render(nullptr, "NOD3A/UNIT/SLAV"));
    assert(render("FSGDI05", "UNIT/SLAV") != render("NOD3A", "UNIT/SLAV"));
    assert(render("GDI1A", "UNIT/SLAV") == render(nullptr, "UNIT/SLAV"));
    assert(render("FSNOD01", "UNIT/CA0016") == render(nullptr, "FS/UNIT/CA0016"));
    assert(render("UNKNOWN", "BRIEF").empty());
    assert(render("UNKNOWN", "UNIT/SLAV").empty());
    assert(render("GDI5B", "BRIEF") == render("GDI5C", "BRIEF"));
    assert(render("GDI5B", "TITLE") == render(nullptr, "GDI5B/TITLE"));
    assert(render("GDI5C", "TITLE") == render(nullptr, "GDI5C/TITLE"));
    assert(render("GDI1A", "MSG/258").empty());
    assert(render("GDI1A", "MSG/20") == render(nullptr, "MSG/20"));
    auto blank = render("FSNOD03", "BRIEF", 0);
    assert(!blank.empty() && blank == Mask(blank.size()));
    assert(render("FSNOD03", "BRIEF", 1) != blank);
    std::cout << count << " masks verified in x86 DLL\n";
}
