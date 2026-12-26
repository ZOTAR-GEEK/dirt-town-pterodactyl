// Vehicles per site: the game (build 27535554) allows 20. Shared by the server shim and dtclient,
// because the host and the ordering player's own game both check it.
#pragma once
#include <string>

namespace dt::vehicles {

constexpr int kGameCap = 20;
constexpr int kDefaultCap = 75;
constexpr int kMaxCap = 120;  // cmp with a signed byte: 127 at most

// Checks every signature first, then writes all of them, or none. `module` null = the process exe.
bool Apply(int cap, std::string* detail, void* module = nullptr);

}  // namespace dt::vehicles
