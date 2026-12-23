# Vector (LSPosed) module switches, merged into each module's store over adb +
# root by ./lib/vectorprefs.py.
#
# `module` picks a store the reconciler knows (package and prefs file, pinned to
# the installed build). Only the keys declared in `settings` are written. Keys
# left out are not touched, and keys the app wrote on its own are kept.
{
  config,
  lib,
  pkgs,
  ...
}: let
  inherit (lib) mkEnableOption mkIf mkOption types;
  cfg = config.extensions.vector;
  inherit (config.extensions) prefix;
  shared = ./lib;
  keyboardShared = ./keyboard;
  # Package and prefs file per module. Allowed keys live in lib/vectorprefs.py,
  # and the check below rejects a key that store does not list. `datastore:NAME`
  # is files/datastore/NAME.preferences_pb; `vector:GROUP` is Vector remote prefs.
  stores = {
    waenhancer = {
      package = "com.wmods.wppenhacer";
      file = "com.wmods.wppenhacer_preferences.xml";
    };
    instaeclipse = {
      package = "ps.reso.instaeclipse";
      file = "instaeclipse_prefs.xml";
    };
    # Not a SharedPreferences file. XposedInit reads getRemotePreferences("features"),
    # which Vector keeps as Java-serialized rows in modules_config.db.
    telgami = {
      package = "com.aoya.telegami";
      file = "vector:features";
    };
    xgesture = {
      package = "com.slideindex.app";
      file = "datastore:slide_index_settings";
    };
    blackout = {
      package = "com.umutk.blackout";
      file = "blackout.xml";
    };
    aanext = {
      package = "io.github.rushiranpise.aanext";
      file = "settings.xml";
    };
    cucuto = {
      package = "app.mauri.cucuto";
      file = "datastore:settings";
    };
    onextbox = {
      package = "com.mi.onextbox";
      file = "vector:lsp_features";
    };
    rex = {
      package = "one.dot.rex";
      file = "vector:rex_config";
    };
    cleanshare = {
      package = "eu.hxreborn.cleanshare";
      file = "vector:cleanshare";
    };
    amznkiller = {
      package = "eu.hxreborn.amznkiller";
      file = "vector:amznkiller";
    };
    eta = {
      package = "io.github.mangi.eta";
      file = "vector:eta_prefs";
    };
    inxlocker = {
      package = "io.github.chimio.inxlocker";
      file = "vector:selected_installer_package";
    };
  };
  settingType = types.oneOf [types.bool types.int types.float types.str (types.listOf types.str)];
  manifestFor = name: declared:
    pkgs.writeText "${prefix}-vector-${name}.json" (builtins.toJSON {
      inherit (stores.${name}) package file;
      inherit (declared) settings;
    });
  manifests =
    lib.mapAttrs (name: declared: manifestFor name declared) cfg.modules;
in {
  options.extensions.vector = {
    enable = mkEnableOption "declarative Vector module settings";
    modules = mkOption {
      type = types.attrsOf (types.submodule {
        options.settings = mkOption {
          type = types.attrsOf settingType;
          default = {};
          example = {
            service_enabled = true;
            left_edge_enabled = true;
          };
          description = "Switches merged over the store's defaults. Keys must exist in that store.";
        };
      });
      default = {};
      example = {
        xgesture.settings.service_enabled = true;
        cucuto.settings.routing_enabled = true;
      };
      description = "Vector modules to reconcile, by the name known to lib/vectorprefs.py.";
    };
    identity = mkOption {
      type = types.attrsOf types.str;
      default = config.extensions.identity;
      defaultText = lib.literalExpression "config.extensions.identity";
      description = "getprop values the connected device must report.";
    };
  };

  config = mkIf cfg.enable {
    extensions.packages."${prefix}-vector" = pkgs.writeShellApplication {
      name = "${prefix}-vector";
      runtimeInputs = [pkgs.android-tools pkgs.python3];
      text = ''
        export PYTHONPATH=${keyboardShared}:${shared}
        status=0
        ${lib.concatStringsSep "\n" (lib.mapAttrsToList (_name: manifest: ''
            python3 -B ${shared}/vectorprefs.py --manifest ${manifest} \
              ${lib.concatStringsSep " " (lib.mapAttrsToList (k: v: "--identity ${lib.escapeShellArg "${k}=${v}"}") cfg.identity)} "$@" \
              || status=$?
          '')
          manifests)}
        exit "$status"
      '';
    };

    extensions.checks."${prefix}-vector" =
      pkgs.runCommand "${prefix}-vector-tests" {
        nativeBuildInputs = [pkgs.python3];
      } ''
        export PYTHONPATH=${keyboardShared}:${shared}
        python3 -B -m unittest discover -s ${shared} -p test_vectorprefs.py
        ${lib.concatMapStringsSep "\n" (manifest: ''
          python3 -B ${shared}/vectorprefs.py --manifest ${manifest} --check-manifest
        '') (lib.attrValues manifests)}
        touch "$out"
      '';
  };
}
