#pragma once

// Dialog 163 uses the game's native CP936 list renderer for command names.
// Give the read-only help field the same text path and keep the dialog's z-order.
namespace keyboard_help {
static auto setItem = SetDlgItemTextA;
static auto setText = SetWindowTextA;

static bool update(HWND child, LPCSTR text) {
    if (!child || GetDlgCtrlID(child) != 1227) return false;
    HWND parent = GetParent(child);
    char name[32];
    if (!parent || !GetDlgItem(parent,1223) || !GetDlgItem(parent,1224) ||
        !GetDlgItem(parent,1231) || !GetClassNameA(child,name,sizeof(name)) ||
        _stricmp(name,"ListBox")) return false;
    SendMessageA(child,LB_RESETCONTENT,0,0);
    while (text && *text) {
        char line[32]{};
        int n = 0;
        while (*text && *text!='\n' && *text!='\r') {
            int len = IsDBCSLeadByteEx(936,static_cast<BYTE>(*text)) && text[1] ? 2 : 1;
            if (n+len > 28) break;
            while (len--) line[n++] = *text++;
        }
        while (*text=='\r' || *text=='\n') ++text;
        if (n) SendMessageA(child,LB_ADDSTRING,0,reinterpret_cast<LPARAM>(line));
    }
    InvalidateRect(child,nullptr,TRUE);
    return true;
}
static inline BOOL WINAPI item(HWND parent, int id, LPCSTR text) {
    if (id == 1227 && update(GetDlgItem(parent,id),text)) return TRUE;
    return setItem(parent,id,text);
}
static inline BOOL WINAPI caption(HWND child, LPCSTR text) {
    if (update(child,text)) return TRUE;
    return setText(child,text);
}
}
