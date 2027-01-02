#include "unit_route.h"
#include "renderer.h"
#include "battlefield_tip.h"
#include "movie_surface.h"
#include "speech_surface.h"
#include <cassert>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>

using Pixels = std::vector<unsigned char>;

static unsigned checkReveal(const std::string& map, unsigned w, unsigned h, const Pixels& ref) {
    unsigned mw, mh, length;
    Pixels phase(w*h, 99), previous(w*h);
    auto render = [&](unsigned position, unsigned capacity) {
        return ts_briefing(map.c_str(), position, phase.data(), capacity, &mw, &mh, &length);
    };
    assert(!render(0, w*h-1) && phase.front() == 99);
    assert(mw == w && mh == h && length);
    unsigned lastLine = 0, lastTick = 0;
    for (unsigned t = 0; t <= length+1; ++t) {
        assert(render(t, w*h));
        for (unsigned i = 0; i < w*h; ++i) {
            if (previous[i]) {
                assert(phase[i] == (previous[i] == 1 ? 2 : 3));
            } else if (phase[i]) {
                assert(t < length && phase[i] == 1 && ref[i]);
                unsigned line = i/w/20;
                if (line != lastLine) {
                    assert(line > lastLine && t-lastTick > line-lastLine);
                    lastLine = line;
                }
                lastTick = t;
            }
        }
        phase.swap(previous);
    }
    for (unsigned i = 0; i < w*h; ++i) assert(previous[i] == (ref[i] ? 3 : 0));
    assert(render(~0u, w*h) && phase == previous);
    return length+2;
}

static void checkTooltips() {
    char campaign[16] = "gdi1a.map", random[16]{}, custom[16] = "test.map", longName[16];
    std::memset(longName, 'a', sizeof(longName));
    assert(!std::strcmp(unit_route::select(campaign), "GDI1A"));
    assert(!std::strcmp(unit_route::select(random), "SKIRMISH"));
    assert(!std::strcmp(unit_route::select(custom), "SKIRMISH"));
    assert(!std::strcmp(unit_route::select(longName), "SKIRMISH"));
    battlefield_tip::Label label;
    for (auto name : {"Enemy Soldier", "Enemy Unit", "Enemy Structure"}) {
        assert(label.render("GDI1A", 500, name));
        assert(label.w == 48 && label.h == 12);
    }
    assert(label.render(nullptr, 500, "TIBERIUM RIPARIUS"));
    assert(label.w == 84 && label.h == 12);
    for (auto ore : {"Tiberium Riparius", "Tiberium Vinifera", "Tiberium Cruentus", "Tiberium Aboreus"})
        assert(label.render("GDI1A", 900, ore));
    assert(!label.render(nullptr, 500, "Tiberium Refinery"));
    assert(!label.render(nullptr, 1000, "Tiberium Riparius"));
    assert(!label.render(nullptr, 500, "Barracks"));
    assert(label.render("GDI1A", 500, "Unrevealed Terrain"));
    assert(label.w == 60 && label.h == 12);
    assert(label.render("GDI1A", 999, "Power = 120\rDrain = 65"));
    assert(label.w == 66 && label.h == 26);
    unsigned char strip[66*12];
    unsigned sw, sh;
    assert(ts_render(nullptr, "HOVER/DIGITS", ~0u, strip, sizeof(strip), &sw, &sh));
    for (unsigned y = 0; y < 12; ++y) {
        assert(!std::memcmp(label.pixels+y*66+48, strip+y*66+6, 12));
        assert(!std::memcmp(label.pixels+y*66+60, strip+y*66, 6));
        assert(!std::memcmp(label.pixels+(14+y)*66+48, strip+y*66+36, 6));
        assert(!std::memcmp(label.pixels+(14+y)*66+54, strip+y*66+30, 6));
    }
    assert(label.render("GDI1A", 999, "Power = -2147483648\rDrain = 0"));
    assert(label.w == 114);
    for (auto invalid : {"Power = 0\rDrain = ", "Power = -\rDrain = 1",
                         "Power = 1\rDrain = 2x", "Power = 12345678901\rDrain = 2"})
        assert(!label.render("GDI1A", 999, invalid));
    assert(!label.render("GDI1A", 1000, "Power = 1\rDrain = 2"));
    using battlefield_tip::Target;
    battlefield_tip::Rect box{121, 0, 70, 30};
    assert(locate(box, true, 120, false) == Target::none);
    assert(locate(box, true, 120, true) == Target::sidebar && box.x == 1);
    assert(locate(box, false, 120, true) == Target::sidebar);
    assert(locate(box, true, 120, false) == Target::tactical);
    box.x = 95;
    assert(locate(box, true, 120, true) == Target::none);
    assert(locate(box, false, 120, true) == Target::none);
    box.x = 120;
    assert(locate(box, false, 120, true) == Target::tactical && box.x == 0);
    assert(!label.render("GDI1A", 499, "Barracks"));
    assert(!label.render("GDI1A", 901, "Barracks"));
    assert(!label.render("GDI1A", 999, "Barracks"));
    assert(!label.render("GDI1A", 500, nullptr));
    assert(!label.render("UNKNOWN", 500, "Barracks"));
    assert(!label.render("GDI1A", 500, std::string(256, 'X').c_str()));
    assert(!label.render("GDI1A", 1000, "Barracks"));
    assert(label.render("SKIRMISH", 1256, "HUNTER SEEKER"));
    assert(label.w == 36 && label.h == 12);
    assert(label.render("FSGDI02", 1000, "Firestorm Defense"));
    assert(!label.render("GDI1A", 1512, "Hunter Seeker"));
    assert(!label.render("GDI1A", 1000, "Hunter Seeker ($500)"));
    assert(!label.render("GDI1A", 1000, "Ion Cannon Uplink"));
    assert(!label.render("GDI1A", 1256, "$500"));
    assert(!label.render("GDI1A", 1256, "2"));
    assert(!label.render(nullptr, 1000, "Ion Cannon"));
    assert(!label.render("GDI1A", 500, ""));
    assert(!label.render("GDI1A", 500, "Unknown"));
    assert(!label.render("GDI1A", 500, "$300"));
    Pixels icon(62*10, 9);
    assert(ts_cameo("SKIRMISH", "Barracks", icon.data(), 62*10));
    assert(ts_cameo("SKIRMISH", "Drop Pod", icon.data(), 62*10));
    assert(label.render("SKIRMISH", 500, "Drop Pod"));
    assert(!ts_cameo("SKIRMISH", "Unknown", icon.data(), 62*10));
    std::fill(icon.begin(), icon.end(), static_cast<unsigned char>(9));
    assert(!ts_cameo("GDI1A", "Barracks", icon.data(), 62*10-1));
    assert(!ts_cameo("GDI1A", "Unknown", icon.data(), 62*10));
    assert(icon == Pixels(62*10, 9));
    assert(ts_cameo("GDI1A", "Barracks", icon.data(), 62*10));
    assert(std::count(icon.begin(), icon.end(), 255) > 0);
    assert(ts_cameo("GDI1A", "Tiberium Refinery", icon.data(), 62*10));
    assert(std::count(icon.begin(), icon.end(), 255) > 0);
    static constexpr struct { const char *map, *name, *unit; } rows[] = {
#include "tooltips.inc"
    };
    unsigned w, h, x, y;
    for (const auto& row : rows) {
        auto key = std::string("TIP/") + row.name;
        assert(ts_render(row.map, row.unit, ~0u, nullptr, 0, &w, &h));
        assert(label.render(row.map, 900, row.name));
        assert(label.w == w && label.h == h);
        Pixels painted(w*h);
        label.paint({9, 7, int(w)+4, int(h)+4}, [&](battlefield_tip::Rect r) {
            assert(r.x >= 11 && r.y >= 9 && r.x+r.w <= 11+int(w) && r.y < 9+int(h));
            std::fill_n(painted.begin() + (r.y-9)*w + (r.x-11), r.w, static_cast<unsigned char>(255));
        });
        Pixels direct(w*h), tip(w*h);
        assert(ts_render(row.map, row.unit, ~0u, direct.data(), w*h, &w, &h));
        assert(ts_render(row.map, key.c_str(), ~0u, tip.data(), w*h, &x, &y));
        assert(x == w && y == h && tip == direct && painted == direct);
        // The game shares the Drop Pod name between DPOD and DROPPODSPECIAL.
        if (std::strstr(row.unit, "SPECIAL") || !std::strcmp(row.unit, "UNIT/DPOD")) {
            for (unsigned id : {1000u, 1256u}) {
                assert(label.render(row.map, id, row.name));
                assert(label.w == w && label.h == h);
                assert(std::equal(direct.begin(), direct.end(), label.pixels));
            }
        }
    }
    assert(!ts_render("GDI1A", "TIP/D's Dog House", ~0u, nullptr, 0, &w, &h));
    assert(!ts_render("GDI1A", "TIP/Light Inf", ~0u, nullptr, 0, &w, &h));
    assert(!ts_render(nullptr, "TIP/Light Infantry", ~0u, nullptr, 0, &w, &h));
    std::cout << std::size(rows) << " tooltip masks verified\n";
}

static void checkSpeech() {
    speech::Player player;
    for (unsigned height : {400u, 600u, 1080u}) {
        const unsigned width = height == 400 ? 640 : height == 600 ? 800 : 1920;
        const unsigned pitch = width*2+14;
        std::vector<unsigned char> pixels(pitch*height, 0x55);
        TextSurface dst{pixels.data(), pitch*height, width, height, pitch, 2};
        assert(!player.draw(dst, "GDI1A.MAP", 201, 1));
        assert(!player.draw(dst, "NOD1A.MAP", 202, 2));
        for (const auto& cue : speech::captions) {
            player.reset();
            assert(player.draw(dst, cue.map, cue.index, 10));
            assert(!player.draw(dst, cue.map, cue.index, 8010));
            const unsigned s = height == 1080 ? 2 : 1;
            const unsigned x = (width-160-cue.width*s)/2, y = height-32*s;
            for (unsigned j = 0; j < 12*s; ++j) {
                auto row = pixels.data()+(y+j)*pitch;
                for (unsigned i = 0; i < cue.width*s; ++i) {
                    const int ink = cue.mask[(j/s)*cue.width+i/s] ? 255 : 0;
                    assert(row[(x+i)*2] == ink && row[(x+i)*2+1] == ink);
                }
                assert(row[(width-160)*2] == 0x55 && row[width*2] == 0x55);
            }
        }
    }
}

int main() {
    checkSpeech();
    checkTooltips();
    MovieCaptions player;
    unsigned ticks = 0;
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
            ticks += checkReveal(key.substr(0, key.size()-6), w, h, reference);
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
            if (movie) {
                const Cue* cue = nullptr;
                for (const auto& c : cues) if (key == c.key) { cue = &c; break; }
                assert(cue);
                Pixels clean(capacity, 93);
                frame.assign(capacity, 93);
                surface.data = frame.data();
                unsigned copies = 0;
                for (unsigned t : {cue->start, cue->stop-1}) {
                    assert(player.present(surface, cue->frames, t, color, [&] {
                        ++copies;
                        assert(frame == expected);
                    }));
                    assert(frame == clean);
                }
                assert(!player.present(surface, cue->frames, cue->frames, color, [&] {
                    ++copies;
                    assert(frame == clean);
                }));
                assert(copies == 3);
            } else {
                const std::uint32_t colors[3] = {0x1212, 0x3434, color};
                assert(!surface.briefing(mask.data(), w*h, w, h, x, y, colors));
                assert(frame == expected);
                unsigned char sample[] = {1, 2, 3, 0};
                assert(surface.briefing(sample, 4, 4, 1, 0, 0, colors));
                assert(frame[0] == 0x12 && frame[size] == 0x34 && frame[3*size] == 93);
            }
        }
    }
    std::cout << ticks << " briefing reveal steps verified\n";
    assert(briefs == 57 && captions);
    std::cout << briefs << " briefings and " << captions << " subtitles on padded 16/32-bit surfaces\n";
}
