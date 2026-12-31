// Standalone fixture. Run only in a generated directory with synthetic resources.
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <ddraw.h>
#include <cstdio>
#include <cstring>

static void require(bool ok, const char* step) {
    if (!ok) {
        std::fprintf(stderr, "%s failed (Windows error %lu)\n", step, GetLastError());
        ExitProcess(1);
    }
}
static bool read(const char* name, char expected) {
    HANDLE f = CreateFileA(name,GENERIC_READ,FILE_SHARE_READ,nullptr,OPEN_EXISTING,0,nullptr);
    if (f == INVALID_HANDLE_VALUE) return false;
    char got = 0;
    DWORD count = 0;
    bool ok = ReadFile(f,&got,1,&count,nullptr) && count == 1 && got == expected;
    CloseHandle(f);
    return ok;
}
static void checkKeyboardHelp() {
    HWND dialog = CreateWindowA("STATIC","",WS_POPUP,0,0,504,338,nullptr,nullptr,nullptr,nullptr);
    require(dialog != nullptr,"test dialog");
    const int controls[] = {1223,1224,1231};
    for (int id : controls)
        require(CreateWindowA("STATIC","",WS_CHILD,0,0,180,50,dialog,
                              reinterpret_cast<HMENU>(INT_PTR(id)),nullptr,nullptr) != nullptr,"test static");
    HWND help = CreateWindowA("LISTBOX","",0x50004150,0,0,190,63,dialog,
                              reinterpret_cast<HMENU>(1227),nullptr,nullptr);
    require(help && SetDlgItemTextA(dialog,1227,"abcdefghijklmnopqrstuvwxyz0123456789"),
            "set help");
    require(SendMessageA(help,LB_GETCOUNT,0,0)==2,"wrapped help");
    require(SetWindowTextA(help,"next") && SendMessageA(help,LB_GETCOUNT,0,0)==1,
            "replace help");
    require(SetWindowTextA(help,"") && SendMessageA(help,LB_GETCOUNT,0,0)==0,"clear help");
    DestroyWindow(dialog);
}
int main() {
    // Force the same startup import as the EA executable.
    auto volatile create = &DirectDrawCreate;
    require(create && GetModuleHandleW(L"ddraw.dll"),"static driver import");
    char mode[8]{};
    DWORD length = GetEnvironmentVariableA("TS_CHINESE_REDIRECT",mode,sizeof(mode));
    bool root = length == 4 && !strcmp(mode,"root");
    if (root || !length) {
        char expected[MAX_PATH]{}, loaded[MAX_PATH]{};
        HMODULE library = LoadLibraryA("Language.dll");
        require(library && GetModuleFileNameA(library,loaded,MAX_PATH) &&
                GetFullPathNameA("Language.dll",MAX_PATH,expected,nullptr) &&
                !_stricmp(loaded,expected),"language selection");
        if (!root) {
            require(!read("expand99.mix",'C') && read("example.sav",'E'),"English isolation");
            char expectedSetting = GetFileAttributesA("TS-Chinese\\example.sav") ==
                INVALID_FILE_ATTRIBUTES ? 'E' : 'S';
            require(read("SUN.INI",expectedSetting),"English settings across launches");
            std::puts("English resource selection passed");
            return 0;
        }
        char exe[MAX_PATH]{};
        DWORD len = GetModuleFileNameA(nullptr,exe,MAX_PATH);
        require(len && len < MAX_PATH && strrchr(exe,'\\'), "root executable");
        *strrchr(exe,'\\') = 0;
        require(SetCurrentDirectoryA(exe),"return to executable directory");
        require(read("expand99.mix",'C'),"private archive after directory reset");
        require(read("ecache99.mix",'C') && read("MISSION.INI",'C'),"dialog and mission overlay");
        require(CreateDirectoryA("other",nullptr) && SetCurrentDirectoryA("other"),
                "unrelated directory");
        require(!read("expand99.mix",'C'),"unrelated directory kept");
        require(SetCurrentDirectoryA("..\\..\\") && read("expand99.mix",'C'),
                "relative return to root with separator");
        checkKeyboardHelp();
    }
    require(read("SUN.INI",'E'),"shared settings");
    require(read(".\\MOVIES01.MIX",'E'),"movie");
    require(read("fsnod01.map",'E'),"loose map");
    require(read("expand99.mix",'C'),"private archive");
    if (!root) require(read("Language.dll",'C'),"private language");
    require(!read("example.sav",'E'),"save isolation");
    require(!read("test.dll",'E'),"DLL isolation");
    require(GetFileAttributesA("movies01.mix") != INVALID_FILE_ATTRIBUTES,"archive attributes");
    char full[MAX_PATH];
    require(GetFullPathNameA("MOVIES01.MIX",MAX_PATH,full,nullptr) < MAX_PATH && read(full,'E'),"absolute");
    WIN32_FIND_DATAA item{};
    for (int k = 0; k < 3; ++k) {
        HANDLE search = FindFirstFileA("expand*.mix",&item);
        require(search != INVALID_HANDLE_VALUE,"wildcard");
        int found = 0;
        do {
            if (!_stricmp(item.cFileName,"expand99.mix")) found += 1;
            if (!_stricmp(item.cFileName,"expand01.mix")) found += 2;
        } while (FindNextFileA(search,&item));
        require(FindClose(search) && found == 3,"merged overlays");
    }
    HANDLE f = CreateFileA("SUN.INI",GENERIC_WRITE,0,nullptr,OPEN_EXISTING,0,nullptr);
    DWORD size = 0;
    require(f != INVALID_HANDLE_VALUE && WriteFile(f,"S",1,&size,nullptr) && size == 1,"shared write");
    CloseHandle(f);
    require(read("SUN.INI",'S'),"settings readback");
    if (root) {
        f = CreateFileA("example.sav",GENERIC_WRITE,0,nullptr,CREATE_NEW,0,nullptr);
        require(f != INVALID_HANDLE_VALUE && WriteFile(f,"C",1,&size,nullptr) && size == 1,
                "private save creation");
        CloseHandle(f);
        require(read("example.sav",'C'),"private save readback");
    }
    f = CreateFileA("MOVIES01.MIX",GENERIC_WRITE,0,nullptr,OPEN_EXISTING,0,nullptr);
    require(f == INVALID_HANDLE_VALUE,"no shared archive writes");
    std::puts("Runtime routing passed with synthetic English and Chinese resources");
}
