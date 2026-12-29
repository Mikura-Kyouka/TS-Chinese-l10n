#pragma once
#include "renderer.h"
#include "subtitles.h"
#include "surface.h"
#include <vector>

// Use only with a synchronous consumer of a stable, writable movie rectangle.
// Restore before the decoder starts the next (possibly differential) frame.
class MovieCaptions {
    std::vector<unsigned char> mask, backup;
    const Cue* cached = nullptr;
    unsigned w = 0, h = 0;

    struct Restore {
        unsigned char* start;
        const unsigned char* saved;
        unsigned pitch, bytes, rows;
        ~Restore() {
            for (unsigned j = 0; j < rows; ++j)
                std::memcpy(start+j*pitch, saved+j*bytes, bytes);
        }
    };

    bool prepare(TextSurface src, unsigned frames, unsigned frame) {
        const auto cue = caption_at(frames, frame);
        if (!cue || !src.valid()) return false;
        if (cue != cached) {
            cached = nullptr;
            if (!ts_render(nullptr, cue->key, ~0u, nullptr, 0, &w, &h)) return false;
            mask.resize(w*h);
            if (!ts_render(nullptr, cue->key, ~0u, mask.data(), w*h, &w, &h)) return false;
            cached = cue;
        }
        if (w > src.width || h > src.height || src.height-h < 12) return false;
        return true;
    }

public:
    // For disposable staging pixels, leave the rendered caption in place.
    bool draw(TextSurface src, unsigned frames, unsigned frame, std::uint32_t white) {
        if (!prepare(src, frames, frame)) return false;
        return src.draw(mask.data(), w*h, w, h, (src.width-w)/2, src.height-h-12, white, true);
    }

    template<class Present>
    bool present(TextSurface src, unsigned frames, unsigned frame, std::uint32_t white,
                 Present&& copy) {
        if (!prepare(src, frames, frame)) { copy(); return false; }
        unsigned x = (src.width-w)/2, y = src.height-h-12;
        unsigned bytes = w*src.bytesPerPixel;
        auto start = src.data+y*src.pitch+x*src.bytesPerPixel;
        backup.resize(bytes*h);
        for (unsigned j = 0; j < h; ++j)
            std::memcpy(backup.data()+j*bytes, start+j*src.pitch, bytes);
        Restore restore{start, backup.data(), src.pitch, bytes, h};
        bool drawn = src.draw(mask.data(), w*h, w, h, x, y, white, true);
        copy();
        return drawn;
    }
};
