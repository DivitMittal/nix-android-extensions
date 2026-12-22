# Termux Launcher (com.termux.launcher.nix) SharedPreferences reconciler,
# applied over adb + root by ./lib/termux_launcher.py.
#
# Keys not declared are left alone; `null` removes a key. Values may be
# primitives, `{ type = "long"; value = N; }`, `{ json = ...; }`, or
# `{ jsonMerge = { ... }; }` (deep-merged into an existing JSON object).
# Applying disables and force-stops the launcher, closing open terminal sessions.
{
  config,
  lib,
  pkgs,
  ...
}: let
  inherit (lib) mkEnableOption mkIf mkOption types;
  cfg = config.extensions.termux-launcher;
  inherit (config.extensions) prefix;
  shared = ./lib;
  keyboardShared = ./keyboard;
  manifest = pkgs.writeText "${prefix}-launcher.json" (builtins.toJSON {
    inherit (cfg) package activity stores;
    pinnedItems =
      if cfg.pinnedItems == null
      then null
      else builtins.fromJSON (builtins.readFile cfg.pinnedItems);
  });
in {
  options.extensions.termux-launcher = {
    enable = mkEnableOption "declarative Termux Launcher settings";
    package = mkOption {
      type = types.str;
      default = "com.termux.launcher.nix";
      description = "Termux Launcher Android package name.";
    };
    activity = mkOption {
      type = types.str;
      default = "com.termux.app.TermuxActivity";
      description = "Launcher activity restarted after applying settings.";
    };
    stores = mkOption {
      type = types.attrsOf (types.attrsOf types.anything);
      default = {};
      example = {
        main = {
          terminal_engine = "ghostty";
          x11_display_dpi = 312;
        };
        layouts.home.jsonMerge = {
          dock_design = "glass_tray";
          portrait."dress.status_bar" = false;
        };
      };
      description = ''
        SharedPreferences stores to merge (`main` maps to `<package>_preferences.xml`).
        Undeclared keys are kept; `null` deletes a key.
      '';
    };
    pinnedItems = mkOption {
      type = types.nullOr types.path;
      default = null;
      description = ''
        Optional path to a JSON file reconciled against `main.app_launcher_pinned_items_v2`.
        Refresh from the phone with `<prefix>-launcher --serial SERIAL dump-pinned`.
      '';
    };
    identity = mkOption {
      type = types.attrsOf types.str;
      default = config.extensions.identity;
      defaultText = lib.literalExpression "config.extensions.identity";
      description = "getprop values the connected device must report.";
    };
  };

  config = mkIf cfg.enable {
    extensions.packages."${prefix}-launcher" = pkgs.writeShellApplication {
      name = "${prefix}-launcher";
      runtimeInputs = [pkgs.android-tools pkgs.python3];
      text = ''
        export PYTHONPATH=${keyboardShared}:${shared}
        exec python3 -B ${shared}/termux_launcher.py --manifest ${manifest} \
          ${lib.concatStringsSep " " (lib.mapAttrsToList (k: v: "--identity ${lib.escapeShellArg "${k}=${v}"}") cfg.identity)} "$@"
      '';
    };

    extensions.checks."${prefix}-launcher" =
      pkgs.runCommand "${prefix}-launcher-tests" {
        nativeBuildInputs = [pkgs.python3];
      } ''
        export PYTHONPATH=${keyboardShared}:${shared}
        python3 -B -m unittest discover -s ${shared} -p test_termux_launcher.py
        python3 -B ${shared}/termux_launcher.py --manifest ${manifest} --check-manifest
        touch "$out"
      '';
  };
}
