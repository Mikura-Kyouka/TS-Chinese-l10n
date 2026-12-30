#pragma once
#include "surface.h"
#include <vector>

// Visual comparison only. The game and its hit tests stay at native coordinates.
class ScalePreview {
    std::vector<unsigned char> source;
public:
    unsigned apply(TextSurface s, unsigned halves) {
        if (!s.valid() || s.bytesPerPixel != 2 || s.width != 1920 || s.height != 1080 ||
            (halves != 3 && halves != 4)) return 400;
        // Leave full-screen content alone. The menu and movies have black margins.
        for (unsigned y = 0; y < s.height; y += 32) {
            auto row = s.data + y*s.pitch;
            if (row[0] || row[1] || row[3838] || row[3839]) return 400;
        }
        source.resize(640*400*2);
        for (unsigned y = 0; y < 400; ++y)
            std::memcpy(source.data()+1280*y, s.data+(340+y)*s.pitch+1280, 1280);
        const unsigned width = 320*halves, height = 200*halves;
        for (unsigned y = 0; y < height; ++y) {
            auto dst = s.data+((1080-height)/2+y)*s.pitch+1920-width;
            auto src = source.data()+1280*((2*y+1)/halves);
            for (unsigned x = 0; x < width; ++x)
                std::memcpy(dst+2*x, src+2*((2*x+1)/halves), 2);
        }
        return height;
    }
};
