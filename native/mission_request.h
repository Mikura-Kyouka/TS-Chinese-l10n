#pragma once
#include <windows.h>
#include <cstring>

namespace mission_start {
enum class Stage { idle, version, menu, campaign, scenario };
struct Request {
    Stage stage = Stage::idle;
    const char* map = nullptr;
    const char* first = nullptr;
    int level = 1;
    bool expansion = false;
    int index = -1;

    bool parse(const char* value) {
        static const char* const names[] = {
#include "mission_ids.inc"
        };
        if (value[0] < '0' || value[0] > '2' || value[1] != ':') return false;
        for (auto name : names) {
            if (std::strcmp(value + 2, name)) continue;
            level = value[0] - '0';
            map = name;
            expansion = name[0] == 'F';
            const bool nod = name[expansion ? 2 : 0] == 'N';
            first = expansion ? (nod ? "FSNOD01.MAP" : "FSGDI01.MAP")
                              : (nod ? "NOD1A.MAP" : "GDI1A.MAP");
            stage = Stage::version;
            return true;
        }
        return false;
    }

    int choose(DWORD caller) {
        if (stage == Stage::version && caller == 0x57fdca) {
            stage = Stage::menu;
            return expansion ? 101 : 100;
        }
        if ((stage == Stage::version || stage == Stage::menu) &&
            caller == (expansion ? 0x57ffd3u : 0x58009cu)) {
            stage = Stage::campaign;
            return 1;
        }
        stage = Stage::idle;
        return -1;
    }

    bool match(const char* initial, unsigned addon, int candidate) {
        if (stage != Stage::campaign || addon != unsigned(expansion) || _stricmp(initial, first))
            return false;
        index = candidate;
        stage = Stage::scenario;
        return true;
    }

    bool consume(DWORD caller, const char* initial, int candidate) {
        if (stage != Stage::scenario) return false;
        stage = Stage::idle;
        return caller == 0x4e2d4e && candidate == index && initial && !_stricmp(initial, first);
    }
};
}
