#pragma once
#include "surface.h"
#include <vector>

// Scale only the uploaded texture. The decoder still owns the unscaled frame.
class MovieScale {
    std::vector<unsigned char> source;
    unsigned resize(TextSurface s, unsigned halves) {
        const unsigned left = (s.width-640)/2, top = (s.height-400)/2;
        source.resize(640*400*2);
        for (unsigned y = 0; y < 400; ++y)
            std::memcpy(source.data()+1280*y, s.data+(top+y)*s.pitch+left*2, 1280);
        const unsigned width = 320*halves, height = 200*halves;
        for (unsigned y = 0; y < height; ++y) {
            auto dst = s.data+((s.height-height)/2+y)*s.pitch+((s.width-width)/2)*2;
            if (halves == 4 && y%2) {
                std::memcpy(dst, dst-s.pitch, width*2);
                continue;
            }
            auto src = source.data()+1280*((2*y+1)/halves);
            for (unsigned x = 0; x < width; ++x)
                std::memcpy(dst+2*x, src+2*((2*x+1)/halves), 2);
        }
        return height;
    }
public:
    // Reserve 80 pixels below the picture for two lines of doubled captions.
    unsigned movie(TextSurface s, unsigned x, unsigned y, unsigned width, unsigned height) {
        if (!s.valid() || s.bytesPerPixel != 2 || s.width < 1280 || s.height < 960 ||
            width != 640 || height != 400 || x != (s.width-640)/2 || y != (s.height-400)/2)
            return 400;
        return resize(s, 4);
    }

    unsigned compare(TextSurface s, unsigned halves) {
        if (!s.valid() || s.bytesPerPixel != 2 || s.width != 1920 || s.height != 1080 ||
            (halves != 3 && halves != 4)) return 400;
        for (unsigned y = 0; y < s.height; y += 32) {
            auto row = s.data + y*s.pitch;
            if (row[0] || row[1] || row[3838] || row[3839]) return 400;
        }
        return resize(s, halves);
    }
};
