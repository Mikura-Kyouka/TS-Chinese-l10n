// Included inside map_hover for the disposable GDI1A test only.
namespace wide {
#include "wide.inc"
static_assert(sizeof(expected) == sizeof(indices));
static Page fonts[_countof(ink)];
static DWORD methods[5];
static unsigned char slots[512], banks[512];
static unsigned length;
static bool reported[2][_countof(ink)];
static bool missed;

static Face* __stdcall pick(DWORD caller, unsigned reveal, unsigned repaint, unsigned code) {
    const bool current = caller == 0x56D0DD;
    const unsigned index = current ? reveal-1 : repaint;
    if ((!current && caller != 0x56D324) || index >= length || slots[index] != (code & 255)) {
        if (!missed) record("wide-miss", caller, index, code & 255);
        missed = true;
        return &fonts[0].face;
    }
    const unsigned bank = banks[index];
    if (!reported[current][bank]) {
        reported[current][bank] = true;
        record(current ? "wide-reveal" : "wide-redraw", bank, index, slots[index]);
    }
    return &fonts[bank].face;
}

// MSFont::Draw receives a byte and no string pointer. Preserve all six
// original stack arguments and dispatch using the two EA animation cursors.
__declspec(naked) static void draw() {
    __asm {
        mov eax, [esp]
        push dword ptr [esp+8]
        push ebp
        push edi
        push eax
        call pick
        mov ecx, eax
        mov eax, 05724D0h
        jmp eax
    }
}

static void select(const char* text, Face*& face) {
    if (!text || !face || face->table != 0x6D4B14 || !face->shp) return;
    unsigned char next[512]{};
    unsigned i = 0, j = 0;
    // The INI loader may insert spaces or convert @ to line feeds.
    for (; i < sizeof(next) && text[i]; ++i) {
        const auto c = static_cast<unsigned char>(text[i]);
        if (c <= 32 || c == '@') continue;
        while (j < sizeof(expected) && expected[j] <= 32) ++j;
        if (j == sizeof(expected) || expected[j] != c) return;
        next[i] = indices[j++];
        if (next[i] >= _countof(ink)) return;
    }
    if (i == sizeof(next) || j != sizeof(expected)) return;
    char tag[16]{};
    if (!sample(DWORD(face->shp)+71960+50976, tag) ||
        std::memcmp(tag, "TSZH-FULLFNT3-v1", 16) ||
        !sample(face->table, methods) || methods[4] != 0x5724D0) return;
    for (unsigned n=0; n<_countof(ink); ++n) {
        auto& page = fonts[n];
        std::memcpy(page.data, face->shp, 71960);
        std::memcpy(page.data+71960, ink[n], sizeof(ink[n]));
        page.face = *face;
        page.face.shp = page.data;
        page.face.table = DWORD(methods);
    }
    methods[4] = DWORD(draw);
    std::memset(reported, 0, sizeof(reported));
    missed = false;
    length = i;
    std::memcpy(slots, text, i);
    std::memcpy(banks, next, i);
    face = &fonts[0].face;
    record("wide-select", i, _countof(ink), 12);
}
}
