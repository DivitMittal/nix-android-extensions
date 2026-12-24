<h1 align='center'>nix-android-extensions</h1>
<div align='center'>
  <p>Typed Nix modules and Python reconcilers for what <a href="https://github.com/devindudeman/nix-android">nix-android</a>'s adb-shell primitives can't reach: shared-storage payloads, app preferences, root tooling, KernelSU and Magisk.</p>
  <a href='https://github.com/DivitMittal/nix-android-extensions/blob/main/LICENSE'>
    <img src='https://img.shields.io/static/v1.svg?style=for-the-badge&label=License&message=HONCL-1.0&logo=unlicense'/>
  </a>
</div>

______________________________________________________________________

<div align='center'>
  <a href="https://github.com/DivitMittal/nix-android-extensions/actions/workflows/flake-check.yml">
    <img src="https://github.com/DivitMittal/nix-android-extensions/actions/workflows/flake-check.yml/badge.svg" alt="nix-flake-check"/>
  </a>
  <a href="https://github.com/DivitMittal/nix-android-extensions/actions/workflows/tests.yml">
    <img src="https://github.com/DivitMittal/nix-android-extensions/actions/workflows/tests.yml/badge.svg" alt="tests"/>
  </a>
</div>

______________________________________________________________________

## Problem

[nix-android](https://github.com/devindudeman/nix-android) converges what an
unprivileged `adb shell` can reach: apps, settings, permissions. The rest of a
phone's configuration sits in stores with no management API, such as private app
data, Vector's preference database, root-manager policy and files indexed by
MediaStore.

These modules extend the device's option tree to cover that state. Each one
contributes a controller-side tool built with its manifest, and tests that run
without a phone. No management agent runs on the device, although a few modules
leave a boot script that reapplies state Android does not keep.

## Architecture

```mermaid
flowchart LR
  opts["extensions.*<br/>typed options"] --> eval["mkDevice<br/>evaluation"]
  eval --> guard{"cross-module<br/>guards"}
  guard -- conflict --> stop["evaluation fails"]
  guard -- ok --> tool["reconciler + manifest<br/>in the Nix store"]
  tool --> plan["plan"]
  tool --> apply["apply"]
  dev[("device state")] -- "read over ADB" --> plan
  apply -- "write" --> dev
```

Evaluating or building a device never contacts it. Extension tools run
separately from the upstream convergence engine, whose manifest is unchanged.

## Ownership

An Android app rewrites its own configuration, so replacing a whole file would
discard state the user or the app created. Each module defines how much it owns:

| Semantics | Applied to | Undeclared state |
| --- | --- | --- |
| Merge | App preferences, Vector module settings, Syncthing peers and folders | Kept |
| Exact set | KernelSU root grants, update-detach list, packages removed by App Nuker | Removed |
| Exact file | Managed app restrictions | Replaced for a listed package, untouched otherwise |
| Import | Thunderbird accounts | Outside the module's control after import |

For optional root-manager settings, `null` means unmanaged and an empty value
means cleared. Root grants never revoke the ADB shell, because the tooling runs
through it.

## Invariants

- **Conflicts fail at evaluation.** A device has one root manager. An app cannot be patched by both Morphe and NexFusion, and where Vector scopes are declared, a NexFusion target must be within its scope.
- **The device is identified first.** Reconcilers that take an identity compare the declared `getprop` values before changing anything. The root-manager reconciler refuses to run without one.
- **Root module archives are pinned by hash.** The digest is checked again after transfer, and the archive's own id must match its declaration.
- **Pending is distinct from failure.** The root-manager reconciler, among others, exits with `3` when a plan finds changes.
- **Several reconcilers read their writes back**, and treat a mismatch as an error.

## Design notes

- **Install receipts live outside module directories.** Zygisk Next treats an unexpected file in its directory as corruption, so digests are recorded elsewhere.
- **DataStore files are merged at the wire level.** Entries that are not declared are copied as raw bytes, including field types this code does not know, so app state survives a format it has not seen.
- **A launcher is disabled while its preferences change.** Android restarts the active home app immediately after a force-stop, and it would write its stale copy over the change.
- **On rooted devices, Morphe patches are bind-mounted over the stock APK.** The installed app keeps its original signature. The mount requires the exact stock version the patch was built against, and is recreated at boot because install paths change. Without root, the app is signed with another key, so replacing the stock app is opt-in: it loses that app's data.
- **KernelSU and Magisk share one reconciler** with two backends. Settings that exist only in KernelSU are absent from the Magisk options instead of being ignored.
- **Mail passwords are injected at run time.** The store copy holds placeholders, and the completed import file is deleted from the phone after use.

## Verification

Reconcilers have unit tests that use no device. CI builds an example device with
every module imported, once for each root manager, and asserts that conflicting
combinations fail to evaluate. The option reference is generated from the
declarations and checked for staleness.

## Limits

- Preference stores are private formats. A module can break when its app changes, so some are pinned to a known version.
- Changes are applied in sequence and are not transactional. A failure leaves earlier changes in place.
- Some changes take effect only after a reboot or an app restart.
- Per-user state is managed for the owner profile only.

## References

- [Option reference](docs/OPTIONS.md)
- [Module exports](modules/default.nix)
- [License: HONCL-1.0](LICENSE)
