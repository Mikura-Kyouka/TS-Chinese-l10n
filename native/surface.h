#pragma once
#include <cstdint>
#include <cstring>

// Borrowed, top-down surface. Colors must already match the target pixel format.
struct TextSurface {
    unsigned char* data;
    unsigned capacity, width, height, pitch, bytesPerPixel;

    bool draw(const unsigned char* mask, unsigned length, unsigned w, unsigned h,
              unsigned x, unsigned y, std::uint32_t ink, bool opaque = false) const {
        if (!data || !mask || !w || !h || w > length / h ||
            (bytesPerPixel != 2 && bytesPerPixel != 4) ||
            width > pitch / bytesPerPixel || !pitch || height > capacity / pitch ||
            w > width || h > height || x > width - w || y > height - h) return false;
        for (unsigned row = 0; row < h; ++row) {
            auto dst = data + pitch * (y + row) + x * bytesPerPixel;
            for (unsigned col = 0; col < w; ++col) {
                if (mask[row * w + col])
                    std::memcpy(dst + col * bytesPerPixel, &ink, bytesPerPixel);
                else if (opaque)
                    std::memset(dst + col * bytesPerPixel, 0, bytesPerPixel);
            }
        }
        return true;
    }
};
