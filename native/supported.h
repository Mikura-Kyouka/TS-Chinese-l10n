#pragma once
#include <windows.h>
#include <bcrypt.h>
#include <cstdio>
#include <cstring>
#include <vector>

static bool supported(HANDLE file, bool eaFreeware = false) {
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
    const char* expected = eaFreeware
        ? "bb26c4c7ad134a6f21f936f11f128816b2489a1917ecb0aa0e302ca31e1c86d5"
        : "314b9a18de277064c3234493e309384b44691cc9be5a89fa68448af166852283";
    return !std::strcmp(hex, expected);
}
