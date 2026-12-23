# BlackOut (com.umutk.blackout) full SharedPreferences reconciler,
# applied over adb + root by ./lib/blackout.py.
#
# Reconciles global switches, OLED/grey/page sliders, per-method app lists,
# and per-package recolor/overlay/page-view overrides in `blackout.xml`.
# After apply, launches BlackOut so `SettingsMirror` syncs the updated keys
# into Vector/LSPosed remote preferences.
{
  config,
  lib,
  pkgs,
  ...
}: let
  inherit (lib) mkEnableOption mkIf mkOption types;
  cfg = config.extensions.blackout;
  inherit (config.extensions) prefix;
  shared = ./lib;
  keyboardShared = ./keyboard;

  inherit (types) nullOr;
  nullableBool = mkOption {
    type = nullOr types.bool;
    default = null;
  };
  nullableFloat = mkOption {
    type = nullOr types.number;
    default = null;
  };
  nullableInt = mkOption {
    type = nullOr types.int;
    default = null;
  };
  nullablePkgList = mkOption {
    type = nullOr (types.listOf types.str);
    default = null;
  };

  filterNulls = lib.filterAttrs (_: v: v != null);

  perAppSettings = lib.concatMapAttrs (pkg: app:
    lib.optionalAttrs (app.recolor != null) {"rc_${pkg}" = app.recolor;}
    // lib.optionalAttrs (app.overlay != null) {"ov_${pkg}" = app.overlay;}
    // lib.optionalAttrs (app.overlayRefused != null) {"ovno_${pkg}" = app.overlayRefused;}
    // lib.optionalAttrs (app.pageViews != null) {"pgview_${pkg}" = app.pageViews;})
  cfg.apps;

  # Normalize numeric float fields so JSON carries explicit floats for prefs.py.
  floatFields = [
    "limit"
    "keep"
    "ly_alpha"
    "crush_level"
    "dim_level"
    "pg_r"
    "pg_g"
    "pg_b"
    "pg_text"
    "pg_strength"
  ];

  mergedSettings =
    lib.optionalAttrs (cfg.prefer != null) {inherit (cfg) prefer;}
    // filterNulls cfg.switches
    // lib.mapAttrs (k: v:
      if builtins.elem k floatFields
      then {
        type = "float";
        value = v;
      }
      else v) (filterNulls cfg.sliders)
    // filterNulls cfg.appLists
    // perAppSettings
    // cfg.extraSettings;

  manifest = pkgs.writeText "${prefix}-blackout.json" (builtins.toJSON {
    inherit (cfg) package file;
    settings = mergedSettings;
  });
in {
  options.extensions.blackout = {
    enable = mkEnableOption "declarative BlackOut OLED dark-mode configuration";

    package = mkOption {
      type = types.str;
      default = "com.umutk.blackout";
      description = "BlackOut Android package name.";
    };

    file = mkOption {
      type = types.str;
      default = "blackout.xml";
      description = "SharedPreferences XML file inside BlackOut's shared_prefs directory.";
    };

    prefer = mkOption {
      type = nullOr (types.enum ["root" "shizuku" "adb"]);
      default = null;
      example = "root";
      description = "Preferred privilege backend (`prefer`).";
    };

    switches = {
      lsp_on = nullableBool // {description = "Enable LSPosed/Vector hooks.";};
      web_black = nullableBool // {description = "Turn dark WebView backgrounds pure black.";};
      amo_soft = nullableBool // {description = "Soften near-white text/surfaces on AMOLED to reduce halation.";};
      hook_test = nullableBool // {description = "Enable BlackOut hook diagnostics/counters.";};
      fdsys_on = nullableBool // {description = "Enable system-wide Force Dark.";};
      ly_on = nullableBool // {description = "Enable overlay dimming layer.";};
      ly_protect = nullableBool // {description = "Protect the overlay dimming layer.";};
      pg_on = nullableBool // {description = "Enable Dark Pages mode.";};
      pg_hue = nullableBool // {description = "Preserve hue when inverting light pages.";};
      glob_pure = nullableBool // {description = "Enable global pure black mode.";};
      sysdark_on = nullableBool // {description = "Force system dark theme.";};
      inv_on = nullableBool // {description = "Enable display inversion.";};
    };

    sliders = {
      limit = nullableFloat // {description = "Maximum dark grey luminance threshold to crush to black (default 56.0).";};
      keep = nullableFloat // {description = "Percentage of original grey to keep (0.0 = pure black).";};
      tint = nullableInt // {description = "Optional ARGB tint integer for crushed greys (0 = none).";};
      ly_alpha = nullableFloat // {description = "Overlay dimming layer alpha.";};
      ly_color = nullableInt // {description = "Overlay dimming layer color integer.";};
      crush_level = nullableFloat // {description = "Black crush level.";};
      dim_level = nullableFloat // {description = "Root extra-dim level.";};
      pg_r = nullableFloat // {description = "Dark Pages background red channel (0.0-255.0).";};
      pg_g = nullableFloat // {description = "Dark Pages background green channel (0.0-255.0).";};
      pg_b = nullableFloat // {description = "Dark Pages background blue channel (0.0-255.0).";};
      pg_text = nullableFloat // {description = "Dark Pages text brightness (0.0-255.0).";};
      pg_strength = nullableFloat // {description = "Dark Pages inversion strength.";};
    };

    appLists = {
      lsp_off = nullablePkgList // {description = "Packages excluded from LSPosed hooks.";};
      fd_apps = nullablePkgList // {description = "Packages with Force Dark enabled.";};
      smart_apps = nullablePkgList // {description = "Packages with Smart Dark enabled.";};
      pgmod_apps = nullablePkgList // {description = "Packages with Dark Pages module hook enabled.";};
      ly_apps = nullablePkgList // {description = "Packages with overlay dimming enabled.";};
      crush_apps = nullablePkgList // {description = "Packages with black crush enabled.";};
      inv_apps = nullablePkgList // {description = "Packages with inversion enabled.";};
      pages_apps = nullablePkgList // {description = "Packages in the Pages list.";};
      editor_apps = nullablePkgList // {description = "Packages with recolor editor enabled.";};
    };

    apps = mkOption {
      type = types.attrsOf (types.submodule {
        options = {
          recolor = mkOption {
            type = nullOr types.str;
            default = null;
            description = "Recolor rule string written to `rc_<pkg>`.";
          };
          overlay = mkOption {
            type = nullOr types.str;
            default = null;
            description = "Resource overlay color map string written to `ov_<pkg>` (`name=rrggbb;...`).";
          };
          overlayRefused = mkOption {
            type = nullOr types.bool;
            default = null;
            description = "Whether overlay application is refused (`ovno_<pkg>`).";
          };
          pageViews = mkOption {
            type = nullOr (types.listOf types.str);
            default = null;
            description = "View class/ID names for Dark Pages view-effect hooks (`pgview_<pkg>`).";
          };
        };
      });
      default = {};
      description = "Per-package BlackOut rules (`rc_*`, `ov_*`, `ovno_*`, `pgview_*`).";
    };

    extraSettings = mkOption {
      type = types.attrsOf types.anything;
      default = {};
      description = "Additional raw SharedPreferences keys merged into `blackout.xml` (`null` deletes a key).";
    };

    identity = mkOption {
      type = types.attrsOf types.str;
      default = config.extensions.identity;
      defaultText = lib.literalExpression "config.extensions.identity";
      description = "getprop values the connected device must report.";
    };
  };

  config = mkIf cfg.enable {
    extensions.packages."${prefix}-blackout" = pkgs.writeShellApplication {
      name = "${prefix}-blackout";
      runtimeInputs = [pkgs.android-tools pkgs.python3];
      text = ''
        export PYTHONPATH=${keyboardShared}:${shared}
        exec python3 -B ${shared}/blackout.py --manifest ${manifest} \
          ${lib.concatStringsSep " " (lib.mapAttrsToList (k: v: "--identity ${lib.escapeShellArg "${k}=${v}"}") cfg.identity)} "$@"
      '';
    };

    extensions.checks."${prefix}-blackout" =
      pkgs.runCommand "${prefix}-blackout-tests" {
        nativeBuildInputs = [pkgs.python3];
      } ''
        export PYTHONPATH=${keyboardShared}:${shared}
        python3 -B -m unittest discover -s ${shared} -p test_blackout.py
        python3 -B ${shared}/blackout.py --manifest ${manifest} --check-manifest
        touch "$out"
      '';
  };
}
