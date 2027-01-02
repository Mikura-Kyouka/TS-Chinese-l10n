#pragma once
#include "battlefield_tip.h"
#include "detours/detours.h"

namespace battlefield_tip {
using Measure = bool (__thiscall*)(void*, Tip*);
using Draw = void (__thiscall*)(void*, Tip*);
static auto measure = reinterpret_cast<Measure>(0x44e3b0);
static auto draw = reinterpret_cast<Draw>(0x44e5b0);

static bool resolve(void* manager, Tip* tip, Label& label) {
    DWORD current, id, resource, scenario;
    char map[16]{};
    if (!tip || !sample(DWORD(manager)+0x14, current) || !current ||
        !sample(current, id) || id < 500 || id > 900 ||
        !sample(current+0x14, resource) || resource ||
        !sample(0x7e2438, scenario) || !scenario ||
        !sample(scenario+0x800, map) || !std::memchr(map, 0, sizeof(map))) return false;
    auto ext = std::strchr(map, '.');
    if (!ext || _stricmp(ext, ".MAP")) return false;
    *ext = 0;
    _strupr_s(map);
    return label.render(map, id, tip->text);
}

static bool __fastcall layout(void* manager, void*, Tip* tip) {
    Label label;
    if (!resolve(manager, tip, label)) return measure(manager, tip);
    // Native layout handles the sidebar boundary and bottom-edge flip.
    // Supply a minimum box and leave the manager's original string intact.
    Tip blank{{tip->box.x, tip->box.y, int(label.w)+4, int(label.h)+4}, " "};
    if (!measure(manager, &blank)) return false;
    tip->box = blank.box;
    static unsigned measured = 0;
    if (measured < 4) record("tip-layout", measured++, blank.box.w, blank.box.h);
    return true;
}

static void __fastcall renderBox(void* manager, void*, Tip* tip) {
    Label label;
    if (!resolve(manager, tip, label)) return draw(manager, tip);
    Rect box = tip->box, view;
    BYTE right;
    DWORD surface, table, fill;
    if (!sample(0x7e4738, right) || !sample(0x74c250, view) ||
        box.w < int(label.w)+4 || box.h < int(label.h)+3 ||
        box.x < view.x || box.x+box.w > view.x+view.w ||
        !sample(0x74c5ec, surface) || !sample(surface, table) ||
        !sample(table+0x14, fill) || fill < 0x401000 || fill >= 0x6ca000)
        return draw(manager, tip);
    // Keep the engine's background and green frame on its tactical surface.
    Tip blank{box, " "};
    draw(manager, &blank);
    if (right != 1) box.x -= view.x;
    static unsigned painted = 0;
    if (painted < 4) record("tip-ink", painted++, box.x, box.y);
    using Fill = bool (__thiscall*)(void*, Rect*, unsigned);
    label.paint(box, [=](Rect run) {
        reinterpret_cast<Fill>(fill)(reinterpret_cast<void*>(surface), &run, 0x07e0);
    });
}

static void install() {
    static bool attempted = false;
    if (attempted) return;
    attempted = true;
    if (DetourTransactionBegin()) return;
    if (DetourUpdateThread(GetCurrentThread()) ||
        DetourAttach(reinterpret_cast<PVOID*>(&measure), reinterpret_cast<PVOID>(layout)) ||
        DetourAttach(reinterpret_cast<PVOID*>(&draw), reinterpret_cast<PVOID>(renderBox))) {
        DetourTransactionAbort();
        return;
    }
    record("battlefield-tip", unsigned(DetourTransactionCommit()), 0, 0);
}
}
