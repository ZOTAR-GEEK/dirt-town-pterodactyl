#include "vehicles.h"

#include <cstdint>
#include <iterator>

#include "aob.h"

namespace dt::vehicles {

namespace {
struct Site {
    const char* sig;
    int imm;    // where the number sits in the signature
    int minus;  // 1: the game compares with cap - 1
    const char* name;
};

constexpr Site kSites[] = {
    // 0xD52B62: mov rdx,[rsp+28]; cmp eax,19; lea rax,["this site has its 20 vehicles..."]; cmovg rdx,rax
    {"48 8B 54 24 28 83 F8 13 48 8D 05 ?? ?? ?? ?? 48 0F 4F D0", 7, 1, "order check"},
    // 0x1355F8E: movzx eax,[rbp+n]; mov rcx,rbp; mov dword [rbx+n],20; mov [rbx+n],al
    {"0F B6 85 ?? ?? 01 00 48 89 E9 C7 83 ?? ?? 00 00 14 00 00 00 88 83", 16, 0, "station page"},
    // 0x1357E37: cmp eax,19; jle <ok>; mov eax,1; jmp
    {"83 F8 13 0F 8E ?? ?? ?? ?? B8 01 00 00 00 E9", 2, 1, "station button"},
};
}  // namespace

bool Apply(int cap, std::string* detail, void* module) {
    if (cap < kGameCap || cap > kMaxCap) {
        *detail = "vehicle_cap must be " + std::to_string(kGameCap) + ".." + std::to_string(kMaxCap);
        return false;
    }
    if (cap == kGameCap) {
        *detail = "game default 20";
        return true;
    }
    std::uint8_t* at[std::size(kSites)] = {};
    const aob::Region text = aob::ModuleSection(module, ".text");
    for (std::size_t i = 0; i < std::size(kSites); ++i) {
        auto pat = aob::ParsePattern(kSites[i].sig);
        auto hits = aob::FindAll(text, *pat, 4);
        if (hits.size() != 1) {
            *detail = std::string("the ") + kSites[i].name + " signature matched " + std::to_string(hits.size()) +
                      " time(s); the game's 20 stays";
            return false;
        }
        at[i] = hits[0] + kSites[i].imm;
    }
    for (std::size_t i = 0; i < std::size(kSites); ++i) {
        const std::uint8_t v = std::uint8_t(cap - kSites[i].minus);
        if (!aob::WriteCode(at[i], &v, 1)) {
            while (i-- > 0) {
                const std::uint8_t old = std::uint8_t(kGameCap - kSites[i].minus);
                aob::WriteCode(at[i], &old, 1);
            }
            *detail = "VirtualProtect failed; the game's 20 stays";
            return false;
        }
    }
    *detail = std::to_string(cap) + " vehicles a site (the game: 20)";
    return true;
}

}  // namespace dt::vehicles
