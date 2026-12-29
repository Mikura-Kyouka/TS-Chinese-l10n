#include "renderer.h"
#include "surface.h"
#include <cassert>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>

int main() {
    std::ifstream file("reference.bin", std::ios::binary);
    unsigned briefs = 0, captions = 0;
    std::string key;
    while (std::getline(file, key, '\0')) {
        unsigned w, h;
        assert(file.read(reinterpret_cast<char*>(&w), 4));
        assert(file.read(reinterpret_cast<char*>(&h), 4));
        std::vector<unsigned char> reference(w*h), mask(w*h);
        assert(file.read(reinterpret_cast<char*>(reference.data()), w*h));
        bool movie = key.compare(0, 4, "SUB/") == 0;
        if (!movie && (key.size() < 6 || key.compare(key.size()-6, 6, "/BRIEF"))) continue;
        if (movie) ++captions;
        else {
            ++briefs;
            assert(w <= 420 && h <= 280);
        }
        unsigned mw, mh;
        assert(ts_render(nullptr, key.c_str(), ~0u, mask.data(), w*h, &mw, &mh));
        assert(mw == w && mh == h);
        for (unsigned size : {2u, 4u}) {
            unsigned pitch = 640 * size + 6, capacity = pitch * 400;
            std::vector<unsigned char> frame(capacity, 93), expected(frame);
            TextSurface surface{frame.data(), capacity, 640, 400, pitch, size};
            unsigned x = (640-w)/2, y = movie ? 388-h : 60+(280-h)/2;
            unsigned color = movie ? 0xffffffffu : (size == 2 ? 0x07e0u : 0x0000ff00u);
            assert(!surface.draw(mask.data(), w*h-1, w, h, x, y, color));
            assert(!surface.draw(mask.data(), w*h, w, h, ~0u, y, color));
            auto invalid = surface;
            invalid.pitch = 0;
            assert(!invalid.draw(mask.data(), w*h, w, h, x, y, color));
            invalid = surface;
            --invalid.capacity;
            assert(!invalid.draw(mask.data(), w*h, w, h, x, y, color));
            assert(frame == expected);
            assert(surface.draw(mask.data(), w*h, w, h, x, y, color, movie));
            for (unsigned i = 0; i < w*h; ++i) {
                if (!reference[i] && !movie) continue;
                unsigned offset = (y+i/w)*pitch + (x+i%w)*size;
                for (unsigned j = 0; j < size; ++j)
                    expected[offset+j] = reference[i] ? static_cast<unsigned char>(color >> (8*j)) : 0;
            }
            assert(frame == expected);
        }
    }
    assert(briefs == 57 && captions);
    std::cout << briefs << " briefings and " << captions << " subtitles on padded 16/32-bit surfaces\n";
}
