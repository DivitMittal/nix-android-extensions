{
  inputs,
  lib,
  ...
}: let
  customLib = import (inputs.infra-nixCfg + "/lib/custom.nix") {inherit (inputs.nixpkgs) lib;};
in {
  imports = [inputs.devshell.flakeModule];

  perSystem = {
    pkgs,
    config,
    ...
  }: let
    apm = customLib.mkApmBin pkgs;
  in {
    devshells.default = {
      devshell = rec {
        name = "nix-android-extensions";
        motd = "{202}Welcome to {91}${name} {202}devshell!{reset} \n $(menu)";
        startup = {
          git-hooks.text = ''
            ${config.pre-commit.installationScript}
          '';
          apm-init.text = customLib.mkApmInit pkgs apm;
        };
        packages = lib.attrsets.attrValues {
          inherit
            (pkgs)
            ### LSPs & Formatters
            ## Nix
            nixd
            alejandra
            ## Python reconcilers and their tests
            python3
            android-tools
            ;
          ## AI context
          inherit apm;
        };
      };
      commands = [
        {
          name = "update-docs";
          help = "Regenerate docs/OPTIONS.md from the module declarations";
          command = ''
            cp --no-preserve=mode "$(nix build --no-link --print-out-paths "$PRJ_ROOT#options-doc")" "$PRJ_ROOT/docs/OPTIONS.md"
          '';
        }
      ];
    };
  };
}
