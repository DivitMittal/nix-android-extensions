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

## Scope

[nix-android](https://github.com/devindudeman/nix-android) converges what an
unprivileged `adb shell` can reach. These modules extend the same option tree to
state with no management API: private app stores, root-manager policy, hook
frameworks and media-indexed storage. 21 modules over a shared base, 222 device-free tests.

| Domain | Coverage |
| --- | --- |
| Root management | [KernelSU](https://github.com/tiann/KernelSU) and [Magisk](https://github.com/topjohnwu/Magisk) behind one reconciler: modules, grants, policy |
| Hook framework | [Vector (LSPosed)](https://github.com/JingMatrix/Vector) module preferences |
| Application patching | [Morphe](https://github.com/MorpheApp/morphe-desktop) and [NexFusion](https://github.com/a092devs/NexFusion), systemless on rooted devices |
| Enterprise restrictions | Managed app configuration |
| Preference stores | SharedPreferences and [Proto DataStore](https://developer.android.com/topic/libraries/architecture/datastore), across launcher, gesture, power, notification and audio-DSP apps |
| Shared storage | [KOReader](https://github.com/koreader/koreader), keyboard layouts, notification sounds |
| Synchronisation and mail | [Syncthing](https://github.com/researchxxl/syncthing-android) topology, [Thunderbird](https://github.com/thunderbird/thunderbird-android) account import, [DAVx5](https://github.com/bitfireAT/davx5-ose) accounts |
| Browser | Extension declarations for [Titanium](https://github.com/jqssun/android-titanium-browser) |

## Model

```mermaid
flowchart LR
  opts["typed options"] --> eval["device evaluation"]
  eval --> guard{"cross-module<br/>guards"}
  guard -- "conflict" --> stop["evaluation fails"]
  guard --> tool["reconciler + manifest<br/>store path"]
  tool --> plan["plan"] & apply["apply"]
  dev[("device")] -- "observe" --> plan
  apply -- "converge" --> dev
```

Evaluation and builds never contact a device. Reconcilers run on the controller,
apart from the upstream convergence engine, and no management agent is installed.

## Ownership

| Semantics | Domain | Undeclared state |
| --- | --- | --- |
| Partial merge | App preferences, Vector settings, Syncthing peers and folders | Preserved |
| Exact set | Root grants, update detachment, removed packages | Revoked |
| Exact document | Managed app restrictions | Replaced per listed package |
| One-shot import | Mail, calendar and contact accounts | Outside control after import |

`null` means unmanaged and an empty value means cleared.

## Invariants

- **Exclusivity at evaluation.** One root manager per device and one patcher per application, with patch targets checked against hook scope.
- **Identity before mutation.** The root reconciler refuses to run without a declared device identity.
- **Content-addressed root payloads**, verified again after transfer.
- **Lossless merges.** Unknown fields in binary preference stores survive unchanged.
- **Signature preservation.** Systemless patches leave the installed package and its data intact.
- **Transport self-preservation.** Policy can never revoke the shell the tooling runs through.
- **Distinct pending state**, separate from success and failure.
- **Secrets by placeholder**, resolved at run time and removed from the device after use.

## Assurance

CI builds an example device with every module enabled, once per root manager, and
asserts that conflicting combinations fail to evaluate. The option reference is
generated and checked for staleness.

## Constraints

- Preference formats are private to their apps, so some modules are pinned to a known version.
- Application is sequential and not transactional.
- Some state needs a reboot or an app restart to take effect.
- Only the owner profile is managed.

## References

- [Option reference](docs/OPTIONS.md)
- [License: HONCL-1.0](LICENSE)

## For AI Agents

Context files (`AGENTS.md`, `CLAUDE.md`, `.claude/rules/`, `.mcp.json`,
`opencode.json`) are generated by [APM](https://github.com/microsoft/apm) — not
committed. Entering the devshell runs `apm install && apm compile`
automatically, or run `apm compile` manually to refresh directory-level guidance
from `.apm/instructions/`.
