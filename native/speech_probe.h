#pragma once
// Disposable EA 2.03 campaign previews only. Observe transitions without
// calling the game's blocking DirectSound query or reading any audio data.
namespace speech_probe {
struct State { int pending, current; };

static void tick() {
    static State previous{-2, -2};
    static int lastMask = -1;
    State now{}, after{};
    if (!sample(0x712610, now) || now.current < -1 || now.current >= 575 ||
        now.pending < -1 || now.pending >= 575) return;
    int mask = 0;
    if (now.current >= 0) {
        DWORD buffer = 0;
        int cached = -1;
        if (!sample(0x80fc88, cached) || cached != now.current ||
            !sample(0x80fc9c, buffer) || !buffer) return;
        // 0x488730 matches the sample pointer against five channel records.
        // 0x488640 also checks DirectSound. These two bits are hints only.
        for (int i = 0; i < 5; ++i) {
            const DWORD base = 0x7a2448 + 0xa8*i;
            DWORD pointer = 0;
            WORD flags = 0;
            if (!sample(base+0x24, pointer)) return;
            if (pointer != buffer) continue;
            if (!sample(base+0x1c, flags)) return;
            if (flags & 0xff) mask |= 1 << i;
            if (flags >> 8) mask |= 1 << (5+i);
        }
        if (!sample(0x712610, after) || now.pending != after.pending ||
            now.current != after.current) return;
    }
    if (now.pending == previous.pending && now.current == previous.current && mask == lastMask)
        return;
    FILE* file = nullptr;
    if (!fopen_s(&file, "speech-probe.tsv", "a")) {
        std::fprintf(file, "%llu\t%d\t%d\t%d\n", GetTickCount64(), now.pending, now.current, mask);
        std::fclose(file);
        previous = now;
        lastMask = mask;
    }
}
}
