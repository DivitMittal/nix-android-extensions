# NexFusion (a092devs/NexFusion): runtime patches for official apps, loaded as
# a Vector (LSPosed) module on rooted Zygisk phones. Nothing is reinstalled or
# re-signed, so it is the rooted counterpart of extensions.morphe.
#
# `nix run .#<prefix>-nexfusion -- --serial SERIAL plan|apply` (./lib/nexfusion.py):
#   - merges `sources` into the manager's patch sources (a GitHub repo whose
#     latest release carries `.nxb` assets, or a bundle JSON URL), keeping the
#     state the app writes and any source added by hand;
#   - writes `patches` as Vector remote preferences (`<bundle>/<patch>` in the
#     target app's group), which the hooked apps read when they start;
#   - with a source `version`, fails until that release is installed. NexFusion
#     installs bundles itself (Patches tab), as it syncs them into Vector.
#
# Evaluation refuses an app that extensions.morphe also mounts, and, when the
# root manager declares Vector scopes, an app outside NexFusion's scope.
{
  config,
  lib,
  pkgs,
  ...
}: let
  inherit (lib) mkEnableOption mkIf mkOption types;
  cfg = config.extensions.nexfusion;
  inherit (config.extensions) prefix;
  shared = ./lib;
  keyboardShared = ./keyboard;

  targets = lib.unique (lib.concatMap lib.attrNames (lib.attrValues cfg.patches));

  # Vector scopes from whichever root manager the device uses, or null when
  # the device does not manage them declaratively.
  rootScopes = lib.findFirst (s: s != null) null (map (backend:
    if config.extensions.${backend}.enable or false
    then config.extensions.${backend}.vectorScopes or null
    else null) ["kernelsu" "magisk"]);
  scope =
    if rootScopes == null
    then null
    else rootScopes.${cfg.package} or [];
  outOfScope =
    if scope == null
    then []
    else lib.subtractLists scope targets;

  morphe = config.extensions.morphe or {enable = false;};
  morpheApps =
    if morphe.enable
    then lib.attrNames (lib.filterAttrs (_: a: a.enable) morphe.apps)
    else [];
  doubled = lib.intersectLists morpheApps targets;

  manifest = pkgs.writeText "${prefix}-nexfusion.json" (builtins.toJSON {
    inherit (cfg) package patches;
    sources =
      lib.mapAttrs (_: s: {
        inherit (s) name url prerelease enabled version;
      })
      cfg.sources;
  });

  checked =
    if doubled != []
    then throw "extensions.nexfusion: ${lib.concatStringsSep ", " doubled} also mounted by extensions.morphe; patch an app with one of them"
    else if outOfScope != []
    then throw "extensions.nexfusion: ${lib.concatStringsSep ", " outOfScope} not in the Vector scope of ${cfg.package}"
    else manifest;
in {
  options.extensions.nexfusion = {
    enable = mkEnableOption "declarative NexFusion patch sources and switches (needs root and Vector)";

    package = mkOption {
      type = types.str;
      default = "io.github.a092devs.nexfusion";
      description = "Package name of the NexFusion manager, which is also its Vector module.";
    };

    sources = mkOption {
      type = types.attrsOf (types.submodule ({name, ...}: {
        options = {
          name = mkOption {
            type = types.str;
            default = name;
            defaultText = lib.literalExpression "<id>";
            description = "Name shown in NexFusion's Patches tab.";
          };
          url = mkOption {
            type = types.str;
            example = "DivitMittal/morphe-nexfusion";
            description = "`owner/repo` (bundles from its latest release's `.nxb` assets) or an https bundle JSON URL.";
          };
          prerelease = mkOption {
            type = types.bool;
            default = false;
            description = "Also consider GitHub pre-releases.";
          };
          enabled = mkOption {
            type = types.bool;
            default = true;
            description = "Use this source for discovery and updates.";
          };
          version = mkOption {
            type = types.nullOr types.str;
            default = null;
            example = "1.0.2";
            description = "Release that must be installed from this source. `apply` fails until it is.";
          };
        };
      }));
      default = {};
      description = "Patch sources by id. Sources added in the app and not declared here are kept.";
    };

    patches = mkOption {
      type = types.attrsOf (types.attrsOf (types.attrsOf types.bool));
      default = {};
      example = {
        "io.github.a092devs.nexfusion.bundle.m1"."com.bereal.ft"."Hide ads" = true;
      };
      description = ''
        Patch switches: bundle id, then target app package, then patch name. Only
        declared switches are written; the rest keep the bundle's `use` default
        or what was set in the app.
      '';
    };

    targets = mkOption {
      type = types.listOf types.str;
      readOnly = true;
      default = targets;
      defaultText = lib.literalExpression "app packages named in patches";
      description = "Apps the declared switches cover; each must be in NexFusion's Vector scope.";
    };

    identity = mkOption {
      type = types.attrsOf types.str;
      default = config.extensions.identity;
      defaultText = lib.literalExpression "config.extensions.identity";
      description = "getprop values the connected device must report.";
    };
  };

  config = mkIf cfg.enable {
    extensions.packages."${prefix}-nexfusion" = pkgs.writeShellApplication {
      name = "${prefix}-nexfusion";
      runtimeInputs = [pkgs.android-tools pkgs.python3];
      text = ''
        export PYTHONPATH=${keyboardShared}:${shared}
        exec python3 -B ${shared}/nexfusion.py --manifest ${checked} \
          ${lib.concatStringsSep " " (lib.mapAttrsToList (k: v: "--identity ${lib.escapeShellArg "${k}=${v}"}") cfg.identity)} "$@"
      '';
    };

    extensions.checks."${prefix}-nexfusion" =
      pkgs.runCommand "${prefix}-nexfusion-tests" {
        nativeBuildInputs = [pkgs.python3];
      } ''
        export PYTHONPATH=${keyboardShared}:${shared}
        python3 -B -m unittest discover -s ${shared} -p test_nexfusion.py
        python3 -B ${shared}/nexfusion.py --manifest ${checked} --check-manifest
        touch "$out"
      '';
  };
}
