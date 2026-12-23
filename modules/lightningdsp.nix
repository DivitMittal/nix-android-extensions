# LightningDSP / JamesDSP (`com.lightning.dsp` or `me.timschneeberger.rootlessjamesdsp`)
# declarative SharedPreferences and Presets reconciler, applied over adb + root by
# ./lib/lightningdsp.py.
#
# Reconciles `shared_prefs/application.xml`, active `shared_prefs/dsp_*.xml`, and
# named preset archives under `/storage/emulated/0/Android/data/<package>/files/Presets/<name>.tar`.
{
  config,
  lib,
  pkgs,
  ...
}: let
  inherit (lib) mkEnableOption mkIf mkOption types;
  cfg = config.extensions.lightningdsp;
  inherit (config.extensions) prefix;
  shared = ./lib;
  keyboardShared = ./keyboard;

  manifest = pkgs.writeText "${prefix}-lightningdsp.json" (builtins.toJSON {
    inherit (cfg) package settings activePreset dsp presets prunePresets;
  });
in {
  options.extensions.lightningdsp = {
    enable = mkEnableOption "declarative LightningDSP / JamesDSP settings and presets";

    package = mkOption {
      type = types.str;
      default = "com.lightning.dsp";
      description = "LightningDSP (or RootlessJamesDSP) Android package name.";
    };

    settings = mkOption {
      type = types.attrsOf types.anything;
      default = {};
      example = {
        appearance_pure_black = true;
        appearance_app_theme = "MONET";
      };
      description = "SharedPreferences keys merged into `shared_prefs/application.xml`.";
    };

    activePreset = mkOption {
      type = types.nullOr types.str;
      default = null;
      example = "Voice";
      description = "Optional preset name from `presets` to apply to active `shared_prefs/dsp_*.xml` stores.";
    };

    dsp = mkOption {
      type = types.attrsOf (types.attrsOf types.anything);
      default = {};
      description = "Explicit `dsp_*` SharedPreferences stores merged on top of `activePreset` into `shared_prefs/<store>.xml`.";
    };

    presets = mkOption {
      type = types.attrsOf (types.attrsOf (types.attrsOf types.anything));
      default = {};
      example = {
        Voice = {
          dsp_output_control = {
            output_postgain = 15.0;
            limiter_threshold = -0.1;
            limiter_release = 47.01352;
          };
          dsp_equalizer = {
            eq_enable = true;
            eq_filter_type = "0";
            eq_interpolation = "0";
          };
        };
      };
      description = "Named presets written as deterministic `<name>.tar` archives under `/storage/emulated/0/Android/data/<package>/files/Presets/`.";
    };

    prunePresets = mkOption {
      type = types.bool;
      default = false;
      description = "Delete undeclared `.tar` files from the app's `Presets/` directory.";
    };

    identity = mkOption {
      type = types.attrsOf types.str;
      default = config.extensions.identity;
      defaultText = lib.literalExpression "config.extensions.identity";
      description = "getprop values the connected device must report.";
    };
  };

  config = mkIf cfg.enable {
    extensions.packages."${prefix}-lightningdsp" = pkgs.writeShellApplication {
      name = "${prefix}-lightningdsp";
      runtimeInputs = [pkgs.android-tools pkgs.python3];
      text = ''
        export PYTHONPATH=${keyboardShared}:${shared}
        exec python3 -B ${shared}/lightningdsp.py --manifest ${manifest} \
          ${lib.concatStringsSep " " (lib.mapAttrsToList (k: v: "--identity ${lib.escapeShellArg "${k}=${v}"}") cfg.identity)} "$@"
      '';
    };

    extensions.checks."${prefix}-lightningdsp" =
      pkgs.runCommand "${prefix}-lightningdsp-tests" {
        nativeBuildInputs = [pkgs.python3];
      } ''
        export PYTHONPATH=${keyboardShared}:${shared}
        python3 -B -m unittest discover -s ${shared} -p test_lightningdsp.py
        python3 -B ${shared}/lightningdsp.py --manifest ${manifest} --check-manifest
        touch "$out"
      '';
  };
}
