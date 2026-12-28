# Extension surface for nix-android devices (androidConfigurations.*).
#
# Upstream nix-android only converges what adb-shell primitives can reach
# (apps, settings, IMEs, permissions). Anything else a device needs, such as
# shared-storage payloads, settings imports or root tooling, is declared here
# as controller-side tools and tests. The consuming flake lifts
# `extensions.packages` / `extensions.checks` into its per-system `packages` /
# `checks`, so `nix run .#m1-keyboard` and `nix flake check` keep working.
#
# Modules take `pkgs` (the controller's nixpkgs, which the consumer sets via
# `_module.args`) as a module argument.
{
  config,
  lib,
  ...
}: let
  inherit (lib) mkOption types;
in {
  options.extensions = {
    deployment = mkOption {
      type = types.listOf (types.enum [
        "app-sounds"
        "blackout"
        "cucuto"
        "davx5"
        "enforcedoze"
        "keyboard"
        "koreader-deploy"
        "ksu"
        "launcher"
        "lightningdsp"
        "magisk"
        "managed-config"
        "morphe"
        "nexfusion"
        "ntfy"
        "rexpocket"
        "sounds"
        "syncthing"
        "titanium"
        "vector"
        "xgesture"
      ]);
      default = [];
      example = ["managed-config" "keyboard"];
      description = "Ordered tools to run after upstream plan and switch with `lib.withDeployment`. Each tool must be configured on this device.";
    };
    prefix = mkOption {
      type = types.str;
      default = lib.toLower config.device.name;
      defaultText = lib.literalExpression "lib.toLower config.device.name";
      description = "Prefix for this device's flake package and check names.";
    };
    identity = mkOption {
      type = types.attrsOf types.str;
      default = {};
      example = {"ro.product.model" = "CPH2767";};
      description = ''
        getprop values the connected device must report. The default `identity`
        of every reconciler that checks the device before changing it.
      '';
    };
    packages = mkOption {
      type = types.lazyAttrsOf types.package;
      default = {};
      description = "Controller-side tools for this device, exported as flake packages.";
    };
    checks = mkOption {
      type = types.lazyAttrsOf types.package;
      default = {};
      description = "Device-free tests for this device, exported as flake checks.";
    };
    shared = mkOption {
      type = types.attrsOf types.path;
      readOnly = true;
      default = {
        keyboard = ./keyboard;
        lib = ./lib;
      };
      defaultText = lib.literalExpression "{ keyboard = ./keyboard; lib = ./lib; }";
      description = ''
        Python helpers a device's own tools can put on `PYTHONPATH`:
        `keyboard` (`deploy`: AdbDevice, root_shell) and `lib` (`prefs` and the
        reconcilers).
      '';
    };
  };
}
