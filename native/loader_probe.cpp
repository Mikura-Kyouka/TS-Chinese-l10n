// Synthetic x86 host. Never run in an installation.
#include <windows.h>
#include <ddraw.h>
#include <cwchar>

static bool show(const wchar_t* label, HMODULE module) {
    wchar_t path[MAX_PATH];
    DWORD count = module ? GetModuleFileNameW(module, path, MAX_PATH) : 0;
    if (!count || count >= MAX_PATH) return false;
    std::wprintf(L"%ls=%ls\n", label, path);
    return true;
}

#pragma comment(lib, "ole32.lib")
#pragma comment(lib, "user32.lib")
static const GUID clsid = {0x1440ad10, 0x6aa8, 0x11d1, {0xb6,0xf9,0,0xa0,0x24,0xdd,0xaf,0xd1}};

static bool mapped() {
    ACTCTX_SECTION_KEYED_DATA data{};
    data.cbSize = sizeof(data);
    return FindActCtxSectionGuid(0, nullptr, ACTIVATION_CONTEXT_SECTION_COM_SERVER_REDIRECTION,
                                 &clsid, &data) != FALSE;
}

int wmain(int argc, wchar_t** argv) {
    std::wprintf(L"manifest=%d\n", mapped());
    // Retain a static import without creating a surface.
    auto volatile factory = &DirectDrawCreate;
    if (!factory || !show(L"static", GetModuleHandleW(L"ddraw.dll"))) return 1;
    HMODULE english = LoadLibraryA("Language.dll");
    if (!show(L"bare", english)) return 2;
    if (!show(L"relative", LoadLibraryA(".\\Language.dll"))) return 3;
    wchar_t full[MAX_PATH];
    DWORD length = GetFullPathNameW(L"Language.dll", MAX_PATH, full, nullptr);
    if (!length || length >= MAX_PATH) return 4;
    HMODULE language = LoadLibraryW(full);
    if (!show(L"absolute", language)) return 4;
    if (argc == 3 || argc == 4) {
        HMODULE renderer = LoadLibraryExW(argv[1], nullptr, LOAD_WITH_ALTERED_SEARCH_PATH);
        if (!show(L"private", renderer)) return 5;
        auto custom = reinterpret_cast<decltype(&DirectDrawCreate)>(
            GetProcAddress(renderer, "DirectDrawCreate"));
        if (!custom || custom == factory) return 6;
        std::wprintf(L"distinct=1\n");
        ACTCTXW spec{};
        spec.cbSize = sizeof(spec);
        spec.lpSource = argv[2];
        spec.dwFlags = ACTCTX_FLAG_RESOURCE_NAME_VALID;
        spec.lpResourceName = MAKEINTRESOURCEW(2);
        HANDLE context = CreateActCtxW(&spec);
        if (context == INVALID_HANDLE_VALUE) return 7;
        ULONG_PTR cookie = 0;
        if (!ActivateActCtx(context, &cookie)) return 8;
        bool inside = mapped();
        if (inside && argc == 4 && !std::wcscmp(argv[3], L"--resources")) {
            wchar_t en[128]{}, zh[128]{};
            if (!LoadStringW(english, 166, en, 128) || !LoadStringW(language, 166, zh, 128)
                || !std::wcscmp(en, zh) || std::wcscmp(zh, L"\u7a7a\u4f4d")) return 11;
            if (FAILED(CoInitialize(nullptr))) return 12;
            IUnknown* instance = nullptr;
            HRESULT hr = CoCreateInstance(clsid, nullptr, CLSCTX_INPROC_SERVER, IID_PPV_ARGS(&instance));
            if (FAILED(hr) || !show(L"com", GetModuleHandleW(L"blowfish.dll"))) return 13;
            instance->Release();
            CoUninitialize();
            std::wprintf(L"resources=1\n");
        }
        if (!DeactivateActCtx(0, cookie)) return 9;
        ReleaseActCtx(context);
        if (!inside || mapped()) return 10;
        std::wprintf(L"scoped=1\n");
    }
    return 0;
}
