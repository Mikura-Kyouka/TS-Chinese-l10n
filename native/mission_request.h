#pragma once
#include <windows.h>
#include <cstring>

namespace mission_start {
enum class Stage { idle, version, menu, campaign, scenario, loading, playing };
struct Request {
    Stage stage = Stage::idle;
    const char* map = nullptr;
    const char* first = nullptr;
    const char* transition = nullptr;
    int level = 1;
    bool expansion = false;
    int index = -1;
    int region = -1;

    bool parse(const char* value) {
        static const char* const names[] = {
#include "mission_ids.inc"
        };
        static const char* const clips[] = {
#include "mission_movies.inc"
        };
        static_assert(sizeof(names) == sizeof(clips));
        static const int stages[] = {
#include "mission_stages.inc"
        };
        static_assert(sizeof(names)/sizeof(names[0]) == sizeof(stages)/sizeof(stages[0]));
        if (value[0] < '0' || value[0] > '2' || value[1] != ':') return false;
        for (size_t i = 0; i < sizeof(names)/sizeof(names[0]); ++i) {
            auto name = names[i];
            if (std::strcmp(value + 2, name)) continue;
            level = value[0] - '0';
            map = name;
            transition = clips[i];
            region = stages[i];
            expansion = name[0] == 'F';
            const bool nod = name[expansion ? 2 : 0] == 'N';
            first = expansion ? (nod ? "FSNOD01.MAP" : "FSGDI01.MAP")
                              : (nod ? "NOD1A.MAP" : "GDI1A.MAP");
            stage = Stage::version;
            return true;
        }
        return false;
    }

    const char* opening(DWORD caller, const char* original) const {
        if (stage != Stage::loading || caller != 0x5db31f || !std::strcmp(map, first))
            return original;
        // An empty transition leaves the map's own Action movie to the game.
        return *transition ? transition : nullptr;
    }

    bool skipMovie(DWORD caller) const {
        // Only the startup logo and the edition title. Mission movies share the player.
        return (stage == Stage::version && caller == 0x4e07d1) ||
               (stage == Stage::menu && caller == (expansion ? 0x57fedfu : 0x57ff44u));
    }

    int choose(DWORD caller) {
        if (stage == Stage::playing) {
            if (caller != 0x57fdca && caller != 0x57ffd3 && caller != 0x58009c) return -1;
            // Menu action 0 maps to the game's shutdown branch (4E88BF -> 4E2DEE).
            stage = Stage::idle;
            return 0;
        }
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
        if (caller != 0x4e2d4e || candidate != index || !initial || _stricmp(initial, first))
            return false;
        stage = Stage::loading;
        return true;
    }
};
}
