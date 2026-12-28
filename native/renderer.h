#pragma once

#ifdef TS_BUILD
#define TS_API extern "C" __declspec(dllexport)
#else
#define TS_API extern "C" __declspec(dllimport)
#endif

// Use uppercase catalog keys. Supply a map stem or nullptr for global labels.
// A null destination measures the full layout. The caller owns the 8-bit mask.
TS_API bool ts_render(const char* map, const char* key, unsigned reveal,
                      unsigned char* mask, unsigned capacity, unsigned* width, unsigned* height);
