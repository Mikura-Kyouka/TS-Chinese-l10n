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

int main() {
    // Retain a static import without creating a surface.
    auto volatile factory = &DirectDrawCreate;
    if (!factory || !show(L"static", GetModuleHandleW(L"ddraw.dll"))) return 1;
    if (!show(L"bare", LoadLibraryA("Language.dll"))) return 2;
    if (!show(L"relative", LoadLibraryA(".\\Language.dll"))) return 3;
    wchar_t full[MAX_PATH];
    DWORD length = GetFullPathNameW(L"Language.dll", MAX_PATH, full, nullptr);
    if (!length || length >= MAX_PATH || !show(L"absolute", LoadLibraryW(full))) return 4;
    return 0;
}
