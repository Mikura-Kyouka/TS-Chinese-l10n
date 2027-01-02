#pragma once

#ifdef TS_BUILD
#define TS_API extern "C" __declspec(dllexport)
#else
#define TS_API extern "C" __declspec(dllimport)
#endif

// Fixed 62x10 sidebar mask. One centered line at native size.
TS_API bool ts_cameo(const char* map, const char* name, unsigned char* mask, unsigned capacity);

// Zero-based position includes LF. Mask values 1..3 select reveal colors.
// The last character settles at position length+1. Null mask measures only.
TS_API bool ts_briefing(const char* map, unsigned position, unsigned char* mask,
                        unsigned capacity, unsigned* width, unsigned* height, unsigned* length);

// Use uppercase catalog keys. Supply a map stem or nullptr for global labels.
// TIP/ takes an exact CP1252 English unit name and uses a campaign map or SKIRMISH.
// A null destination measures the full layout. The caller owns the 8-bit mask.
TS_API bool ts_render(const char* map, const char* key, unsigned reveal,
                      unsigned char* mask, unsigned capacity, unsigned* width, unsigned* height);
