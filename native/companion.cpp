#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#define UNICODE
#include <windows.h>
#include <bcrypt.h>
#include <algorithm>
#include <cstdio>
#include <cstring>
#include <filesystem>
#include <string>
#include <vector>
#include "renderer.h"
#include "subtitles.h"

namespace fs = std::filesystem;

static bool supported(HANDLE file) {
    std::vector<BYTE> bytes(3457296);
    LARGE_INTEGER size{};
    DWORD read = 0;
    if (!GetFileSizeEx(file, &size) || size.QuadPart != 3457296 ||
        !ReadFile(file, bytes.data(), DWORD(bytes.size()), &read, nullptr) ||
        read != bytes.size()) return false;
    BCRYPT_ALG_HANDLE algorithm{};
    if (BCryptOpenAlgorithmProvider(&algorithm, BCRYPT_SHA256_ALGORITHM, nullptr, 0)) return false;
    BYTE hash[32]{};
    auto status = BCryptHash(algorithm, nullptr, 0, bytes.data(), read, hash, sizeof(hash));
    BCryptCloseAlgorithmProvider(algorithm, 0);
    if (status) return false;
    char hex[65]{};
    for (int i = 0; i < 32; ++i) std::snprintf(hex + i*2, 3, "%02x", hash[i]);
    return !std::strcmp(hex, "314b9a18de277064c3234493e309384b44691cc9be5a89fa68448af166852283");
}

// English 2.03 only. The campaign INI lookup uses Scenario + 0x800.
static std::string scenario(HANDLE game) {
    DWORD base = 0;
    char name[16]{};
    if (!ReadProcessMemory(game, reinterpret_cast<void*>(0x7e2438), &base, sizeof(base), nullptr)
        || !base || base > 0x7ffff000 ||
        !ReadProcessMemory(game, reinterpret_cast<void*>(base + 0x800), name, sizeof(name), nullptr)
        || !std::memchr(name, 0, sizeof(name))) return {};
    std::string id(name);
    for (char& c : id) if (c >= 'a' && c <= 'z') c = char(c - 'a' + 'A');
    if (id.size() < 5 || id.compare(id.size()-4, 4, ".MAP")) return {};
    id.resize(id.size()-4);
    unsigned w, h;
    return ts_render(id.c_str(), "BRIEF", 0, nullptr, 0, &w, &h) ? id : std::string{};
}

struct Label {
    unsigned w{}, h{};
    std::vector<DWORD> pixels;
    void load(const char* id, const char* key, DWORD ink) {
        ts_render(id, key, ~0u, nullptr, 0, &w, &h);
        std::vector<unsigned char> mask(w*h);
        ts_render(id, key, ~0u, mask.data(), w*h, &w, &h);
        pixels.resize(w*h);
        for (unsigned i = 0; i < w*h; ++i) pixels[i] = mask[i] ? ink : 0;
    }
    void paint(HDC dc, int x, int y, int scale) const {
        BITMAPINFO bmp{};
        bmp.bmiHeader.biSize = sizeof(BITMAPINFOHEADER);
        bmp.bmiHeader.biWidth = LONG(w);
        bmp.bmiHeader.biHeight = -LONG(h);
        bmp.bmiHeader.biPlanes = 1;
        bmp.bmiHeader.biBitCount = 32;
        StretchDIBits(dc, x, y, int(w)*scale, int(h)*scale, 0, 0, w, h,
                      pixels.data(), &bmp, DIB_RGB_COLORS, SRCCOPY);
    }
};

static const Cue* active_caption(HANDLE game) {
    DWORD player = 0, movie = 0;
    struct { unsigned frame, frames; } clock{};
    if (!ReadProcessMemory(game, reinterpret_cast<void*>(0x806e1c), &player, 4, nullptr)
        || !player || player > 0x7ffff000 ||
        !ReadProcessMemory(game, reinterpret_cast<void*>(player), &movie, 4, nullptr)
        || !movie || movie > 0x7ffff000 ||
        !ReadProcessMemory(game, reinterpret_cast<void*>(movie + 0x4f8), &clock, sizeof(clock), nullptr))
        return nullptr;
    static unsigned last = 0;
    if (clock.frames != last) {
        struct Layout {
            DWORD decoder, flags, surface;
            DWORD reserved[6];
            RECT source, target; // x, y, width, height
        } layout{};
        DWORD info[9]{};
        if (ReadProcessMemory(game, reinterpret_cast<void*>(player), &layout, sizeof(layout), nullptr)
            && layout.decoder == movie && layout.surface && layout.surface < 0x7ffff000
            && ReadProcessMemory(game, reinterpret_cast<void*>(layout.surface), info, sizeof(info), nullptr)) {
            const auto& a = layout.source;
            const auto& b = layout.target;
            std::printf("Movie surface %lux%lu %lu bytes/pixel, source %ld,%ld %ldx%ld, target %ld,%ld %ldx%ld\n",
                        info[1], info[2], info[4], a.left, a.top, a.right, a.bottom,
                        b.left, b.top, b.right, b.bottom);
            // English 2.03 surface pitch accessor reads the descriptor at +0x20.
            DWORD desc[26]{};
            if (info[0] == 0x6cfe3c && info[8] && info[8] < 0x7ffff000 &&
                ReadProcessMemory(game, reinterpret_cast<void*>(info[8]), desc, sizeof(desc), nullptr)
                && desc[0] >= sizeof(desc) && desc[18] == 32)
                std::printf("Movie pitch %lu, bits %lu, RGB masks %lx/%lx/%lx\n",
                            desc[4], desc[21], desc[22], desc[23], desc[24]);
        }
        last = clock.frames;
        std::printf("Movie: %u frames, current %u\n", last, clock.frame);
        std::fflush(stdout);
    }
    return caption_at(clock.frames, clock.frame);
}

static Label title, body, caption;
static const Cue* active = nullptr;
static bool present(HWND window, POINT origin, SIZE size, int scale) {
    HDC screen = GetDC(nullptr);
    HDC dc = CreateCompatibleDC(screen);
    auto surface = CreateCompatibleBitmap(screen, size.cx, size.cy);
    auto old = SelectObject(dc, surface);
    PatBlt(dc, 0, 0, size.cx, size.cy, BLACKNESS);
    if (active) {
        caption.paint(dc, 8*scale, 4*scale, scale);
    } else if (title.w) {
        title.paint(dc, 16*scale, 12*scale, scale);
        body.paint(dc, 16*scale, 36*scale, scale);
    }
    POINT source{};
    BLENDFUNCTION blend{AC_SRC_OVER, 0, 255, 0};
    bool ok = surface && old && UpdateLayeredWindow(window, screen, &origin, &size,
        dc, &source, 0, &blend, ULW_ALPHA);
    if (!ok) std::fprintf(stderr, "Overlay upload failed: %lu\n", GetLastError());
    SelectObject(dc, old);
    DeleteObject(surface);
    DeleteDC(dc);
    ReleaseDC(nullptr, screen);
    return ok;
}

// Optional diagnostic. Compare only the caption rectangle, never save pixels.
static void verify_caption(POINT pos, SIZE size, int zoom) {
    BITMAPINFO info{};
    info.bmiHeader.biSize = sizeof(BITMAPINFOHEADER);
    info.bmiHeader.biWidth = size.cx;
    info.bmiHeader.biHeight = -size.cy;
    info.bmiHeader.biPlanes = 1;
    info.bmiHeader.biBitCount = 32;
    HDC screen = GetDC(nullptr);
    HDC dc = CreateCompatibleDC(screen);
    void* data = nullptr;
    auto image = CreateDIBSection(screen, &info, DIB_RGB_COLORS, &data, nullptr, 0);
    auto old = SelectObject(dc, image);
    if (data && old && BitBlt(dc, 0, 0, size.cx, size.cy, screen, pos.x, pos.y,
                             SRCCOPY | CAPTUREBLT)) {
        GdiFlush();
        unsigned ink = 0, found = 0, extra = 0;
        for (unsigned y = 0; y < caption.h; ++y) {
            for (unsigned x = 0; x < caption.w; ++x) {
                auto at = ((y+4)*zoom + zoom/2)*size.cx + (x+8)*zoom + zoom/2;
                auto rgb = static_cast<DWORD*>(data)[at] & 0xffffff;
                if (caption.pixels[y*caption.w+x]) {
                    ++ink;
                    if (rgb == 0xffffff) ++found;
                } else if (rgb) ++extra;
            }
        }
        std::printf("Desktop %s ink %u/%u, nonblack background %u\n",
                    active->key, found, ink, extra);
        std::fflush(stdout);
    } else std::fprintf(stderr, "Desktop check failed\n");
    SelectObject(dc, old);
    DeleteObject(image);
    DeleteDC(dc);
    ReleaseDC(nullptr, screen);
}

int wmain(int argc, wchar_t** argv) {
    bool verify = argc == 3 && !std::wcscmp(argv[2], L"--verify-captions");
    if (argc != 2 && !verify) return 1;
    auto dir = fs::absolute(argv[1]);
    auto exe = dir / L"Game.exe";
    HANDLE file = CreateFile(exe.c_str(), GENERIC_READ, FILE_SHARE_READ, nullptr,
                             OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, nullptr);
    if (file == INVALID_HANDLE_VALUE) return 2;
    bool ok = supported(file);
    if (!ok) { CloseHandle(file); return 3; }
    SetProcessDPIAware();
    WNDCLASS wc{};
    wc.lpfnWndProc = DefWindowProc;
    wc.hInstance = GetModuleHandle(nullptr);
    wc.lpszClassName = L"TSChineseBriefing";
    if (!RegisterClass(&wc)) return 4;
    auto overlay = CreateWindowEx(WS_EX_NOACTIVATE | WS_EX_TOOLWINDOW | WS_EX_LAYERED |
        WS_EX_TRANSPARENT, wc.lpszClassName, L"TS Chinese Briefing", WS_POPUP,
        0, 0, 0, 0, nullptr, nullptr, wc.hInstance, nullptr);
    if (!overlay) return 5;
    STARTUPINFO si{};
    si.cb = sizeof(si);
    PROCESS_INFORMATION pi{};
    ok = CreateProcess(exe.c_str(), nullptr, nullptr, nullptr, FALSE, 0, nullptr,
                       dir.c_str(), &si, &pi) != FALSE;
    CloseHandle(file);
    if (!ok) return 6;
    CloseHandle(pi.hThread);
    bool bound = false, visible = false;
    int scale = 0;
    int pending = 0;
    bool initialized = false;
    std::string current;
    while (WaitForSingleObject(pi.hProcess, 25) == WAIT_TIMEOUT) {
        auto window = GetForegroundWindow();
        DWORD pid = 0;
        GetWindowThreadProcessId(window, &pid);
        auto id = pid == pi.dwProcessId ? scenario(pi.hProcess) : std::string{};
        auto cue = pid == pi.dwProcessId ? active_caption(pi.hProcess) : nullptr;
        // Establish the layer while the game starts, before the first movie cue.
        if (!initialized && pid == pi.dwProcessId && !cue) {
            POINT origin{};
            ClientToScreen(window, &origin);
            SIZE size{1, 1};
            if (present(overlay, origin, size, 1)) {
                initialized = SetWindowPos(overlay, HWND_TOPMOST, origin.x, origin.y, 0, 0,
                    SWP_SHOWWINDOW | SWP_NOACTIVATE | SWP_NOSIZE) != FALSE;
                if (initialized) continue;
            }
        }
        const bool changed = cue != active;
        if (changed) {
            active = cue;
            if (active) {
                caption.load(nullptr, active->key, 0xffffff);
                std::printf("Caption %s [%u,%u)\n", active->key, active->start, active->stop);
                std::fflush(stdout);
            }
        }
        if (id != current) {
            visible = false;
            ShowWindow(overlay, SW_HIDE);
            if (bound) UnregisterHotKey(overlay, 1);
            bound = false;
            current = id;
            if (!id.empty()) {
                title.load(id.c_str(), "TITLE", 0xffd979);
                body.load(id.c_str(), "BRIEF", id.find("NOD") != std::string::npos ?
                          0xff6961 : 0x55ed93);
                bound = RegisterHotKey(overlay, 1, MOD_CONTROL | MOD_SHIFT | MOD_NOREPEAT, 'B') != FALSE;
                std::printf("Campaign %s, shortcut %s\n", id.c_str(), bound ? "ready" : "unavailable");
                std::fflush(stdout);
            }
        }
        MSG msg{};
        while (PeekMessage(&msg, nullptr, 0, 0, PM_REMOVE)) {
            if (msg.message == WM_HOTKEY && bound) visible = !visible;
            else DispatchMessage(&msg);
        }
        if (!visible && !active) {
            if (IsWindowVisible(overlay)) ShowWindow(overlay, SW_HIDE);
            continue;
        }
        RECT rect{};
        GetClientRect(window, &rect);
        POINT origin{};
        ClientToScreen(window, &origin);
        int w = int(std::max(title.w, body.w)) + 32, h = int(body.h) + 48;
        if (active) { w = int(caption.w) + 16; h = int(caption.h) + 8; }
        int fit = std::min(int(rect.right)/w, int(rect.bottom)/h);
        if (fit < 1) { ShowWindow(overlay, SW_HIDE); continue; }
        int next = std::min(fit, 3);
        if (active) next = std::min(next, std::max(1, int(rect.bottom)/360));
        // 640x400 movie centered within the preview's 1920x1080 game surface.
        int y = active ? std::min(int(rect.bottom)*9/10-h*next,
                                  int(rect.bottom)/2 + int(rect.bottom)*200/1080 + 4*next)
                       : (int(rect.bottom)-h*next)/2;
        POINT pos{origin.x + (rect.right-w*next)/2, origin.y + y};
        SIZE size{w*next, h*next};
        if (changed || next != scale || !IsWindowVisible(overlay)) {
            if (!present(overlay, pos, size, next)) {
                ShowWindow(overlay, SW_HIDE);
                continue;
            }
            scale = next;
            pending = verify && active ? 5 : 0;
            std::printf("Panel %ldx%ld at %ld,%ld\n", size.cx, size.cy, pos.x, pos.y);
            std::fflush(stdout);
        }
        if (!SetWindowPos(overlay, HWND_TOPMOST, pos.x, pos.y, 0, 0,
                          SWP_SHOWWINDOW | SWP_NOACTIVATE | SWP_NOSIZE))
            std::fprintf(stderr, "Panel placement failed: %lu\n", GetLastError());
        if (active && pending && !--pending) verify_caption(pos, size, scale);
    }
    CloseHandle(pi.hProcess);
    DestroyWindow(overlay);
    return 0;
}
