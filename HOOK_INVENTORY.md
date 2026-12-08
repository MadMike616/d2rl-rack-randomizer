# Hook Inventory — Rack Randomizer

## Plugin metadata

| Field | Value |
|---|---|
| Plugin name | Rack Randomizer |
| Plugin ID | rack-randomizer |
| Release version | 1.0.2 |
| Inventory updated | 2026-12-08 |
| Source revision | Release runtime/config SHA-256 fb3f47a7161b8432526fd5619f12884ca8ef4f05275f4951f9b23c1e39f2bfe9 |
| D2R build(s) audited | D2R 3.4.95032 / loader-Core 1.4.1 read-only code capture; live feature retest pending |
| D2RLoader SDK / Plugin ABI | SDK 0.5.0, ABI 5 |
| Audit status | Complete |

## Scope and method

Reviewed `src/plugin.cpp`. The DLL uses the SDK mutation service to stage both picker-slot replacements in one transaction. The hook sites match the tested 0.0.1 development build.

## Hook sites

| Site ID | Type | Target | Address / identifier | Operation | Guard / validation | Source reference | Notes |
|---|---|---|---|---|---|---|---|
| H-01 | shared slot | Armor picker dispatch pointer | RVA 0x3E2B568 | Substitute a local RNG for calls from the native armor drop routine | Slot predecessor, thunk bytes, native routine bodies, caller return address and offline mode | src/plugin.cpp, `SelectArmor` and `StagePicker` | Uses the original D2RCore selector |
| H-02 | shared slot | Weapon picker dispatch pointer | RVA 0x3E2B570 | Substitute a local RNG for calls from the native weapon drop routine | Slot predecessor, thunk bytes, native routine bodies, caller return address and offline mode | src/plugin.cpp, `SelectWeapon` and `StagePicker` | The native metal retry loop remains in control |

## Known collision overlaps

None identified in the current inventory; this is not a compatibility guarantee.

| Other plugin | Shared target | Relationship | Evidence / notes |
|---|---|---|---|
| None | N/A | N/A | The Drop Logger hooks the upstream dispatcher. Random Treasure Drop hooks the treasure-class routine. |

## Audit notes

Both native rack paths, the selector seed contracts, and the offline mode value were inspected live. The 0.0.1 offline smoke test confirmed that both racks used private RNG and generated one item each. Other game builds and CrossOver remain untested.

ABI 5 migration (2026-12-06): source-owned hook sites and expected-byte witnesses are retained from this plugin's own baseline. Rebuilt for D2RLoader 1.4.0-beta. Existing audit limitations remain; in-game verification is pending.

2026-12-07 loader 1.4.1 repair: Requalified both picker slots/thunks and complete function hashes, caller bodies and criteria dispatch for the captured loader 1.4.1 layout. Private RNG and offline/caller restrictions retained. In-game feature/lifecycle checks remain pending. Historical audit notes above describe their stated baseline, not new runtime validation.


Release preparation 2026-12-08: verified against the authoritative repaired source. Native profiles, assembly adapters, interception addresses and expected byte contracts are unchanged. Only the normal-probability Release build is distributed.
