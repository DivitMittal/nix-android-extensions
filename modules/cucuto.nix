# Cucuto (app.mauri.cucuto) declarative sound packs, repositories,
# per-contact voice/ringtone assignments, and DataStore settings reconciler,
# applied over adb + root by ./lib/cucuto.py.
#
# Reconciles:
#   - `files/datastore/settings.preferences_pb` (`routing_enabled`, etc.)
#   - `files/packs/<packId>/<version>/` + `installed_packs` table in `cucuto.db`
#   - `repositories` table in `cucuto.db`
#   - `contacts`, `contact_keys`, `assignments`, and `phone_ringtones` tables
#
# Private contact identifiers (phone numbers, WhatsApp JIDs/LIDs) can be kept
# out of Nix/Git by passing `--contacts-file /path/to/contacts.json` at runtime
# (or pointing `contactsFile` at a private path).
#
# After apply, launches Cucuto once so its `RoutingPublisher` rebuilds and
# publishes the routing table to Vector/LSPosed remote preferences.
{
  config,
  lib,
  pkgs,
  ...
}: let
  inherit (lib) mkEnableOption mkIf mkOption types;
  cfg = config.extensions.cucuto;
  inherit (config.extensions) prefix;
  shared = ./lib;
  keyboardShared = ./keyboard;

  inherit (types) nullOr;

  unpackPack = name: pack:
    if pack.path != null
    then pack.path
    else
      pkgs.runCommand "cucuto-pack-${name}" {
        nativeBuildInputs = [pkgs.unzip];
        src = pkgs.fetchurl {
          inherit (pack) url hash;
        };
      } ''
        mkdir -p "$out"
        unzip -q "$src" -d "$out"
        # Some archives wrap contents in a single top-level directory.
        if [ ! -f "$out/pack.json" ]; then
          nested=$(find "$out" -mindepth 2 -maxdepth 2 -name pack.json | head -n 1)
          if [ -n "$nested" ]; then
            dir=$(dirname "$nested")
            mv "$dir"/* "$out"/
            rmdir "$dir" 2>/dev/null || true
          fi
        fi
        test -f "$out/pack.json"
      '';

  packSubmodule = types.submodule {
    options = {
      path = mkOption {
        type = nullOr types.path;
        default = null;
        description = "Local directory or Nix derivation containing an unpacked Cucuto pack (`pack.json` + clips).";
      };
      url = mkOption {
        type = nullOr types.str;
        default = null;
        description = "URL of a `.cucuto` / `.zip` sound pack archive to fetch and unpack in Nix.";
      };
      hash = mkOption {
        type = nullOr types.str;
        default = null;
        description = "SRI hash for `url`.";
      };
      repositoryUrl = mkOption {
        type = nullOr types.str;
        default = null;
        description = "Optional repository URL recorded on the `installed_packs` row.";
      };
      downloadUrl = mkOption {
        type = nullOr types.str;
        default = null;
        description = "Optional download URL recorded on the `installed_packs` row (defaults to `url`).";
      };
    };
  };

  repositorySubmodule = types.submodule {
    options = {
      url = mkOption {
        type = types.str;
        example = "https://cucuto.mauri.app/repo/index.json";
        description = "Repository index JSON URL.";
      };
      name = mkOption {
        type = types.str;
        description = "Display name shown in Cucuto's Discover tab.";
      };
      isDefault = mkOption {
        type = types.bool;
        default = false;
        description = "Whether this repository is marked as default.";
      };
      enabled = mkOption {
        type = types.bool;
        default = true;
        description = "Whether this repository is enabled.";
      };
      authType = mkOption {
        type = types.str;
        default = "NONE";
        description = "Repository auth type (`NONE`, etc.).";
      };
    };
  };

  contactKeySubmodule = types.submodule {
    options = {
      packageName = mkOption {
        type = types.str;
        default = "";
        example = "com.whatsapp";
        description = "Messaging app package name (empty string for generic `PHONE_NUMBER` keys).";
      };
      kind = mkOption {
        type = types.str;
        example = "PHONE_JID";
        description = "Key kind (`PHONE_NUMBER`, `PHONE_JID`, `LID`, etc.).";
      };
      value = mkOption {
        type = types.str;
        description = "Contact identifier value for `kind`.";
      };
      displayName = mkOption {
        type = nullOr types.str;
        default = null;
        description = "Optional key-level display name.";
      };
    };
  };

  voiceSubmodule = types.submodule {
    options = {
      packId = mkOption {
        type = types.str;
        example = "app.mauri.demo.chiptune-critters";
        description = "Installed sound pack ID.";
      };
      characterId = mkOption {
        type = types.str;
        example = "frog";
        description = "Character ID inside `packId`.";
      };
      disabledClips = mkOption {
        type = types.listOf types.str;
        default = [];
        description = "Clip paths disabled for this contact.";
      };
      hapticOverride = mkOption {
        type = nullOr types.str;
        default = null;
        description = "Optional JSON haptic override string.";
      };
    };
  };

  ringtoneSubmodule = types.submodule {
    options = {
      packId = mkOption {
        type = nullOr types.str;
        default = null;
        description = "Pack ID for call ringtone (null when following voice or system).";
      };
      characterId = mkOption {
        type = nullOr types.str;
        default = null;
        description = "Character ID for call ringtone.";
      };
      mode = mkOption {
        type = types.str;
        default = "RANDOM";
        description = "Ringtone selection mode.";
      };
      variant = mkOption {
        type = nullOr types.str;
        default = null;
        description = "Specific ringtone variant file if fixed.";
      };
      followsVoice = mkOption {
        type = types.bool;
        default = true;
        description = "Whether the ringtone follows the contact's voice assignment.";
      };
      rules = mkOption {
        type = nullOr types.str;
        default = null;
        description = "Optional serialized ringtone rules JSON.";
      };
      choice = mkOption {
        type = types.str;
        default = "CHARACTER";
        description = "Ringtone choice kind (`CHARACTER`, etc.).";
      };
    };
  };

  contactSubmodule = types.submodule ({name, ...}: {
    options = {
      displayName = mkOption {
        type = types.str;
        default = name;
        defaultText = lib.literalExpression "<name>";
        description = "Contact display name in Cucuto.";
      };
      isGroup = mkOption {
        type = types.bool;
        default = false;
        description = "Whether this entry represents a group conversation.";
      };
      groupPolicy = mkOption {
        type = types.str;
        default = "GROUP";
        description = "Group routing policy (`GROUP`, etc.).";
      };
      keys = mkOption {
        type = types.listOf contactKeySubmodule;
        default = [];
        description = "Contact keys (`PHONE_NUMBER`, `PHONE_JID`, `LID`, etc.) matched by Cucuto.";
      };
      voice = mkOption {
        type = nullOr voiceSubmodule;
        default = null;
        description = "Notification voice assignment for this contact.";
      };
      ringtone = mkOption {
        type = nullOr ringtoneSubmodule;
        default = null;
        description = "Optional phone ringtone assignment for this contact.";
      };
    };
  });

  resolvedPacks = lib.mapAttrsToList (name: pack:
    assert (pack.path != null) != (pack.url != null); {
      inherit name;
      dir = toString (unpackPack name pack);
      inherit (pack) repositoryUrl;
      downloadUrl =
        if pack.downloadUrl != null
        then pack.downloadUrl
        else pack.url;
    })
  cfg.packs;

  manifest = pkgs.writeText "${prefix}-cucuto.json" (builtins.toJSON {
    inherit (cfg) package datastore settings repositories removeUndeclaredPacks;
    packs = resolvedPacks;
    contacts = lib.mapAttrsToList (_: c: c) cfg.contacts;
  });
in {
  options.extensions.cucuto = {
    enable = mkEnableOption "declarative Cucuto sound packs, repositories, and per-contact voice routing";

    package = mkOption {
      type = types.str;
      default = "app.mauri.cucuto";
      description = "Cucuto Android package name.";
    };

    datastore = mkOption {
      type = types.str;
      default = "settings";
      description = "AndroidX Preferences DataStore name inside `files/datastore/`.";
    };

    settings = mkOption {
      type = types.attrsOf types.anything;
      default = {
        routing_enabled = true;
      };
      description = "DataStore keys merged into `settings.preferences_pb` (e.g. `routing_enabled`, `onboarding_completed`).";
    };

    repositories = mkOption {
      type = types.listOf repositorySubmodule;
      default = [];
      description = "Pack repositories upserted into `cucuto.db` (`repositories` table).";
    };

    packs = mkOption {
      type = types.attrsOf packSubmodule;
      default = {};
      description = "Declarative sound packs installed into `files/packs/<packId>/<version>/` and registered in `installed_packs`.";
    };

    removeUndeclaredPacks = mkOption {
      type = types.bool;
      default = false;
      description = "When true, remove installed packs not listed in `packs`.";
    };

    contacts = mkOption {
      type = types.attrsOf contactSubmodule;
      default = {};
      description = ''
        Per-contact voice and ringtone assignments upserted into `cucuto.db`.
        For private phone numbers / JIDs, you can keep this empty and pass
        `--contacts-file /path/to/contacts.json` at deploy time instead.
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
    extensions.packages."${prefix}-cucuto" = pkgs.writeShellApplication {
      name = "${prefix}-cucuto";
      runtimeInputs = [pkgs.android-tools pkgs.python3];
      text = ''
        export PYTHONPATH=${keyboardShared}:${shared}
        exec python3 -B ${shared}/cucuto.py --manifest ${manifest} \
          ${lib.concatStringsSep " " (lib.mapAttrsToList (k: v: "--identity ${lib.escapeShellArg "${k}=${v}"}") cfg.identity)} "$@"
      '';
    };

    extensions.checks."${prefix}-cucuto" =
      pkgs.runCommand "${prefix}-cucuto-tests" {
        nativeBuildInputs = [pkgs.python3];
      } ''
        export PYTHONPATH=${keyboardShared}:${shared}
        python3 -B -m unittest discover -s ${shared} -p test_cucuto.py
        python3 -B ${shared}/cucuto.py --manifest ${manifest} --check-manifest
        touch "$out"
      '';
  };
}
