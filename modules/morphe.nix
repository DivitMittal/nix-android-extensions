# Morphe (ReVanced successor) patched apps, mounted over the stock install with
# root instead of being re-signed. Each app is built in the Nix sandbox from a
# hash-pinned stock APK/bundle plus one or more patch bundles (.mpp, from
# MorpheApp/morphe-patches or third-party repos such as hxreborn/morphe-patches),
# then `nix run .#<prefix>-morphe -- --serial SERIAL plan|apply`:
#
#   1. installs the exact stock version (all splits) when the phone has another
#      version, since a mounted base.apk must match the installed splits;
#   2. pushes the patched base.apk to /data/adb/morphe/<package>.apk;
#   3. bind-mounts it over the installed base.apk in the global mount namespace;
#   4. sets the app's KernelSU profile to keep module mounts (umount_modules =
#      false), or kernel_umount would hide the mount from the app;
#   5. writes /data/adb/service.d/morphe-mount.sh so the mounts return at boot.
#
# Stock installs keep Google's signature, so Play sign-in and in-app updates
# behave as stock; list these packages in zygisk-detach so Play never moves
# them past the patched version. Removing an app unmounts it and leaves the
# stock install in place.
#
# `mode = "install"` is for phones without root: the same patched base.apk
# and the stock splits are signed on the controller with `signing` (a keystore
# outside the Nix store, e.g. an agenix path) and installed over adb. The
# stock app has another signer, so it is replaced (uninstalled, losing its
# data) only for apps with `replaceStock = true`. Rooted Zygisk + Vector phones
# can use extensions.nexfusion instead, which patches official apps at runtime.
{
  config,
  lib,
  pkgs,
  ...
}: let
  inherit (lib) mkEnableOption mkIf mkOption types;
  cfg = config.extensions.morphe;
  inherit (config.extensions) prefix;
  shared = ./lib;
  keyboardShared = ./keyboard;

  fetched = name: src:
    if src.path != null
    then src.path
    else
      pkgs.fetchurl {
        inherit (src) url hash;
        inherit name;
      };

  srcType = types.submodule {
    options = {
      url = mkOption {
        type = types.nullOr types.str;
        default = null;
        description = "Download URL, fetched with `hash`.";
      };
      hash = mkOption {
        type = types.nullOr types.str;
        default = null;
        description = "SRI hash of the file at `url`.";
      };
      path = mkOption {
        type = types.nullOr types.path;
        default = null;
        description = "Local file instead of `url` (e.g. `requireFile` for stores without stable URLs).";
      };
    };
  };

  bundles = lib.mapAttrs (name: b: fetched "${name}.mpp" b) cfg.bundles;

  appType = types.submodule ({name, ...}: {
    options = {
      enable = mkOption {
        type = types.bool;
        default = true;
        description = "Patch and mount this app. `false` unmounts it and leaves the stock install.";
      };
      version = mkOption {
        type = types.str;
        description = "versionName of `stock`; the phone is moved to this exact version.";
      };
      stock = mkOption {
        type = srcType;
        description = "Stock APK, or an APKM/XAPK split bundle, for the phone's ABI.";
      };
      stockFormat = mkOption {
        type = types.enum ["apk" "apkm" "xapk"];
        default = "apkm";
        description = "Container of `stock`; the patcher detects splits by extension.";
      };
      bundles = mkOption {
        type = types.listOf types.str;
        default = lib.attrNames cfg.bundles;
        defaultText = lib.literalExpression "attrNames config.extensions.morphe.bundles";
        description = "Names from `extensions.morphe.bundles` to patch with.";
      };
      include = mkOption {
        type = types.listOf types.str;
        default = [];
        description = "Patch names to enable on top of each bundle's defaults (`-e`).";
      };
      exclude = mkOption {
        type = types.listOf types.str;
        default = [];
        description = "Patch names to disable (`-d`).";
      };
      exclusive = mkOption {
        type = types.bool;
        default = false;
        description = "Apply only `include` patches (`--exclusive`).";
      };
      options = mkOption {
        type = types.attrsOf (types.attrsOf types.anything);
        default = {};
        example = {"Hide navigation buttons" = {hideCalendar = true;};};
        description = "Patch options by patch name, then option key (`-O key=value` after `-e`).";
      };
      force = mkOption {
        type = types.bool;
        default = false;
        description = "Patch even if the bundles don't list `version` as supported (`-f`).";
      };
      replaceStock = mkOption {
        type = types.bool;
        default = false;
        description = "Install mode: uninstall an installed build with another signer (its data is lost) before installing the patched one.";
      };
      package = mkOption {
        type = types.str;
        default = name;
        readOnly = true;
        description = "Android package name (the attribute name).";
      };
    };
  });

  optionValue = v:
    if builtins.isString v
    then v
    else builtins.toJSON v;

  patchArgs = app:
    lib.concatMap (b: ["-p" "${bundles.${b}}"]) app.bundles
    ++ lib.optional app.exclusive "--exclusive"
    ++ lib.optional app.force "-f"
    ++ lib.concatMap (p: ["-d" p]) app.exclude
    ++ lib.concatMap (p:
      ["-e" p]
      ++ lib.concatLists (lib.mapAttrsToList (k: v: ["-O" "${k}=${optionValue v}"]) (app.options.${p} or {})))
    (lib.unique (app.include ++ lib.attrNames app.options));

  patched = package: app:
    pkgs.runCommand "morphe-${package}-${app.version}" {
      nativeBuildInputs = [cfg.jdk];
      stock = fetched "${package}-${app.version}.${app.stockFormat}" app.stock;
      passthru = {inherit (app) version;};
    } ''
      # morphe-desktop keeps its data next to the jar; give it a writable copy.
      export HOME=$TMPDIR
      cp ${cfg.cli} $TMPDIR/morphe.jar
      cp $stock $TMPDIR/stock.${app.stockFormat}
      java -jar $TMPDIR/morphe.jar patch ${lib.escapeShellArgs (patchArgs app)} --unsigned \
        -t $TMPDIR/work -r $TMPDIR/result.json -o $TMPDIR/patched.apk \
        $TMPDIR/stock.${app.stockFormat}
      test -s $TMPDIR/patched.apk
      mkdir -p $out
      cp $TMPDIR/patched.apk $out/base.apk
      cp $TMPDIR/result.json $out/result.json
      cp $stock $out/stock.${app.stockFormat}
    '';

  enabledApps = lib.filterAttrs (_: a: a.enable) cfg.apps;
  builds = lib.mapAttrs patched enabledApps;

  manifest = pkgs.writeText "${prefix}-morphe.json" (builtins.toJSON ({
      inherit (cfg) mode;
      apps =
        lib.mapAttrs (package: app:
          {
            inherit (app) version stockFormat;
            dir = "${builds.${package}}";
          }
          // lib.optionalAttrs (cfg.mode == "install") {inherit (app) replaceStock;})
        enabledApps;
    }
    // lib.optionalAttrs (cfg.mode == "install") {
      signing =
        if cfg.signing == null
        then throw "extensions.morphe.mode = \"install\" needs extensions.morphe.signing"
        else lib.filterAttrs (_: v: v != null) cfg.signing;
    }));
in {
  options.extensions.morphe = {
    enable = mkEnableOption "Morphe-patched apps, mounted over stock with root or installed re-signed without it";

    mode = mkOption {
      type = types.enum ["mount" "install"];
      default = "mount";
      description = ''
        `mount`: bind-mount the patched base.apk over the stock install (needs
        KernelSU or Magisk; keeps Google's signature). `install`: sign the
        patched app with `signing` and install it (no root).
      '';
    };

    signing = mkOption {
      type = types.nullOr (types.submodule {
        options = {
          keystore = mkOption {
            type = types.str;
            example = "/run/agenix/morphe-keystore";
            description = "Keystore path on the controller, read at plan/apply time. Keep it out of the Nix store.";
          };
          passwordFile = mkOption {
            type = types.str;
            example = "/run/agenix/morphe-keystore-pass";
            description = "File holding the keystore password (apksigner `--ks-pass file:`).";
          };
          alias = mkOption {
            type = types.nullOr types.str;
            default = null;
            description = "Key alias, when the keystore holds more than one key.";
          };
        };
      });
      default = null;
      description = "Signing key for `mode = \"install\"`.";
    };

    cli = mkOption {
      type = types.path;
      default = pkgs.fetchurl {
        url = "https://github.com/MorpheApp/morphe-desktop/releases/download/v2.7.0/morphe-desktop-2.7.0-all.jar";
        hash = "sha256-fWoopYvXcvgGRvbEqjv1+ueDbe0HAnBXUKW9XWFEtYM=";
      };
      defaultText = lib.literalExpression "morphe-desktop 2.7.0 jar";
      description = "morphe-desktop `-all.jar`, whose CLI does the patching.";
    };

    jdk = mkOption {
      type = types.package;
      default = pkgs.jdk21_headless;
      defaultText = lib.literalExpression "pkgs.jdk21_headless";
      description = "Java runtime for the patcher.";
    };

    bundles = mkOption {
      type = types.attrsOf srcType;
      default = {};
      example = lib.literalExpression ''
        {
          hxreborn = {
            url = "https://github.com/hxreborn/morphe-patches/releases/download/v1.104.0/patches-1.104.0.mpp";
            hash = "sha256-...";
          };
        }
      '';
      description = "Patch bundles (.mpp) by name.";
    };

    apps = mkOption {
      type = types.attrsOf appType;
      default = {};
      description = "Apps to patch, keyed by Android package name.";
    };

    identity = mkOption {
      type = types.attrsOf types.str;
      default = config.extensions.identity;
      defaultText = lib.literalExpression "config.extensions.identity";
      description = "getprop values the connected device must report before anything is changed.";
    };

    builds = mkOption {
      type = types.attrsOf types.package;
      readOnly = true;
      default = builds;
      defaultText = lib.literalExpression "patched app per enabled package";
      description = "The patched builds (`base.apk`, `result.json`, the stock input), for inspection.";
    };
  };

  config = mkIf cfg.enable {
    extensions.packages."${prefix}-morphe" = pkgs.writeShellApplication {
      name = "${prefix}-morphe";
      runtimeInputs = [pkgs.android-tools pkgs.apksigner pkgs.python3 pkgs.unzip];
      text = ''
        export PYTHONPATH=${keyboardShared}:${shared}
        exec python3 -B ${shared}/morphe.py --manifest ${manifest} \
          ${lib.concatStringsSep " " (lib.mapAttrsToList (k: v: "--identity ${lib.escapeShellArg "${k}=${v}"}") cfg.identity)} "$@"
      '';
    };

    extensions.checks."${prefix}-morphe" =
      pkgs.runCommand "${prefix}-morphe-tests" {
        nativeBuildInputs = [pkgs.python3];
      } ''
        export PYTHONPATH=${keyboardShared}:${shared}
        python3 -B -m unittest discover -s ${shared} -p test_morphe.py
        touch "$out"
      '';
  };
}
