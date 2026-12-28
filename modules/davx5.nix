# DAVx5 (at.bitfire.davdroid) accounts, generated from the same home-manager
# `accounts.email.accounts` as the Thunderbird import and applied by
# ./lib/davx5.py.
#
# DAVx5 has no account import, but its login screen accepts the address, user
# name and password from the intent that opens it. `apply` opens that screen once
# per missing account, so what is left on the phone is Login and Finish. App
# passwords come from a command run on the controller at that moment (by default
# each account's `passwordCommand`) and never enter the store.
#
# Accounts with authMethod 10 (Google OAuth2, Microsoft 365) have no app password
# and are left out, as are mail providers without an entry in `servers`.
{
  config,
  lib,
  pkgs,
  ...
}: let
  inherit (lib) mkEnableOption mkIf mkOption types;
  cfg = config.extensions.davx5;
  inherit (config.extensions) prefix;
  shared = ./lib;
  keyboardShared = ./keyboard;
  python = pkgs.python3.withPackages (ps: [ps.dnspython]);

  isOAuth = a: ((a.thunderbird.settings or (_: {})) "x")."mail.server.server_x.authMethod" or null == 10;
  override = name:
    cfg.overrides.${
      name
    } or {
      urls = null;
      services = ["caldav" "carddav"];
    };
  urls = name: a:
    if (override name).urls != null
    then (override name).urls
    else map (lib.replaceStrings ["%u"] [a.userName]) (cfg.servers.${a.imap.host} or []);
  accounts = lib.filterAttrs (name: a: !isOAuth a && urls name a != []) cfg.accounts;
  manifest = pkgs.writeText "${prefix}-davx5.json" (builtins.toJSON {
    inherit (cfg) package preselect;
    accounts =
      lib.mapAttrsToList (name: a: {
        inherit name;
        username = a.userName;
        passwordCommand = cfg.passwordCommand name;
        urls = urls name a;
        inherit (override name) services;
      })
      accounts;
  });
in {
  options.extensions.davx5 = {
    enable = mkEnableOption "DAVx5 accounts for calendars and contacts";
    package = mkOption {
      type = types.str;
      default = "at.bitfire.davdroid";
      description = "Android package name.";
    };
    accounts = mkOption {
      type = types.lazyAttrsOf types.raw;
      default = config.extensions.thunderbird.accounts;
      defaultText = lib.literalExpression "config.extensions.thunderbird.accounts";
      description = "home-manager `accounts.email.accounts`. Those with an app password and a known server are added.";
    };
    passwordCommand = mkOption {
      type = types.functionTo (types.listOf types.str);
      default = name: cfg.accounts.${name}.passwordCommand;
      defaultText = lib.literalExpression "name: cfg.accounts.\${name}.passwordCommand";
      example = lib.literalExpression ''name: ["pass" "email/''${name}"]'';
      description = ''
        Command that prints an account's app password on its first line, given the
        account name. It runs on the controller, which must be able to find it.
      '';
    };
    servers = mkOption {
      type = types.attrsOf (types.listOf types.str);
      default = {
        # Google documents OAuth only, but takes app passwords at these addresses
        # (not at the CalDAV v2 ones).
        "imap.gmail.com" = [
          "https://www.google.com/calendar/dav/%u/user"
          "https://www.googleapis.com/carddav/v1/principals/%u"
        ];
        "imap.mail.me.com" = ["https://icloud.com/"];
        # Zoho's discovery redirects to a port that may not answer. Its calendars are
        # under an account ID that only shows after logging in.
        "imap.zoho.com" = ["https://calendar.zoho.com/caldav/%i/events/" "https://contacts.zoho.com/"];
        "imap.zoho.eu" = ["https://calendar.zoho.eu/caldav/%i/events/" "https://contacts.zoho.eu/"];
        "imap.zoho.in" = ["https://calendar.zoho.in/caldav/%i/events/" "https://contacts.zoho.in/"];
      };
      example = {"imap.example.com" = ["https://dav.example.com/%u/"];};
      description = ''
        DAV base URLs by IMAP host. `%u` stands for the user name, and `%i` for an
        account ID that is looked up under the user name on every run. DAVx5 looks for
        calendars and contacts from the first URL. Each later one is used only for
        what the earlier ones lack, and becomes a DAVx5 account of its own.
      '';
    };
    overrides = mkOption {
      type = types.attrsOf (types.submodule {
        options = {
          urls = mkOption {
            type = types.nullOr (types.listOf types.str);
            default = null;
            description = "DAV URLs to use instead of the ones in `servers`.";
          };
          services = mkOption {
            type = types.listOf (types.enum ["caldav" "carddav"]);
            default = ["caldav" "carddav"];
            description = "What the account has to offer: calendars (`caldav`), contacts (`carddav`) or both.";
          };
        };
      });
      default = {};
      example = lib.literalExpression ''
        {
          work.services = ["caldav"];
          home.urls = ["https://dav.example.com/calendars/family/"];
        }
      '';
      description = ''
        Exceptions by account name. A URL may also be that of a single calendar, as
        copied from the provider's settings.
      '';
    };
    preselect = mkOption {
      type = types.enum ["none" "personal" "all"];
      default = "personal";
      description = ''
        Collections DAVx5 starts syncing when it first sees them: the account's own,
        all of them, or none. Ones already seen keep the choice made in the app. Where
        the URL is a calendar itself, as with Zoho, tick it once in DAVx5.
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
    android.permissions.${cfg.package}.grant = [
      "android.permission.READ_CALENDAR"
      "android.permission.WRITE_CALENDAR"
      "android.permission.READ_CONTACTS"
      "android.permission.WRITE_CONTACTS"
      "android.permission.POST_NOTIFICATIONS"
    ];
    android.batteryOptimization.exempt = [cfg.package];

    extensions.packages."${prefix}-davx5" = pkgs.writeShellApplication {
      name = "${prefix}-davx5";
      runtimeInputs = [pkgs.android-tools];
      text = ''
        export PYTHONPATH=${keyboardShared}:${shared}
        exec ${python}/bin/python3 -B ${shared}/davx5.py --manifest ${manifest} \
          ${lib.concatStringsSep " " (lib.mapAttrsToList (k: v: "--identity ${lib.escapeShellArg "${k}=${v}"}") cfg.identity)} "$@"
      '';
    };

    extensions.checks."${prefix}-davx5" =
      pkgs.runCommand "${prefix}-davx5-tests" {
        nativeBuildInputs = [python];
      } ''
        export PYTHONPATH=${keyboardShared}:${shared}
        python3 -B -m unittest discover -s ${shared} -p test_davx5.py
        python3 -B ${shared}/davx5.py --manifest ${manifest} --check-manifest
        touch "$out"
      '';
  };
}
