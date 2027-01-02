#pragma once
#include "renderer.h"
#include <cstring>

namespace unit_route {
// A scenario filename is not necessarily a campaign key. Random games can
// supply an empty name and custom map filenames can exceed the short buffer.
inline const char* select(char (&map)[16]) {
    if (!std::memchr(map, 0, sizeof(map))) return "SKIRMISH";
    auto ext = std::strchr(map, '.');
    if (!ext || _stricmp(ext, ".MAP")) return "SKIRMISH";
    *ext = 0;
    _strupr_s(map);
    unsigned w, h;
    return ts_render(map, "TITLE", ~0u, nullptr, 0, &w, &h) ? map : "SKIRMISH";
}
}
