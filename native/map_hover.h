#pragma once
// A hover animation retains the text and MSFont after construction.
// Keep their storage stable even when another region starts a second animation.
namespace map_hover {
struct Entry {
    DWORD key;
    char name[16];
    unsigned char text[256];
    unsigned count;
    unsigned short glyphs[118];
};
#include "hover.inc"

struct Face {
    DWORD table, state[4];
    const unsigned char* shp;
    DWORD palette[2];
};
static_assert(sizeof(Face) == 32);
struct Page {
    Face face;
    unsigned char data[71960+50976];
};
#ifdef TS_WIDE_PREVIEW
#include "briefing_pages.h"
#endif
static Page pages[sizeof(entries)/sizeof(Entry)];

static DWORD fingerprint(const char* text) {
    DWORD value = 2166136261u;
    for (unsigned i=0; i<1024; ++i) {
        unsigned char c = static_cast<unsigned char>(text[i]);
        if (!c) return value;
        if (c > 32 && c != '@') value = (value ^ c) * 16777619u;
    }
    return 0;
}

static void select(char*& text, Face*& face) {
    if (!text || !face || face->table != 0x6D4B14 || !face->shp) return;
    DWORD key = fingerprint(text);
    for (auto& entry : entries) {
        if (key != entry.key) continue;
        char tag[16]{};
        Page& p = pages[&entry-entries];
        if (!sample(DWORD(face->shp)+71960+50976, tag) ||
            std::memcmp(tag,"TSZH-FULLFNT3-v1",16) ||
            !ReadProcessMemory(GetCurrentProcess(),face->shp,p.data,71960,nullptr)) {
            record("hover-font-miss", key, 0, 0);
            return;
        }
        for (unsigned i=0; i<entry.count; ++i)
            std::memcpy(p.data+71960+i*432,pool[entry.glyphs[i]],432);
        p.face = *face;
        p.face.shp = p.data;
        face = &p.face;
        text = reinterpret_cast<char*>(entry.text);
        record(entry.name, key, entry.count, 12);
        return;
    }
    record("hover-text-miss", key, 0, 0);
}

using Create = void* (__thiscall*)(void*, char*, int, int, Face*, void*, int, int, int, int);
static auto original = reinterpret_cast<Create>(0x56C6F0);
static inline void* __fastcall create(void* self, void*, char* text, int x, int y, Face* face,
                               void* rect, int delay, int speed, int flags, int center) {
    if (DWORD(_ReturnAddress()) == 0x5543FC) select(text, face);
#ifdef TS_WIDE_PREVIEW
    if (DWORD(_ReturnAddress()) == 0x5C0627) {
        Face* before = face;
        wide::select(text, face);
        if (face == before) record("wide-original", 0, 0, 0);
    }
#endif
    return original(self, text, x, y, face, rect, delay, speed, flags, center);
}
}
