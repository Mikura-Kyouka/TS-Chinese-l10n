#pragma once
#include <cstdint>
#include <cstring>

// Borrowed, top-down surface. Colors must already match the target pixel format.
struct TextSurface {
    unsigned char* data;
    unsigned capacity, width, height, pitch, bytesPerPixel;

    bool valid() const {
        return data && (bytesPerPixel == 2 || bytesPerPixel == 4) && pitch &&
               width <= pitch / bytesPerPixel && height <= capacity / pitch;
    }

    bool draw(const unsigned char* mask, unsigned length, unsigned w, unsigned h,
              unsigned x, unsigned y, std::uint32_t ink, bool opaque = false) const {
        return composite(mask, length, w, h, x, y, &ink, false, opaque);
    }

    // Supply the three packed faction colors in reveal order.
    bool briefing(const unsigned char* mask, unsigned length, unsigned w, unsigned h,
                  unsigned x, unsigned y, const std::uint32_t (&colors)[3]) const {
        return composite(mask, length, w, h, x, y, colors, true, false);
    }

private:
    bool composite(const unsigned char* mask, unsigned length, unsigned w, unsigned h,
                   unsigned x, unsigned y, const std::uint32_t* colors, bool animated, bool opaque) const {
        if (!valid() || !mask || !w || !h || w > length / h ||
            w > width || h > height || x > width - w || y > height - h) return false;
        if (animated)
            for (unsigned i = 0; i < w*h; ++i)
                if (mask[i] > 3) return false;
        for (unsigned row = 0; row < h; ++row) {
            auto dst = data + pitch * (y + row) + x * bytesPerPixel;
            for (unsigned col = 0; col < w; ++col) {
                unsigned phase = mask[row * w + col];
                if (phase)
                    std::memcpy(dst + col * bytesPerPixel, colors + (animated ? phase-1 : 0), bytesPerPixel);
                else if (opaque)
                    std::memset(dst + col * bytesPerPixel, 0, bytesPerPixel);
            }
        }
        return true;
    }
};
