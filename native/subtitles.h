#pragma once

struct Cue { unsigned frames, start, stop; const char* key; };
inline constexpr Cue cues[] = {
#include "cues.inc"
};

inline const Cue* caption_at(unsigned frames, unsigned frame) {
    for (const auto& cue : cues)
        if (frames == cue.frames && frame >= cue.start && frame < cue.stop)
            return &cue;
    return nullptr;
}
