---
description: Authoring rules for Nix Android extension modules and controller-side Python reconcilers under modules/
applyTo: "modules/**"
---

## Module Directory Context

`modules/` contains ordinary Nix modules for `nix-android.lib.mkDevice` (no `flake-parts` dependency) alongside the Python controller reconcilers and offline unit tests they package.

## Exports and Wiring

- **`modules/default.nix`**: Plain Nix export table exposing `all`, `default` (alias of `all`), and each module by name. When adding a new module, add it to both `all.imports` and the top-level attribute set (keep entries alphabetized).
- **`modules/extensions.nix`**: Defines the shared `extensions.*` options (`prefix`, `identity`, `packages`, `checks`, `shared`). Selective consumers must import `androidModules.extensions` alongside any individual module.
- **Module inputs**: Modules receive `pkgs` (the controller's nixpkgs) via `_module.args.pkgs`. Package and check names must use `${config.extensions.prefix}-<tool>`.

## Python Reconcilers and Testing

- Shared ADB and root helpers live in `modules/keyboard/deploy.py` (`AdbDevice`, `root_shell`); preference/DataStore/reconciler helpers live in `modules/lib/`. Consumers and tests place `modules/keyboard` and `modules/lib` on `PYTHONPATH`.
- Every reconciler under `modules/keyboard/`, `modules/koreader/`, `modules/kernelsu/`, and `modules/lib/` must have offline `test_*.py` `unittest` coverage that runs without a connected device.
- **Exit codes**: Reconciler `plan` commands return `0` when converged, `3` when changes are pending, and another nonzero code on error. `apply` returns `0` on success and nonzero on failure.
- **Invariants**:
  - `kernelsu.nix` and `magisk.nix` share `root-manager.nix` and `kernelsu/ksu.py` (`--backend magisk`) and are mutually exclusive.
  - `null` means unmanaged and an empty value means cleared.
  - Preference merges must be lossless: unknown fields in XML/DataStore/SQLite stores must survive unchanged.

## Post-Change Checklist

- If any `options.extensions.*` declaration changes, run `update-docs` in the devshell so `docs/OPTIONS.md` stays in sync with `checks.options-doc`.
- Update `examples/device.nix` when adding new module capabilities so `checks.example-device` exercises them.
- Run `nix build .#checks.<system>.python-tests` and `nix flake check`.
