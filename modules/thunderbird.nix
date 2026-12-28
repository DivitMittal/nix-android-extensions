# Thunderbird for Android account import, generated from home-manager
# `accounts.email.accounts` (the same ones that drive desktop Thunderbird).
# Produces a K-9/Thunderbird `.k9s` settings file plus a push-and-import tool.
#
# Auth follows desktop: accounts with authMethod 10 (Google OAuth2, Microsoft
# 365) stay XOAUTH2 and need a one-time sign-in in the app. Everything else
# (Gmail/Zoho/iCloud app passwords) uses PLAIN, with passwords injected at run
# time on the controller from Bitwarden Secrets Manager (`bws`) or an age
# secret fallback (`accountName=appPassword` lines). The store copy only holds
# placeholders; the filled file lives on the phone just long enough to import,
# then is deleted (including on abort via EXIT/INT/TERM trap).
{
  config,
  lib,
  pkgs,
  ...
}: let
  inherit (lib) mkEnableOption mkIf mkOption types;
  cfg = config.extensions.thunderbird;
  inherit (config.extensions) prefix;

  accounts = lib.filterAttrs (_: a: a.thunderbird.enable or false) cfg.accounts;
  isOAuth = a: ((a.thunderbird.settings "x")."mail.server.server_x.authMethod" or null) == 10;
  passwordAccounts = lib.attrNames (lib.filterAttrs (_: a: !isOAuth a) accounts);
  oauthAccounts = lib.attrNames (lib.filterAttrs (_: isOAuth) accounts);
  placeholder = name: "@@TB_PASSWORD_${name}@@";
  esc = lib.escapeXML;
  # Deterministic UUID per account. Note: on collision/re-import Thunderbird for
  # Android does NOT replace existing accounts — it generates a fresh random
  # UUID and appends " (1)" to the account name (AccountSettingsWriter.kt).
  uuid = name: let
    h = builtins.hashString "md5" "${cfg.uuidNamespace}/${name}";
    s = i: n: builtins.substring i n h;
  in "${s 0 8}-${s 8 4}-${s 12 4}-${s 16 4}-${s 20 12}";
  security = tls:
    if !tls.enable
    then "NONE"
    else if tls.useStartTls
    then "STARTTLS_REQUIRED"
    else "SSL_TLS_REQUIRED";
  server = tag: type: s: name: a: ''
    <${tag} type="${type}">
      <host>${esc s.host}</host>
      <port>${toString s.port}</port>
      <connection-security>${security s.tls}</connection-security>
      <authentication-type>${
      if isOAuth a
      then "XOAUTH2"
      else "PLAIN"
    }</authentication-type>
      <username>${esc a.userName}</username>${lib.optionalString (!isOAuth a) ''

      <password>${placeholder name}</password>''}${lib.optionalString (type == "IMAP") ''

      <extra>
        <value key="autoDetectNamespace">true</value>
      </extra>''}
    </${tag}>'';
  account = name: a: ''
    <account uuid="${uuid name}">
      <name>${esc name}</name>
      ${server "incoming-server" "IMAP" a.imap name a}
      ${server "outgoing-server" "SMTP" a.smtp name a}
      <identities>
        <identity>
          <name>${esc a.realName}</name>
          <email>${esc a.address}</email>
          <description>${esc name}</description>
        </identity>
      </identities>
    </account>'';
  k9s = pkgs.writeText "${prefix}-thunderbird.k9s" ''
    <?xml version="1.0" encoding="UTF-8"?>
    <k9settings format="1" version="114">
      <accounts>
    ${lib.concatStrings (lib.mapAttrsToList account accounts)}
      </accounts>
    </k9settings>
  '';
in {
  options.extensions.thunderbird = {
    enable = mkEnableOption "Thunderbird for Android account import";
    accounts = mkOption {
      type = types.lazyAttrsOf types.raw;
      default = {};
      description = "home-manager `accounts.email.accounts`; those with thunderbird.enable are exported.";
    };
    bwsProjectId = mkOption {
      type = types.nullOr types.str;
      default = null;
      description = "Bitwarden Secrets Manager project UUID holding `<secretPrefix><alias>` app passwords (read via controller's wrapped `bws`).";
    };
    passwordAliases = mkOption {
      type = types.attrsOf types.str;
      default = {};
      example = {"1mitDivG" = "mitDivG";};
      description = "Map from Thunderbird account name to secret alias suffix (defaults to the account name itself).";
    };
    secretPrefix = mkOption {
      type = types.str;
      default = "MAIL_";
      description = "Key prefix for app-password secrets inside `bwsProjectId`.";
    };
    passwordSecret = mkOption {
      type = types.nullOr types.str;
      default = null;
      description = "Optional age-encrypted `accountName=appPassword` fallback file for non-OAuth accounts.";
    };
    package = mkOption {
      type = types.str;
      default = "net.thunderbird.android";
      description = "Android package id of the Thunderbird build to launch.";
    };
    uuidNamespace = mkOption {
      type = types.str;
      default = "infra-nixCfg/${config.device.name}/thunderbird";
      description = "Seed for deterministic per-account UUIDs. Note: re-importing in Thunderbird Android creates duplicates with a fresh UUID and ' (1)' suffix.";
    };
    identity = mkOption {
      type = types.attrsOf types.str;
      default = config.extensions.identity;
      defaultText = lib.literalExpression "config.extensions.identity";
      description = "Required Android getprop values checked before pushing credentials.";
    };
  };

  config = mkIf cfg.enable {
    extensions.packages = {
      "${prefix}-thunderbird-settings" = k9s;
      "${prefix}-thunderbird" = pkgs.writeShellApplication {
        name = "${prefix}-thunderbird";
        runtimeInputs = [pkgs.android-tools pkgs.libxml2 pkgs.age pkgs.jq pkgs.coreutils];
        text = ''
          serial="''${1:?usage: ${prefix}-thunderbird SERIAL}"
          default_bws_project_id=${lib.escapeShellArg (
            if cfg.bwsProjectId != null
            then cfg.bwsProjectId
            else ""
          )}
          bws_project_id="''${BWS_EMAIL_PROJECT_ID:-$default_bws_project_id}"
          default_secret=${lib.escapeShellArg (
            if cfg.passwordSecret != null
            then cfg.passwordSecret
            else ""
          )}
          secret="''${TB_PASSWORDS_FILE:-$default_secret}"

          # Guard against pushing plaintext credentials to the wrong device.
          state="$(adb -s "$serial" get-state | tr -d '\r')"
          if [[ $state != device ]]; then
            echo "error: unlock the phone and authorize USB debugging (get-state=$state)" >&2
            exit 1
          fi
          ${lib.concatStringsSep "\n" (lib.mapAttrsToList (key: expected: ''
              prop=${lib.escapeShellArg key}
              actual="$(adb -s "$serial" shell getprop "$prop" | tr -d '\r')"
              expected=${lib.escapeShellArg expected}
              if [[ $actual != "$expected" ]]; then
                echo "error: identity mismatch for $prop: expected '$expected', got '$actual'" >&2
                exit 1
              fi
            '')
            cfg.identity)}

          declare -A alias_map=()
          ${lib.concatStringsSep "\n" (lib.mapAttrsToList (k: v: "alias_map[${lib.escapeShellArg k}]=${lib.escapeShellArg v}") cfg.passwordAliases)}

          declare -A pw=()
          if [[ -n ''${TB_PASSWORDS_FILE:-} ]] || [[ -z $bws_project_id && -n $secret ]]; then
            [[ -r $secret ]] || { echo "error: missing readable passwords file: $secret" >&2; exit 1; }
            agenix_dir="''${AGENIX_DIR:-$HOME/.ssh/agenix}"
            ids=()
            for k in "$agenix_dir/id_mlkem" "$agenix_dir/id_ed25519"; do
              [[ -r $k ]] && ids+=(-i "$k")
            done
            age_out="$(age -d "''${ids[@]}" "$secret")"
            while IFS= read -r line || [[ -n $line ]]; do
              line="''${line%$'\r'}"
              [[ -z $line || $line == \#* || $line != *=* ]] && continue
              k="''${line%%=*}"
              [[ -n $k ]] && pw["$k"]="''${line#*=}"
            done <<< "$age_out"
            unset age_out
          elif [[ -n $bws_project_id ]]; then
            if ! command -v bws >/dev/null 2>&1; then
              echo "error: bws not found on PATH (controller's wrapped bws is required)" >&2
              exit 1
            fi
            bws_json="$(bws secret list "$bws_project_id" -o json)"
            printf '%s' "$bws_json" | jq -e 'type == "array"' >/dev/null
            while IFS= read -r -d "" k && IFS= read -r -d "" v; do
              [[ -n $k ]] && pw["$k"]="$v"
            done < <(printf '%s' "$bws_json" | jq -j --arg prefix ${lib.escapeShellArg cfg.secretPrefix} '
              .[] | select((.key | type == "string") and (.key | startswith($prefix)) and (.key != $prefix)) |
              (.key | ltrimstr($prefix)), "\u0000", (.value // ""), "\u0000"
            ')
            unset bws_json
          else
            echo "error: set bwsProjectId / BWS_EMAIL_PROJECT_ID, passwordSecret, or TB_PASSWORDS_FILE" >&2
            exit 1
          fi

          xml="$(cat ${k9s})"
          missing=()
          password_accounts=(${lib.escapeShellArgs passwordAccounts})
          for name in "''${password_accounts[@]}"; do
            key="''${alias_map[$name]:-$name}"
            v="''${pw[$key]:-}"
            if [[ -z $v && $key != "$name" ]]; then
              v="''${pw[$name]:-}"
            fi
            [[ -z $v ]] && missing+=("$name")
            v="''${v//&/"&amp;"}"; v="''${v//</"&lt;"}"; v="''${v//>/"&gt;"}"
            xml="''${xml//"@@TB_PASSWORD_''${name}@@"/"$v"}"
          done
          unset pw
          ((''${#missing[@]})) && echo "warning: no app password for: ''${missing[*]} (app will prompt)" >&2

          tmp=""
          dest=/sdcard/Download/infra-nixcfg-thunderbird.k9s
          pushed=0
          cleanup() {
            [[ -n $tmp ]] && rm -f "$tmp"
            if ((pushed)); then
              adb -s "$serial" shell rm -f "$dest" >/dev/null 2>&1 || true
              pushed=0
            fi
          }
          trap cleanup EXIT INT TERM

          umask 077
          tmp="$(mktemp)"
          printf '%s\n' "$xml" > "$tmp"
          unset xml
          xmllint --noout "$tmp"

          pushed=1
          adb -s "$serial" push "$tmp" "$dest" >/dev/null
          rm -f "$tmp"; tmp=""
          adb -s "$serial" shell monkey -p ${lib.escapeShellArg cfg.package} -c android.intent.category.LAUNCHER 1 >/dev/null
          echo "pushed ${toString (builtins.length (builtins.attrNames accounts))} accounts to $dest"
          echo "Note: re-importing in Thunderbird Android duplicates existing accounts with ' (1)'."
          echo "In Thunderbird: Settings > Import settings > pick that file."
          echo "Then sign in (OAuth) to: ${lib.concatStringsSep " " oauthAccounts}"
          read -rp "Press Enter once imported to delete the file from the phone... " _ || true
          cleanup
          echo "deleted $dest"
        '';
      };
    };

    extensions.checks."${prefix}-thunderbird" =
      pkgs.runCommand "${prefix}-thunderbird-settings-check" {
        nativeBuildInputs = [pkgs.libxml2];
      } ''
        xmllint --noout ${k9s}
        touch "$out"
      '';
  };
}
