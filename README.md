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

Exported as `androidModules.{default,all,enforcedoze,extensions,kernelsu,keyboard,koreader,magisk,managed-config,morphe,nexfusion,rexpocket,sounds,syncthing,thunderbird,titanium,vector}`.
These are ordinary Nix modules imported into `nix-android.lib.mkDevice`, not
flake-parts modules. `default` imports all of them. Selective imports must also
include `androidModules.extensions`. The full option reference is
[docs/OPTIONS.md](docs/OPTIONS.md), generated from the declarations.

Python reconcilers live in `modules/lib/` (`prefs.py` holds the shared
SharedPreferences/root push helpers; tests are `test_*.py`).
`config.extensions.shared.{keyboard,lib}` gives a device's own tools the same
helpers for `PYTHONPATH`.

## Usage

```nix
{
  inputs.nix-android-extensions = {
    url = "github:DivitMittal/nix-android-extensions";
    inputs.nixpkgs.follows = "nixpkgs";
  };

  outputs = {nix-android, nix-android-extensions, nixpkgs, ...}: {
    androidConfigurations.phone = nix-android.lib.mkDevice {
      system = "x86_64-linux";
      modules = [
        nix-android-extensions.androidModules.default
        ./phone.nix
        # The extensions build controller-side tools, so they need pkgs.
        {_module.args.pkgs = nixpkgs.legacyPackages.x86_64-linux;}
      ];
      lockFile = ./apps.lock.json;
    };
  };
}
```

Lift `config.extensions.packages` and `config.extensions.checks` into the
flake's per-system `packages` and `checks` to get `nix run .#<prefix>-keyboard`
and the device-free tests in `nix flake check`.
[examples/device.nix](examples/device.nix) is the device CI builds.

## Layout

- `modules/`: typed options, builders and shared deployment code.
- `modules/{keyboard,koreader,kernelsu,lib}/`: the Python reconcilers and their tests.
- `examples/device.nix`: every extension that needs no private fixtures, built in CI.
- `flake/`: devshell, formatters, checks, option docs and CI (rendered by actions.nix).

## Development

`nix develop` (or direnv) enters the devshell. `update-docs` regenerates
`docs/OPTIONS.md`; the `options-doc` check fails while it is stale.

```sh
nix build .#checks.x86_64-linux.python-tests   # every reconciler's unit tests
nix build .#checks.x86_64-linux.example-device # the example device's tools and checks
nix run .#render-workflows                     # rewrite .github/workflows from flake/actions
```

## Examples

```nix
extensions.koreader = {
  enable = true;
  source = ./koreader; # sources.json, payload/, test_config.lua
  plugins = ["koassistant" "fastreader"];
};
extensions.keyboard = {
  enable = true;
  driver = ./keyboard; # identity-aware keyboard.py and tests
};
```

`extensions.identity` holds the `getprop` values every reconciler checks before
it touches the phone (each module's own `identity` option defaults to it):

```nix
extensions.identity = {
  "ro.product.model" = "CPH2767";
  "ro.product.device" = "OP612DL1";
};
```

`extensions.koreader.managed` lists the shared-storage paths the deployer owns
(default: every payload file, each plugin directory and the manifest), and
`extraBackups` adds device-specific settings files to back up before deploy.

`extensions.kernelsu` builds `<prefix>-ksu`, the KernelSU reconciler
(`kernelsu/ksu.py`). The host only sets values; each option left `null` skips
that reconciler:

```nix
extensions.kernelsu = {
  enable = true;
  modules.zygisk_detach = {url = "..."; sha256 = "..."; order = 50;};
  modules.my_module.archive = ./my-module.zip; # local build
  modules.old_module.absent = true;            # uninstall
  rootGrants = import ./root.nix;
  detach = import ./zygisk-detach.nix;          # also Aurora's blacklist
  # shellscaled, hiding, duckusb, hma, appNuker, appNukerWhiteouts, vectorScopes, uninstall, disable
};
```

`<prefix>-ksu --only MODULE_ID apply` reconciles a single declared module.

`extensions.magisk` is the same reconciler for a Magisk device, built as
`<prefix>-magisk` (`ksu.py --backend magisk`). It takes the same options minus
the KernelSU-only `rootGrants` and `hiding`. Modules install with
`magisk --install-module`, and enable, disable and uninstall through Magisk's
`disable`/`remove` flag files; reboot to activate. A device enables one of the
two.

```nix
extensions.magisk = {
  enable = true;
  modules.my_module.archive = ./my-module.zip;
};
```

Each tool is named `<prefix>-<tool>`, where `extensions.prefix` defaults to the
lowercased device name. On a device named M1, `m1-koreader-deploy` supplies the
pinned bundle automatically:

```sh
nix run .#m1-koreader-deploy -- --serial SERIAL         # review only
nix run .#m1-koreader-deploy -- --serial SERIAL --apply # back up and deploy
nix run .#m1-keyboard -- --serial SERIAL plan
nix run .#m1-keyboard -- --serial SERIAL apply
nix run .#m1-rexpocket -- --serial SERIAL plan       # Rex hosts + prefs
nix run .#m1-rexpocket -- --serial SERIAL apply
nix run .#m1-syncthing -- --serial SERIAL plan        # keys, peers, folders, prefs
nix run .#m1-syncthing -- --serial SERIAL apply --pair-local L1
nix run .#m1-titanium -- --serial SERIAL apply        # Titanium extension declarations
nix run .#m1-titanium -- --serial SERIAL verify       # check installed state after launching
nix run .#m1-thunderbird -- SERIAL                     # interactive import
```

Deployment remains explicit and separate from `android-rebuild switch`.
Evaluating or building modules never contacts or changes a phone. Root-only
operations and interactive Thunderbird import are deliberately not automatic
post-switch hooks. Upstream's manifest and convergence engine are unchanged.
The extension layer runs on the controller, not as an on-device service.

Keyboard applies system-wide IME state for the owner profile. KOReader owns
shared-storage payloads, not the APK. Thunderbird generates an import file,
not private app data. Existing device identity and privilege gates remain in
the deployment scripts. Module placement alone does not grant root access.

The deploy scripts take the device identity, managed paths and KernelSU
declarations from these options, so another device sets values rather than
editing the scripts.
