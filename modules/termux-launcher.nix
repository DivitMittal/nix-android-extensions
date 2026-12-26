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
    inherit (cfg) package activity stores folders dock;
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
        This replaces every folder and dock app on the phone; use `folders` and `dock` to
        own only some of them.
        Refresh from the phone with `<prefix>-launcher --serial SERIAL dump-pinned`.
      '';
    };
    folders = mkOption {
      type = types.attrsOf (types.submodule ({name, ...}: {
        options = {
          title = mkOption {
            type = types.str;
            default = name;
            description = "Name shown under the folder.";
          };
          apps = mkOption {
            type = types.listOf types.str;
            description = ''
              1 to 36 apps, as `package` (each launcher icon of that app) or
              `package/activity` (one icon). Packages without an icon on the phone are skipped.
              Linux apps are `x11:linux/<desktop file id>` or `x11:linux/session:<id>`, and the
              launcher's own entries `launcher:entry/display` or `launcher:entry/terminal`.
              The launcher only shows folders of two or more.
            '';
          };
        };
      }));
      default = {};
      example = {
        chat = {
          title = "Chat";
          apps = ["chat.simplex.app" "org.telegram.messenger.web"];
        };
      };
      description = ''
        Launcher folders for apps this config names, stored on the phone with the id
        `nix-<name>`. An app listed here is taken out of every other folder. Everything
        else stays as set on the phone: other folders, apps added to these ones, their
        order, size and tint. What is dropped from here stays where it is on the phone.
      '';
    };
    dock = mkOption {
      type = types.listOf types.str;
      default = [];
      example = ["com.termux.launcher.nix" "launcher:entry/terminal"];
      description = ''
        Apps that must be on the dock, written as in `folders.<name>.apps`. Missing ones are
        added at the end; the order and the rest of the dock stay as set on the phone.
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
