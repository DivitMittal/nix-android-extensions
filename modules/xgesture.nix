# XGesture (com.slideindex.app) full DataStore + SharedPreferences reconciler,
# applied over adb + root by ./lib/xgesture.py.
#
# Reconciles `files/datastore/slide_index_settings.preferences_pb` (scalar
# settings, typed trigger handles, typed gesture rules), keeps XGesture's
# startup mirror XMLs in sync, and merges external SharedPreferences stores
# (`dock_settings.xml`, `multitouch_gesture_settings.xml`,
# `physical_key_gesture_settings.xml`, etc.).
{
  config,
  lib,
  pkgs,
  ...
}: let
  inherit (lib) mkEnableOption mkIf mkOption types;
  cfg = config.extensions.xgesture;
  inherit (config.extensions) prefix;
  shared = ./lib;
  keyboardShared = ./keyboard;

  inherit (types) nullOr;
  filterNulls = lib.filterAttrs (_: v: v != null);

  triggerHandleSubmodule = types.submodule ({name, ...}: {
    options = {
      id = mkOption {
        type = types.str;
        default = name;
        defaultText = lib.literalExpression "<name>";
        description = "Handle ID (the built-in handle is `default`).";
      };
      topFraction = mkOption {
        type = nullOr types.number;
        default = null;
        description = "Top/start offset fraction along the edge (0.0 to 1.0).";
      };
      heightFraction = mkOption {
        type = nullOr types.number;
        default = null;
        description = "Length fraction along the edge (0.0 to 1.0).";
      };
      enabled = mkOption {
        type = nullOr types.bool;
        default = null;
        description = "Whether this trigger handle is active.";
      };
      alignOppositeSide = mkOption {
        type = nullOr types.bool;
        default = null;
        description = "Mirror handle position with the opposite edge.";
      };
      alignOppositeDesign = mkOption {
        type = nullOr types.bool;
        default = null;
        description = "Mirror visual design with the opposite edge.";
      };
      alignOppositeGestures = mkOption {
        type = nullOr types.bool;
        default = null;
        description = "Share gesture bindings with the opposite edge handle.";
      };
      shortSwipeDistanceDp = mkOption {
        type = nullOr types.number;
        default = null;
        description = "Short swipe threshold in dp (default 60.0).";
      };
      longSwipeDistanceDp = mkOption {
        type = nullOr types.number;
        default = null;
        description = "Long swipe threshold in dp (default 120.0).";
      };
      edgeWidthDp = mkOption {
        type = nullOr types.number;
        default = null;
        description = "Explicit edge trigger width in dp (null inherits side default).";
      };
      passthrough = mkOption {
        type = nullOr types.bool;
        default = null;
        description = "Enable touch passthrough on this handle.";
      };
    };
  });

  gestureRuleSubmodule = types.submodule {
    options = {
      id = mkOption {
        type = nullOr types.str;
        default = null;
        description = "Optional explicit rule ID (defaults to `slot-<side>-<handleId>-<triggerId>`).";
      };
      side = mkOption {
        type = types.enum ["left" "right" "bottom" "top"];
        description = "Edge side for this gesture rule.";
      };
      handleId = mkOption {
        type = types.str;
        default = "default";
        description = "Trigger handle ID on `side`.";
      };
      trigger = mkOption {
        type = types.oneOf [types.str types.int];
        example = "short_swipe_in";
        description = "Trigger type name (e.g. `short_swipe_in`, `long_swipe_in`, `short_single_tap`) or integer ID.";
      };
      action = mkOption {
        type = types.oneOf [types.str types.int];
        example = "back";
        description = "Action name (e.g. `back`, `home`, `recents`, `task_switcher`, `floating_pointer`) or integer ID.";
      };
      body = mkOption {
        type = types.str;
        default = "";
        description = "Optional action payload string (e.g. package name, panel ID, component ID).";
      };
      priority = mkOption {
        type = types.int;
        default = 0;
        description = "Rule priority.";
      };
      enabled = mkOption {
        type = types.bool;
        default = true;
        description = "Whether this rule is enabled.";
      };
      triggerMode = mkOption {
        type = types.oneOf [(types.enum ["default" "on_release" "continuous" "immediate"]) types.int];
        default = "default";
        description = "Trigger dispatch mode (`default`, `on_release`, `continuous`, `immediate`, or integer ID).";
      };
    };
  };

  serializeHandles = handles:
    lib.mapAttrsToList (_: filterNulls) handles;

  stores =
    lib.optionalAttrs (cfg.dock != {}) {dock_settings = cfg.dock;}
    // lib.optionalAttrs (cfg.multitouch != {}) {multitouch_gesture_settings = cfg.multitouch;}
    // lib.optionalAttrs (cfg.physicalKey != {}) {physical_key_gesture_settings = cfg.physicalKey;}
    // cfg.extraStores;

  manifest = pkgs.writeText "${prefix}-xgesture.json" (builtins.toJSON {
    inherit (cfg) package datastore settings replaceRules;
    triggers = {
      left = serializeHandles cfg.triggers.left;
      right = serializeHandles cfg.triggers.right;
      bottom = serializeHandles cfg.triggers.bottom;
      top = serializeHandles cfg.triggers.top;
    };
    gestures = map filterNulls cfg.gestures;
    inherit stores;
  });
in {
  options.extensions.xgesture = {
    enable = mkEnableOption "declarative XGesture configuration (DataStore, triggers, gesture rules, dock, multitouch, physical keys)";

    package = mkOption {
      type = types.str;
      default = "com.slideindex.app";
      description = "XGesture Android package name.";
    };

    datastore = mkOption {
      type = types.str;
      default = "slide_index_settings";
      description = "AndroidX Preferences DataStore name inside `files/datastore/`.";
    };

    settings = mkOption {
      type = types.attrsOf types.anything;
      default = {};
      example = {
        service_enabled = true;
        privilege_mode = "root";
        accessibility_keep_alive = true;
        hide_from_recents = true;
        predictive_back_enabled = true;
        system_gesture_takeover_sides = true;
        system_gesture_takeover_bottom = true;
        system_gesture_takeover_top = false;
      };
      description = ''
        Scalar DataStore keys merged into `slide_index_settings.preferences_pb`.
        Mirror XMLs (`gesture_service_enabled_mirror.xml`,
        `predictive_back_startup_mirror.xml`, `shake_enabled_mirror.xml`) are
        updated automatically when their corresponding keys are declared.
      '';
    };

    triggers = {
      left = mkOption {
        type = types.attrsOf triggerHandleSubmodule;
        default = {};
        description = "Left-edge trigger handles (`left_trigger_handles`), merged by handle ID.";
      };
      right = mkOption {
        type = types.attrsOf triggerHandleSubmodule;
        default = {};
        description = "Right-edge trigger handles (`right_trigger_handles`), merged by handle ID.";
      };
      bottom = mkOption {
        type = types.attrsOf triggerHandleSubmodule;
        default = {};
        description = "Bottom-edge trigger handles (`bottom_trigger_handles`), merged by handle ID.";
      };
      top = mkOption {
        type = types.attrsOf triggerHandleSubmodule;
        default = {};
        description = "Top-edge trigger handles (`top_trigger_handles`), merged by handle ID.";
      };
    };

    gestures = mkOption {
      type = types.listOf gestureRuleSubmodule;
      default = [];
      description = "Edge gesture rules encoded into `gesture_rules` (merged by rule ID unless `replaceRules = true`).";
    };

    replaceRules = mkOption {
      type = types.bool;
      default = false;
      description = "When true, `gestures` replaces the entire `gesture_rules` set instead of merging by rule ID.";
    };

    dock = mkOption {
      type = types.attrsOf types.anything;
      default = {};
      description = "SharedPreferences keys merged into `dock_settings.xml`.";
    };

    multitouch = mkOption {
      type = types.attrsOf types.anything;
      default = {};
      description = "SharedPreferences keys merged into `multitouch_gesture_settings.xml`.";
    };

    physicalKey = mkOption {
      type = types.attrsOf types.anything;
      default = {};
      description = "SharedPreferences keys merged into `physical_key_gesture_settings.xml`.";
    };

    extraStores = mkOption {
      type = types.attrsOf (types.attrsOf types.anything);
      default = {};
      description = "Additional SharedPreferences XML files (without `.xml`) to merge inside `shared_prefs/`.";
    };

    identity = mkOption {
      type = types.attrsOf types.str;
      default = config.extensions.identity;
      defaultText = lib.literalExpression "config.extensions.identity";
      description = "getprop values the connected device must report.";
    };
  };

  config = mkIf cfg.enable {
    extensions.packages."${prefix}-xgesture" = pkgs.writeShellApplication {
      name = "${prefix}-xgesture";
      runtimeInputs = [pkgs.android-tools pkgs.python3];
      text = ''
        export PYTHONPATH=${keyboardShared}:${shared}
        exec python3 -B ${shared}/xgesture.py --manifest ${manifest} \
          ${lib.concatStringsSep " " (lib.mapAttrsToList (k: v: "--identity ${lib.escapeShellArg "${k}=${v}"}") cfg.identity)} "$@"
      '';
    };

    extensions.checks."${prefix}-xgesture" =
      pkgs.runCommand "${prefix}-xgesture-tests" {
        nativeBuildInputs = [pkgs.python3];
      } ''
        export PYTHONPATH=${keyboardShared}:${shared}
        python3 -B -m unittest discover -s ${shared} -p test_xgesture.py
        python3 -B ${shared}/xgesture.py --manifest ${manifest} --check-manifest
        touch "$out"
      '';
  };
}
