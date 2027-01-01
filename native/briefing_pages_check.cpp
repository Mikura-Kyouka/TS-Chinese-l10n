// Exercise the preview selector without running the game or its draw method.
#include <windows.h>
#include <intrin.h>
#include <cassert>
#include <cstdio>
#include <cstring>
#include <string>

static unsigned selects, reveals, redraws, misses;
static void record(const char* label, unsigned, int, int) {
    if (!std::strcmp(label, "wide-select")) ++selects;
    if (!std::strcmp(label, "wide-reveal")) ++reveals;
    if (!std::strcmp(label, "wide-redraw")) ++redraws;
    if (!std::strcmp(label, "wide-miss")) ++misses;
}

static unsigned char source[71960+50976+16]{};
template<class T> static bool sample(DWORD address, T& result) {
    const DWORD methods[] = {0, 0, 0, 0, 0x5724D0};
    if (address == 0x6D4B14 && sizeof(result) == sizeof(methods))
        std::memcpy(&result, methods, sizeof(result));
    else if (address == DWORD(source+71960+50976) && sizeof(result) == 16)
        std::memcpy(&result, source+71960+50976, sizeof(result));
    else return false;
    return true;
}

#define TS_WIDE_PREVIEW
#include "map_hover.h"

int main() {
    using namespace map_hover;
    using namespace map_hover::wide;
    Face native{};
    native.table = 0x6D4B14;
    native.shp = source;
    Face* face = &native;
    const std::string text(reinterpret_cast<const char*>(expected), sizeof(expected));
    wide::select(text.c_str(), face);
    assert(face == &native); // Untagged font.
    std::memcpy(source+71960+50976, "TSZH-FULLFNT3-v1", 16);
    unsigned checks = 0;
    for (unsigned pass=0; pass<3; ++pass) {
        // Reopen with an inserted space and @ instead of line feeds.
        std::string actual = text;
        if (pass == 1) {
            for (auto& c : actual) if (c == '\n') c = '@';
            actual.insert(1, 1, ' ');
        }
        native.palette[0] = pass+1;
        wide::select(actual.c_str(), face);
        assert(face != &native && length == actual.size());
        for (unsigned end=0; end<length; ++end) {
            for (unsigned pos=0; pos<=end; ++pos) {
                const unsigned code = static_cast<unsigned char>(actual[pos]);
                if (code <= 32 || code == '@') continue;
                const unsigned ref = pos - (pass == 1 && pos > 0 ? 1u : 0u);
                Face* out = pos == end ? pick(0x56D0DD, pos+1, ~0u, code)
                                      : pick(0x56D324, ~0u, pos, code);
                assert(out == &fonts[indices[ref]].face && out->palette[0] == pass+1);
                ++checks;
            }
        }
        assert(reveals == (pass+1)*_countof(ink) && redraws == reveals);
        assert(!missed);
        for (unsigned n=0; n<_countof(ink); ++n)
            assert(!std::memcmp(fonts[n].face.shp+71960, ink[n], sizeof(ink[n])));
        face = &native;
        wide::select("Next ordinary briefing", face);
        assert(face == &native && native.shp == source);
    }
    assert(selects == 3 && !misses);
    pick(0x56D324, 0, length, 0);
    assert(missed && misses == 1);
    std::printf("%u x86 reveal and redraw selections verified across three openings\n", checks);
}
