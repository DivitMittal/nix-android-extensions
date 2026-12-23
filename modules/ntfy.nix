# ntfy (io.heckel.ntfy) declarative SharedPreferences and topic subscriptions
# reconciler, applied over adb + root by ./lib/ntfy.py.
#
# Reconciles `shared_prefs/io.heckel.ntfy_preferences.xml` and the
# `Subscription` table in `databases/AppDatabase`. Private topics or server
# credentials can be passed at deploy time via `--subscriptions-file` /
# `--users-file` so tokens stay out of Nix and Git.
{
  config,
  lib,
  pkgs,
  ...
}: let
  inherit (lib) mkEnableOption mkIf mkOption types;
  cfg = config.extensions.ntfy;
  inherit (config.extensions) prefix;
  shared = ./lib;
  keyboardShared = ./keyboard;

  subscriptionSubmodule = types.submodule {
    options = {
      baseUrl = mkOption {
        type = types.str;
        default = cfg.defaultBaseUrl;
        defaultText = lib.literalExpression "config.extensions.ntfy.defaultBaseUrl";
        description = "ntfy server base URL (without trailing slash).";
      };
      topic = mkOption {
        type = types.str;
        example = "homelab-alerts";
        description = "Topic name on `baseUrl`.";
      };
      displayName = mkOption {
        type = types.nullOr types.str;
        default = null;
        description = "Optional custom display name in ntfy.";
      };
      instant = mkOption {
        type = types.bool;
        default = true;
        description = "Keep an instant-delivery connection open (recommended on F-Droid builds without FCM).";
      };
      minPriority = mkOption {
        type = types.int;
        default = 0;
        description = "Per-topic minimum priority override (0 = use global default, 1..5 = explicit priority).";
      };
      autoDelete = mkOption {
        type = types.int;
        default = -1;
        description = "Per-topic auto-delete seconds (-1 = use global default, 0 = never).";
      };
      insistent = mkOption {
        type = types.int;
        default = -1;
        description = "Per-topic insistent max-priority override (-1 = use global default, 0 = off, 1 = on).";
      };
      dedicatedChannels = mkOption {
        type = types.bool;
        default = false;
        description = "Create dedicated Android notification channels for this topic.";
      };
    };
  };

  manifest = pkgs.writeText "${prefix}-ntfy.json" (builtins.toJSON {
    inherit (cfg) package settings subscriptions;
  });
in {
  options.extensions.ntfy = {
    enable = mkEnableOption "declarative ntfy settings and topic subscriptions";

    package = mkOption {
      type = types.str;
      default = "io.heckel.ntfy";
      description = "ntfy Android package name.";
    };

    defaultBaseUrl = mkOption {
      type = types.str;
      default = "https://ntfy.sh";
      description = "Default ntfy server base URL for declared subscriptions.";
    };

    settings = mkOption {
      type = types.attrsOf types.anything;
      default = {};
      example = {
        DarkMode = "2";
        ConnectionProtocol = "ws";
        MinPriority = "1";
        UnifiedPushEnabled = true;
        BroadcastEnabled = true;
        AutoDelete = "2592000";
        AutoDownload = "1048576";
        InsistentMaxPriority = false;
      };
      description = "SharedPreferences keys merged into `io.heckel.ntfy_preferences.xml`.";
    };

    subscriptions = mkOption {
      type = types.listOf subscriptionSubmodule;
      default = [];
      description = "Topic subscriptions upserted into `databases/AppDatabase` (`Subscription` table).";
    };

    identity = mkOption {
      type = types.attrsOf types.str;
      default = config.extensions.identity;
      defaultText = lib.literalExpression "config.extensions.identity";
      description = "getprop values the connected device must report.";
    };
  };

  config = mkIf cfg.enable {
    extensions.packages."${prefix}-ntfy" = pkgs.writeShellApplication {
      name = "${prefix}-ntfy";
      runtimeInputs = [pkgs.android-tools pkgs.python3];
      text = ''
        export PYTHONPATH=${keyboardShared}:${shared}
        exec python3 -B ${shared}/ntfy.py --manifest ${manifest} \
          ${lib.concatStringsSep " " (lib.mapAttrsToList (k: v: "--identity ${lib.escapeShellArg "${k}=${v}"}") cfg.identity)} "$@"
      '';
    };

    extensions.checks."${prefix}-ntfy" =
      pkgs.runCommand "${prefix}-ntfy-tests" {
        nativeBuildInputs = [pkgs.python3];
      } ''
        export PYTHONPATH=${keyboardShared}:${shared}
        python3 -B -m unittest discover -s ${shared} -p test_ntfy.py
        python3 -B ${shared}/ntfy.py --manifest ${manifest} --check-manifest
        touch "$out"
      '';
  };
}
