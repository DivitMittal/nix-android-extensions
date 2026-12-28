---
description: Flake-level tooling context for flake/ modules, checks, docs, formatters, devshell, and actions.nix CI
applyTo: "flake/**"
---

## Flake Directory Context

`flake.nix` auto-imports every `.nix` file under `flake/` using `inputs.import-tree`. Adding a `.nix` file here activates it automatically — do not add a manual `default.nix` or explicit import list.

## Files and Responsibilities

- **`modules.nix`**: Exports `flake.androidModules` from `../modules`.
- **`tests.nix`**: Offline checks — `python-tests` (runs `unittest discover` across `keyboard`, `koreader`, `kernelsu`, `lib`), `example-device` (evaluates `examples/device.nix` with KernelSU and Magisk variants), `root-manager-exclusive`, `nexfusion-guards`, and `morphe-install-mode`.
- **`docs.nix`**: Renders `docs/OPTIONS.md` via `pkgs.nixosOptionsDoc` (`packages.options-doc`) and compares it verbatim in `checks.options-doc`.
- **`devshells.nix`**: Configures `devshells.default` with `nixd`, `alejandra`, `python3`, `android-tools`, `apm` (via `infra-nixCfg`'s `customLib.mkApmBin`), the `apm-init` startup hook (`customLib.mkApmInit`), and the `update-docs` command.
- **`formatters.nix`**: `treefmt-nix` configuration running `alejandra`, `deadnix`, `statix`, and `mdformat`. Excludes `.github/*`, `docs/OPTIONS.md`, and `.apm/**` (so `mdformat` does not rewrite generated files or YAML frontmatter in APM instructions).
- **`checks.nix`**: `git-hooks.nix` (`prek`) pre-commit hooks (`flake.lock` excluded).
- **`actions/`**: `actions-nix` workflow modules sharing SHA-pinned actions from `inputs.infra-nixCfg/lib/gha-pins.nix`.

## Constraints

- **Never edit `.github/workflows/` directly** — update `flake/actions/` and run `nix run .#render-workflows`.
- Keep action version pins centralized in `DivitMittal/infra-nixCfg` (`lib/gha-pins.nix`); update `flake.lock`'s `infra-nixCfg` input rather than hardcoding action SHAs here.
- Keep `x86_64-darwin` routed to `inputs."nixpkgs-2605"` in both `flake.nix` and `flake/tests.nix`.
