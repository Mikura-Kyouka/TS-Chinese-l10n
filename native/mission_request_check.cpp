#include "mission_request.h"
#include <cstdio>

int main() {
    using namespace mission_start;
    const char* const maps[] = {
#include "mission_ids.inc"
    };
    int checked = 0;
    for (auto map : maps) {
        const bool fs = std::strncmp(map, "FS", 2) == 0;
        const bool nod = std::strstr(map, "NOD") != nullptr;
        const char* first = fs ? (nod ? "FSNOD01.MAP" : "FSGDI01.MAP")
                               : (nod ? "NOD1A.MAP" : "GDI1A.MAP");
        for (int i = 0; i < 3; ++i) {
            char value[32];
            sprintf_s(value, "%d:%s", i, map);
            Request r;
            if (r.skipMovie(0x4e07d1) || !r.parse(value) || r.level != i || std::strcmp(r.map, map) ||
                !r.skipMovie(0x4e07d1) || r.skipMovie(0x5db31f) ||
                r.choose(0x57fdca) != (fs ? 101 : 100) ||
                !r.skipMovie(fs ? 0x57fedf : 0x57ff44) ||
                r.skipMovie(fs ? 0x57ff44 : 0x57fedf) || r.skipMovie(0x5db31f) ||
                r.choose(fs ? 0x57ffd3 : 0x58009c) != 1 ||
                r.match(first, !fs, 1) || r.match("OTHER.MAP", fs, 1) ||
                !r.match(first, fs, 3)) return 1;
            Request wrong = r;
            if (r.region < 0 || (fs && r.region != map[6] - '1') ||
                (!std::strcmp(map, "GDI11A.MAP") && r.region != 27) ||
                (!std::strcmp(map, "GDI3B.MAP") && r.region != 4) ||
                (!std::strcmp(map, "NOD12A.MAP") && r.region != 31)) return 11;
            if (wrong.consume(0x4e2d4e, first, 2) || wrong.consume(0x4e2d4e, first, 3) ||
                !r.consume(0x4e2d4e, first, 3) || r.consume(0x4e2d4e, first, 3)) return 2;
            const char* opener = "CAMPAIGN.VQA";
            const char* clip = r.opening(0x5db31f, opener);
            if ((clip == opener) != !std::strcmp(map, first) ||
                r.opening(0x563a21, opener) != opener) return 6;
            if (!std::strcmp(map, "GDI3B.MAP") && (!clip || std::strcmp(clip, "GDI_M03.VQA"))) return 7;
            if ((!std::strcmp(map, "GDI10A.MAP") || !std::strcmp(map, "GDI10B.MAP")) &&
                (!clip || std::strcmp(clip, "GDI_M10A.VQA"))) return 8;
            if (!std::strcmp(map, "FSNOD03.MAP") && (!clip || std::strcmp(clip, "FSNODM03.VQA"))) return 9;
            if (!std::strcmp(map, "GDI9D.MAP") && clip) return 10;
            r.stage = Stage::playing;
            if (r.opening(0x5db31f, opener) != opener ||
                r.skipMovie(0x4e07d1) || r.skipMovie(0x5db31f) ||
                r.choose(0x123456) != -1 || r.consume(0x4e2d4e, first, 3) ||
                r.choose(fs ? 0x57ffd3 : 0x58009c) != 0 || r.choose(0x57fdca) != -1) return 5;
            ++checked;
        }
    }
    Request bad;
    if (bad.parse("3:GDI1A.MAP") || bad.parse("0:BAD.MAP") ||
        !bad.parse("1:GDI1A.MAP") || bad.choose(0x57ffd3) != -1 ||
        bad.choose(0x58009c) != -1) return 3;
    std::printf("%d synthetic mission and difficulty combinations verified\n", checked);
    return checked == 171 ? 0 : 4;
}
