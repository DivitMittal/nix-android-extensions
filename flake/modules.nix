# Exported as `androidModules.<name>`, following infra-nixCfg's
# `homeManagerModules`/`darwinModules` convention.
_: {
  flake.androidModules = import ../modules;

  # android-rebuild builds the device's converge derivation for plan and switch.
  # Keep the original device intact for manifest builds and all other verbs.
  flake.lib.withDeployment = pkgs: device: let
    inherit (pkgs) lib;
    inherit (device.config.extensions) deployment packages prefix;
    step = tool: let
      name = "${prefix}-${tool}";
      package = packages.${name} or (throw "extensions.deployment: ${name} is not configured");
      args =
        if tool == "koreader-deploy"
        then ''"''${reader_args[@]}"''
        else ''"$action"'';
    in ''
      echo "== ${tool} =="
      run ${lib.escapeShellArg "${package}/bin/${name}"} --serial "$serial" ${args}
    '';
  in
    if deployment == []
    then device
    else if lib.unique deployment != deployment
    then throw "extensions.deployment contains duplicate tools"
    else
      device
      // {
        converge = pkgs.writeShellApplication {
          name = "nix-android-converge-${device.config.device.name}";
          text = ''
            action=plan
            serial="''${ANDROID_SERIAL:-}"
            args=("$@")
            while (( $# )); do
              case "$1" in
                --serial) serial="''${2:?missing serial}"; shift ;;
                --serial=*) serial="''${1#--serial=}" ;;
                --apply) action=apply ;;
              esac
              shift
            done
            : "''${serial:?missing device serial}"
            pending=0
            run() {
              local status=0
              "$@" || status=$?
              if [[ $action == plan && $status == 3 ]]; then
                pending=3
              elif [[ $status != 0 ]]; then
                echo "Deployment stopped at $1 (exit $status)" >&2
                exit "$status"
              fi
            }
            run ${lib.escapeShellArg "${device.converge}/bin/nix-android-converge-${device.config.device.name}"} "''${args[@]}"
            ${lib.optionalString (builtins.elem "koreader-deploy" deployment) ''
              reader_args=()
              if [[ $action == apply ]]; then reader_args=(--apply); fi
            ''}
            ${lib.concatMapStringsSep "\n" step deployment}
            exit "$pending"
          '';
        };
      };
}
