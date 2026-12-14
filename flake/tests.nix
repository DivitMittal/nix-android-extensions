# Device-free tests: every Python reconciler's unit tests, plus the example
# device built through nix-android's mkDevice with all modules imported, and
# again with Magisk in place of KernelSU.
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
      nixpkgs =
        if system == "x86_64-darwin"
        then inputs."nixpkgs-2605"
        else inputs.nixpkgs;
    };
    device = extra:
      nixAndroid.mkDevice {
        inherit system;
        modules = [
          self.androidModules.default
          ../examples/device.nix
          {_module.args.pkgs = pkgs;}
          extra
        ];
        lockFile = ../examples/apps.lock.json;
      };
    example = device {};
    inherit (example.config) extensions;
    # The example with Magisk as its root manager instead of KernelSU.
    magisk =
      (device {
        extensions.kernelsu.enable = lib.mkForce false;
        extensions.magisk.enable = true;
      }).config.extensions;
    # Both root managers on one device must not evaluate.
    both = (device {extensions.magisk.enable = true;}).config.extensions;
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
          {
            name = "example-magisk";
            path = magisk.packages.example-magisk;
          }
          {
            name = "example-magisk-tests";
            path = magisk.checks.example-magisk;
          }
        ]
      );
      root-manager-exclusive = assert !(builtins.tryEval both.packages.example-magisk.drvPath).success;
        pkgs.runCommand "nix-android-extensions-root-manager-exclusive" {} "touch $out";
    };
  };
}
