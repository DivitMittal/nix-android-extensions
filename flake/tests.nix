# Device-free tests: every Python reconciler's unit tests, plus the example
# device built through nix-android's mkDevice with all modules imported.
{
  inputs,
  self,
  ...
}: {
  perSystem = {
    pkgs,
    lib,
    system,
    ...
  }: let
    nixAndroid = import (inputs.nix-android + "/lib") {
      nixpkgs = if system == "x86_64-darwin"
        then inputs."nixpkgs-2605"
        else inputs.nixpkgs;
    };
    example = nixAndroid.mkDevice {
      inherit system;
      modules = [
        self.androidModules.default
        ../examples/device.nix
        {_module.args.pkgs = pkgs;}
      ];
      lockFile = builtins.toFile "example-apps.lock.json" (builtins.toJSON {
        abi = "arm64-v8a";
        lockedAt = 0;
        packages = {};
      });
    };
    inherit (example.config) extensions;
    src = ../modules;
  in {
    checks = {
      python-tests = pkgs.runCommand "nix-android-extensions-python-tests" {nativeBuildInputs = [pkgs.python3];} ''
        export PYTHONPATH=${src}/keyboard:${src}/lib
        for dir in keyboard koreader kernelsu lib; do
          echo "== $dir"
          python3 -B -m unittest discover -s ${src}/$dir -p 'test_*.py'
        done
        touch "$out"
      '';
      example-device = pkgs.linkFarm "nix-android-extensions-example" (
        lib.mapAttrsToList (name: path: {inherit name path;}) (extensions.checks // extensions.packages)
        ++ [
          {
            name = "converge";
            path = example.converge;
          }
        ]
      );
    };
  };
}
