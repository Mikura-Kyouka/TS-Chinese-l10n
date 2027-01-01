#pragma once
#include "detours/detours.h"

namespace mission_start { static void prepare() noexcept; }

// The private root preview uses a separate startup manifest and Chinese cwd.
// Only the Chinese root launch selects a private Language.dll.
namespace ts_files {
static char game[MAX_PATH], sun[MAX_PATH];
static auto openFile = CreateFileA;
static auto attributes = GetFileAttributesA;
static auto first = FindFirstFileA;
static auto next = FindNextFileA;
static auto closeSearch = FindClose;
static auto changeDirectory = SetCurrentDirectoryA;
static auto loadLanguage = LoadLibraryA;
static char language[MAX_PATH];
static bool rootLayout = false;

static HMODULE WINAPI languageForGame(LPCSTR name) {
    return loadLanguage(name && !_stricmp(name,"Language.dll") ? language : name);
}

static bool same(const char* a, const char* b) { return _stricmp(a,b) == 0; }
static bool setting(const char* n) { return same(n,"SUN.INI") || same(n,"KEYBOARD.INI"); }
static bool shared(const char* n) {
    const char* dot = strrchr(n,'.');
    if (!dot) return false;
    if (same(dot,".mix"))
        return !same(n,"expand99.mix") && !same(n,"ecache98.mix") && !same(n,"ecache99.mix");
    return same(dot,".map") || same(dot,".vqa") || same(dot,".tlb") ||
        same(dot,".016") || same(dot,".256") || same(dot,".dsk") ||
        same(n,"SUN.LCF") || same(n,"GAME.ICD") || setting(n);
}

static const char* localName(const char* path, char (&full)[MAX_PATH]) {
    char* name = nullptr;
    if (!path || !*path) return nullptr;
    DWORD len = GetFullPathNameA(path,MAX_PATH,full,&name);
    if (!len || len >= MAX_PATH || !name || name-full != int(strlen(game)) ||
        _strnicmp(full,game,strlen(game)) || strchr(name,':')) return nullptr;
    return name;
}

static bool join(char (&result)[MAX_PATH], const char* name) {
    size_t n = strlen(sun);
    if (n+strlen(name) >= MAX_PATH) return false;
    memcpy(result,sun,n);
    strcpy_s(result+n,MAX_PATH-n,name);
    return true;
}

static LPCSTR route(LPCSTR path, char (&result)[MAX_PATH], bool writing) {
    char full[MAX_PATH];
    const char* name = localName(path,full);
    // The first surface unlock can occur inside the logo movie. The engine
    // opens the base archive and campaign catalog before starting playback.
    if (!writing && name && (same(name,"TIBSUN.MIX") || same(name,"BATTLE.INI")))
        mission_start::prepare();
    if (!name || !shared(name) || !join(result,name)) return path;
    if (setting(name)) return result;
    if (writing || attributes(path) != INVALID_FILE_ATTRIBUTES) return path;
    return result;
}

static HANDLE WINAPI open(LPCSTR path, DWORD access, DWORD share, LPSECURITY_ATTRIBUTES security,
                          DWORD creation, DWORD flags, HANDLE pattern) {
    char result[MAX_PATH];
    bool writing = creation != OPEN_EXISTING || (access & (GENERIC_WRITE|GENERIC_ALL|DELETE|
        FILE_WRITE_DATA|FILE_APPEND_DATA|FILE_WRITE_ATTRIBUTES|FILE_WRITE_EA|WRITE_DAC|WRITE_OWNER)) ||
        (flags & FILE_FLAG_DELETE_ON_CLOSE);
    return openFile(route(path,result,writing),access,share,security,creation,flags,pattern);
}

static DWORD WINAPI attr(LPCSTR path) {
    char result[MAX_PATH];
    return attributes(route(path,result,false));
}

// A wildcard search sees local overlays first, followed by eligible EA files.
// Keep the real search handle as the caller's handle until FindClose.
struct Search { HANDLE local, base; WIN32_FIND_DATAA pending; Search* following; };
static SRWLOCK lock = SRWLOCK_INIT;
static Search* searches = nullptr;

static bool eligible(const WIN32_FIND_DATAA& item) {
    if ((item.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY) || !shared(item.cFileName)) return false;
    char path[MAX_PATH];
    if (strlen(game)+strlen(item.cFileName) >= MAX_PATH) return false;
    strcpy_s(path,game);
    strcat_s(path,item.cFileName);
    return attributes(path) == INVALID_FILE_ATTRIBUTES;
}

static HANDLE WINAPI begin(LPCSTR path, LPWIN32_FIND_DATAA data) {
    char full[MAX_PATH], pattern[MAX_PATH];
    const char* name = localName(path,full);
    if (!name || !strpbrk(name,"*?") || !join(pattern,name))
        return first(route(path,pattern,false),data);
    HANDLE local = first(path,data);
    WIN32_FIND_DATAA item{};
    HANDLE base = first(pattern,&item);
    if (base == INVALID_HANDLE_VALUE) return local;
    while (!eligible(item)) {
        if (!next(base,&item)) { closeSearch(base); return local; }
    }
    auto node = static_cast<Search*>(HeapAlloc(GetProcessHeap(),HEAP_ZERO_MEMORY,sizeof(Search)));
    if (!node) { closeSearch(base); return local; }
    node->base = base;
    if (local == INVALID_HANDLE_VALUE) {
        *data = item;
        local = base;
    } else node->pending = item;
    node->local = local;
    AcquireSRWLockExclusive(&lock);
    node->following = searches;
    searches = node;
    ReleaseSRWLockExclusive(&lock);
    return local;
}

static BOOL WINAPI advance(HANDLE handle, LPWIN32_FIND_DATAA data) {
    AcquireSRWLockExclusive(&lock);
    Search* node = searches;
    while (node && node->local != handle) node = node->following;
    if (!node) {
        ReleaseSRWLockExclusive(&lock);
        return next(handle,data);
    }
    BOOL ok = FALSE;
    if (node->pending.cFileName[0]) {
        if (!next(handle,data)) {
            *data = node->pending;
            node->pending.cFileName[0] = 0;
        }
        ok = TRUE;
    } else {
        do { ok = next(node->base,data); } while (ok && !eligible(*data));
    }
    ReleaseSRWLockExclusive(&lock);
    return ok;
}

static BOOL WINAPI finish(HANDLE handle) {
    AcquireSRWLockExclusive(&lock);
    Search** link = &searches;
    while (*link && (*link)->local != handle) link = &(*link)->following;
    auto node = *link;
    if (node) *link = node->following;
    ReleaseSRWLockExclusive(&lock);
    if (node) {
        if (node->base != handle) closeSearch(node->base);
        HeapFree(GetProcessHeap(),0,node);
    }
    return closeSearch(handle);
}

// EA resets its working directory to the executable folder. Preserve the
// private overlay for that exact folder only, including a trailing slash.
static BOOL WINAPI selectDirectory(LPCSTR path) {
    char full[MAX_PATH];
    DWORD n = path && *path ? GetFullPathNameA(path,MAX_PATH,full,nullptr) : 0;
    if (n && n < MAX_PATH) {
        if (full[n-1] == '\\') --n;
        if (n+1 == strlen(sun) && !_strnicmp(full,sun,n))
            return changeDirectory(game);
    }
    return changeDirectory(path);
}

static bool mount() {
    char exe[MAX_PATH];
    DWORD n = GetModuleFileNameA(nullptr,exe,MAX_PATH);
    if (!n || n >= MAX_PATH) return false;
    char* file = strrchr(exe,'\\');
    if (!file || !same(file+1,"Game.exe")) return false;
    file[1] = 0;
    char manifest[MAX_PATH];
    if (strlen(exe)+sizeof("TS-Chinese\\TS-Chinese.manifest") <= MAX_PATH) {
        strcpy_s(manifest,exe);
        strcat_s(manifest,"TS-Chinese\\TS-Chinese.manifest");
        rootLayout = attributes(manifest) != INVALID_FILE_ATTRIBUTES;
    }
    char mode[8]{};
    DWORD size = GetEnvironmentVariableA("TS_CHINESE_REDIRECT",mode,sizeof(mode));
    if (!size || size >= sizeof(mode)) return false;
    if (same(mode,"root")) {
        if (!rootLayout) return false;
        strcpy_s(sun,exe);
        if (!join(game,"TS-Chinese\\")) return false;
        if (!join(language,"TS-Chinese\\Language.dll")) return false;
        char cwd[MAX_PATH];
        DWORD length = GetFullPathNameA(".\\",MAX_PATH,cwd,nullptr);
        if (!length || length >= MAX_PATH || !same(cwd,game)) return false;
    } else {
        if (rootLayout || !same(mode,"1")) return false;
        const char suffix[] = "TS-Chinese\\game\\";
        size_t length = strlen(exe);
        if (length <= strlen(suffix) || !same(exe+length-strlen(suffix),suffix)) return false;
        strcpy_s(game,exe);
        exe[length-strlen(suffix)] = 0;
        strcpy_s(sun,exe);
    }
    if (DetourTransactionBegin() != NO_ERROR) return false;
    if (DetourUpdateThread(GetCurrentThread()) != NO_ERROR ||
        DetourAttach(reinterpret_cast<PVOID*>(&keyboard_help::setItem),
                     reinterpret_cast<PVOID>(keyboard_help::item)) ||
        DetourAttach(reinterpret_cast<PVOID*>(&keyboard_help::setText),
                     reinterpret_cast<PVOID>(keyboard_help::caption)) ||
        (rootLayout && DetourAttach(reinterpret_cast<PVOID*>(&loadLanguage),
                                    reinterpret_cast<PVOID>(languageForGame))) ||
        (same(mode,"root") && DetourAttach(reinterpret_cast<PVOID*>(&changeDirectory),
                                           reinterpret_cast<PVOID>(selectDirectory))) ||
        DetourAttach(reinterpret_cast<PVOID*>(&openFile),reinterpret_cast<PVOID>(open)) ||
        DetourAttach(reinterpret_cast<PVOID*>(&attributes),reinterpret_cast<PVOID>(attr)) ||
        DetourAttach(reinterpret_cast<PVOID*>(&first),reinterpret_cast<PVOID>(begin)) ||
        DetourAttach(reinterpret_cast<PVOID*>(&next),reinterpret_cast<PVOID>(advance)) ||
        DetourAttach(reinterpret_cast<PVOID*>(&closeSearch),reinterpret_cast<PVOID>(finish))) {
        DetourTransactionAbort();
        return false;
    }
    return DetourTransactionCommit() == NO_ERROR;
}
static const bool mounted = mount();
}
