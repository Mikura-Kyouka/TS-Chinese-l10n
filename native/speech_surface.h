#pragma once
#include "surface.h"

namespace speech {
struct Caption {
    const char* map;
    int index;
    unsigned width;
    unsigned char mask[480*12];
};
static constexpr Caption captions[] = {
#include "speech.inc"
};

class Player {
    const Caption* current = nullptr;
    unsigned start = 0;
public:
    void reset() { current = nullptr; }

    bool draw(TextSurface dst, const char* map, int index, unsigned now) {
        const Caption* match = nullptr;
        for (const auto& cue : captions)
            if (cue.index == index && !_stricmp(cue.map, map)) {
                match = &cue;
                break;
            }
        if (match != current) {
            current = match;
            start = now;
        }
        if (!match || now-start >= 8000 || !dst.valid() || dst.bytesPerPixel != 2 ||
            dst.width < 640 || dst.height < 400) return false;
        // Center within the battlefield, leaving the right sidebar clear.
        const unsigned area = dst.width-160;
        const unsigned scale = dst.height >= 900 && area >= 2*(match->width+8) ? 2 : 1;
        const unsigned width = match->width*scale;
        const unsigned x = (area-width)/2;
        const unsigned y = dst.height-32*scale;
        for (unsigned j = 0; j < 12*scale; ++j) {
            auto line = dst.data+(y+j)*dst.pitch+x*2;
            for (unsigned i = 0; i < width; ++i)
                std::memset(line+i*2, match->mask[(j/scale)*match->width+i/scale] ? 255 : 0, 2);
        }
        return true;
    }
};
}
