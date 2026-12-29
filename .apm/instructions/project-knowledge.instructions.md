---
description: Project knowledge for nix-android-extensions (declarative Android device modules and controller-side reconcilers)
applyTo: "**"
---

## Project Overview

`nix-android-extensions` is a Nix flake extending [devindudeman/nix-android](https://github.com/devindudeman/nix-android) with typed `extensions.*` modules and controller-side Python reconcilers applied over ADB. Each configured module contributes controller tools to `config.extensions.packages` and offline tests to `config.extensions.checks`.

## Layout

```
flake.nix               # flake-parts entry point; imports ./flake via import-tree
flake/                  # Flake modules (exports, tests, docs, devshell, formatters, checks, CI)
├── actions/            # actions.nix GitHub Actions workflow definitions
├── checks.nix          # git-hooks.nix (prek) pre-commit hooks
├── devshells.nix       # devshell (nixd, alejandra, python3, android-tools, apm, update-docs)
├── docs.nix            # packages.options-doc and checks.options-doc (docs/OPTIONS.md)
├── formatters.nix      # treefmt (alejandra, deadnix, statix, mdformat)
├── modules.nix         # Exports flake.androidModules from ../modules
└── tests.nix           # Offline checks (python-tests, example-device, root-manager-exclusive, nexfusion-guards, morphe-install-mode)
modules/                # Plain Nix modules (no flake-parts) + Python reconcilers and unit tests
├── default.nix         # Exports all/default plus every individual module
├── extensions.nix      # Core extensions.* option namespace (prefix, identity, packages, checks, shared)
├── kernelsu/           # Root reconciler (ksu.py, shared by KernelSU and Magisk backends)
├── keyboard/           # Shared ADB/root_shell helpers (deploy.py) and TLTR layout
├── koreader/           # KOReader shared-storage payload deployer
└── lib/                # Preference/DataStore/app reconcilers and unit tests
examples/               # Combined example device (device.nix, apps.lock.json) evaluated by CI
docs/OPTIONS.md         # Generated option reference — never edit by hand
```

## Common Commands

- `nix develop` — enter the devshell (direnv loads it automatically and runs `apm-init`)
- `nix fmt` — format Nix and Markdown files via treefmt
- `nix flake check` — run all flake checks
- `nix build .#checks.<system>.python-tests` — run every reconciler's Python `unittest` suite
- `nix build .#checks.<system>.example-device` — evaluate and build the example device's tools and checks
- `update-docs` — regenerate `docs/OPTIONS.md` from module declarations (in devshell)
- `nix run .#render-workflows` — regenerate `.github/workflows/` from `flake/actions/`

## Key Constraints

- **Generated files**: Never edit `docs/OPTIONS.md` or `.github/workflows/*.yml` directly; regenerate them with `update-docs` and `nix run .#render-workflows`.
- **x86_64-darwin compatibility**: Intel Mac devices are supported by routing `x86_64-darwin` to `inputs."nixpkgs-2605"` and pinning `systems` to a revision that still includes `x86_64-darwin`. Keep platform overrides aligned in `flake.nix` and `flake/tests.nix`.
- **Thin consumer lock**: `inputs.nix-android` is intentionally `flake = false` (only its `lib/` and `modules/options.nix` are evaluated for tests and option docs) so upstream's heavy dev inputs stay out of `flake.lock`.
- **Evaluation invariants**: `extensions.kernelsu` and `extensions.magisk` are mutually exclusive per device; NexFusion and Morphe cannot both target the same application; NexFusion targets must stay within its Vector hook scope; Morphe `install` mode requires signing config.
