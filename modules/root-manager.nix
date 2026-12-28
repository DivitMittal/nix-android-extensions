# Shared by extensions.kernelsu and extensions.magisk: one option set and one
# reconciler (./kernelsu/ksu.py), which drives the root manager the backend
# names. KernelSU-only settings (root grants, hiding) exist only on kernelsu,
# so a Magisk device cannot declare them.
#
# Every module archive is fetched into the store by hash. Each other setting
# is optional: leaving it null skips that reconciler, while an empty list or
# attrset clears what the device holds.
backend: {
  config,
  lib,
  pkgs,
  ...
}: let
  inherit (lib) mkEnableOption mkIf mkOption types literalExpression;
  kernelsu = backend == "kernelsu";
  manager =
    if kernelsu
    then "KernelSU"
    else "Magisk";
  tool =
    if kernelsu
    then "ksu"
    else "magisk";
  other =
    if kernelsu
    then "magisk"
    else "kernelsu";
  cfg = config.extensions.${backend};
  inherit (config.extensions) prefix;
  json = name: value: pkgs.writeText name (builtins.toJSON value);
  nullOrJson = name: value:
    if value == null
    then null
    else json name value;

  module = types.submodule {
    options = {
      enable = mkOption {
        type = types.bool;
        default = true;
        description = "Whether the module stays enabled after install.";
      };
      order = mkOption {
        type = types.int;
        default = 100;
        description = "Install order; lower goes first (e.g. a Zygisk framework before modules whose installer needs it). Ties keep name order.";
      };
      absent = mkOption {
        type = types.bool;
        default = false;
        description = "Uninstall this module instead of installing it.";
      };
      archive = mkOption {
        type = types.nullOr types.path;
        default = null;
        description = "Module zip to install. Takes precedence over `url`.";
      };
      url = mkOption {
        type = types.nullOr types.str;
        default = null;
        description = "Release URL of the module zip, fetched with `sha256`.";
      };
      sha256 = mkOption {
        type = types.nullOr types.str;
        default = null;
        description = "Hash of the module zip at `url`.";
      };
    };
  };

  manifest = json "${prefix}-${tool}-modules.json" (lib.mapAttrs (id: m:
    if m.absent
    then {absent = true;}
    else {
      inherit (m) enable order;
      archive =
        if m.archive != null
        then m.archive
        else if m.url != null && m.sha256 != null
        then
          pkgs.fetchurl {
            inherit (m) url sha256;
            name = "${id}.zip";
          }
        else throw "extensions.${backend}.modules.${id}: set `archive`, or `url` and `sha256`";
    })
  cfg.modules);

  args = lib.filterAttrs (_: v: v != null) ({
      inherit manifest;
      identity = lib.mapAttrsToList (key: value: "${key}=${value}") cfg.identity;
      tailscale = nullOrJson "${prefix}-tailscale.json" cfg.shellscaled;
      detach = nullOrJson "${prefix}-zygisk-detach.json" cfg.detach;
      duck = nullOrJson "${prefix}-duckusb.json" cfg.duckusb;
      hma = nullOrJson "${prefix}-hma-oss.json" cfg.hma;
      nuke = nullOrJson "${prefix}-app-nuker.json" cfg.appNuker;
      vector = nullOrJson "${prefix}-vector-scopes.json" cfg.vectorScopes;
      uninstall = nullOrJson "${prefix}-uninstall.json" cfg.uninstall;
      disable = nullOrJson "${prefix}-disable.json" cfg.disable;
      whiteouts = nullOrJson "${prefix}-app-nuker-whiteouts.json" cfg.appNukerWhiteouts;
    }
    // lib.optionalAttrs kernelsu {
      root = nullOrJson "${prefix}-ksu-root.json" cfg.rootGrants;
      hiding = nullOrJson "${prefix}-ksu-hiding.json" cfg.hiding;
    });

  nullOr = type: description:
    mkOption {
      type = types.nullOr type;
      default = null;
      inherit description;
    };
  packages = types.listOf types.str;
  settings = types.attrsOf types.anything;
  pythonPath = lib.concatMapStringsSep ":" (path: "${path}") cfg.pythonPath;
  # A device has one root manager; both reconcilers would fight over /data/adb/modules.
  single = value:
    if config.extensions.${other}.enable or false
    then throw "extensions.kernelsu and extensions.magisk are both enabled; a device has one root manager"
    else value;
in {
  options.extensions.${backend} =
    {
      enable = mkEnableOption "the ${manager} module and root-settings reconciler";

      identity = mkOption {
        type = types.attrsOf types.str;
        default = config.extensions.identity;
        defaultText = literalExpression "config.extensions.identity";
        description = "getprop values the device must report before anything is read as root or changed. At least one is required.";
      };

      modules = mkOption {
        type = types.attrsOf module;
        default = {};
        description = "${manager} modules by ID; each name must equal the zip's module.prop `id=`.";
      };

      shellscaled = nullOr settings "Shellscaled client preferences (`hostname`, `magicDNS`, `acceptRoutes`), applied when the `shellscaled` module is declared and enabled.";
      detach = nullOr packages "Packages zygisk-detach hides from Play Store updates, written exactly. The same list becomes Aurora Store's update blacklist.";
      duckusb = nullOr settings "DuckUSB (Zygisk) config keys and targets; unlisted keys keep their device value.";
      hma = nullOr settings "HMA-OSS config, in the app's own export format minus `configVersion`.";
      appNuker = nullOr packages "System packages System App Nuker removes, written exactly; reboot to apply.";
      vectorScopes = nullOr (types.attrsOf packages) "Vector (LSPosed) module -> app scope list.";
      uninstall = nullOr packages "Preinstalled user apps to `pm uninstall --user 0`.";
      disable = nullOr packages "Apps neither App Nuker nor `pm uninstall` can reach (e.g. ColorOS opex apps), kept `pm disable-user --user 0` now and on every boot via a service.d script. Dropping an entry does not re-enable it.";
      appNukerWhiteouts = nullOr packages "Raw paths System App Nuker hides at boot (its raw_whiteouts.txt), e.g. ColorOS del-app installers; reboot to apply.";

      pythonPath = mkOption {
        type = types.listOf types.path;
        default = [./keyboard];
        defaultText = lib.literalExpression "[./keyboard]";
        description = "PYTHONPATH for ksu.py; must provide the shared `deploy` module.";
      };
    }
    // lib.optionalAttrs kernelsu {
      rootGrants = nullOr packages "Packages allowed root in the KernelSU manager; every other app is revoked. `com.android.shell` is never touched.";
      hiding = nullOr settings "ksud features, susfs4ksu config keys, boot-state spoofing (`bootState` with `cmdline`, `bootconfig`, and `uidScheme`), and paths that must be absent.";
    };

  config = mkIf cfg.enable {
    extensions.packages."${prefix}-${tool}" = single ((pkgs.writeShellApplication {
        name = "${prefix}-${tool}";
        runtimeInputs = [pkgs.android-tools pkgs.python3];
        text = ''
          export PYTHONPATH=${pythonPath}
          exec python3 -B ${./kernelsu}/ksu.py${lib.optionalString (!kernelsu) " --backend ${backend}"} ${lib.cli.toGNUCommandLineShell {} args} "$@"
        '';
      }).overrideAttrs (old: {
        # The generated declarations, for `nix eval .#<prefix>-ksu.declarations.detach.text` (or -magisk).
        passthru = (old.passthru or {}) // {declarations = args;};
      }));

    extensions.checks."${prefix}-${tool}" =
      pkgs.runCommand "${prefix}-${tool}-tests" {
        nativeBuildInputs = [pkgs.python3];
      } ''
        export PYTHONPATH=${pythonPath}
        python3 -B -m unittest discover -s ${./kernelsu} -p test_ksu.py
        touch "$out"
      '';
  };
}
