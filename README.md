# Rack Randomizer

Current release: **1.0.2**. Windows x64; **D2RLoader 1.4.1-beta / Plugin ABI 5**. Built with PluginSDK 0.5.0, pinned to `8d6bf3633554800f0f870d9ae84fc1935ce223a3`. Existing native byte/layout validation remains enabled.

Rack Randomizer is a D2RLoader plugin by **MadMike** that gives offline weapon racks and armor stands fresh randomness when they choose an item base. It keeps the game's native eligibility rules, rarity checks, and weapon rack rerolls. A rack can still roll the same base by chance.

## Installation

1. Close Diablo II: Resurrected and D2RLoader.
2. Download `d2rl-rack-randomizer.dll` from the [latest release](../../releases/latest).
3. Place it in `d2rloader/plugins/` for global use or in `mods/<mod>/d2rloader/plugins/` for a single mod.
4. Launch D2RLoader and enter an offline game. The plugin needs no configuration.

## Compatibility

- Tested on Windows x64 with **D2R 3.4.95032** and **D2RLoader 1.4.1-beta**. The plugin requires loader support for Plugin ABI 5 and the Mutation Service.
- The plugin checks the native rack routines and declines to load when they differ from the audited code.
- CrossOver, Wine, and Proton remain untested with this plugin.

## Build from source

Use CMake 3.29 or newer, the Visual Studio x64 Developer Command Prompt, and [D2RLoader PluginSDK 0.5.0](https://github.com/D2RLoader/PluginSDK).

```cmd
cmake -S . -B ../build-rack-randomizer -G "NMake Makefiles" -DCMAKE_BUILD_TYPE=Release -DD2RL_SDK_ROOT="<path-to-PluginSDK>"
cmake --build ../build-rack-randomizer
```

See the [hook inventory](HOOK_INVENTORY.md) for the native integration and [LICENSE](LICENSE) for licensing.


If you redistribute this plugin or a modified version, credit to **MadMike** in your README or release description is appreciated. This credit is optional under the MIT License and is not an additional license condition. MIT's copyright and license notice requirements still apply.

ABI 5 configuration: embedded defaults include `[iht] exclude = false`; existing exclusion choices and settings are retained. A previously absent loader TOML can be created from these defaults on first load.
