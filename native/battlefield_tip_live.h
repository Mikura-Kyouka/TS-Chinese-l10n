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
        !sample(current, id) || (id != 999 && (id < 500 || id > 900)) ||
        !sample(current+0x14, resource) || resource) return false;
    // Random maps have no campaign route. Resolve only global labels without a map.
    if (!sample(0x7e2438, scenario) || !scenario ||
        !sample(scenario+0x800, map) || !std::memchr(map, 0, sizeof(map)))
        return label.render(nullptr, id, tip->text);
    auto ext = std::strchr(map, '.');
    if (!ext || _stricmp(ext, ".MAP")) return label.render(nullptr, id, tip->text);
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
    BYTE right, active;
    DWORD surface, table, fill;
    if (!sample(0x7e4738, right) || !sample(right == 1 ? 0x74c250 : 0x74c240, view) ||
        !sample(DWORD(manager)+0x15c, active) ||
        box.w < int(label.w)+4 || box.h < int(label.h)+3 ||
        box.x < 0 || box.w <= 0) return draw(manager, tip);
    auto target = locate(box, right == 1, view.x + view.w, active == 1);
    if (target == Target::none ||
        !sample(target == Target::sidebar ? 0x74c5d0 : 0x74c5ec, surface) || !sample(surface, table) ||
        !sample(table+0x14, fill) || fill < 0x401000 || fill >= 0x6ca000)
        return draw(manager, tip);
    // Native frame coordinates remain absolute, only the ink is surface-relative.
    Tip blank{tip->box, " "};
    draw(manager, &blank);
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
