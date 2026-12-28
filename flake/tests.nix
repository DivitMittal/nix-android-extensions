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
    example = self.lib.withDeployment pkgs (device {
      extensions.deployment = [
        "blackout"
        "cucuto"
        "davx5"
        "enforcedoze"
        "ksu"
        "launcher"
        "lightningdsp"
        "managed-config"
        "nexfusion"
        "ntfy"
        "rexpocket"
        "syncthing"
        "titanium"
        "vector"
        "xgesture"
      ];
    });
    inherit (example.config) extensions;
    # The example with Magisk as its root manager instead of KernelSU.
    magisk =
      (device {
        extensions.kernelsu.enable = lib.mkForce false;
        extensions.magisk.enable = true;
      }).config.extensions;
    # Both root managers on one device must not evaluate.
    both = (device {extensions.magisk.enable = true;}).config.extensions;
    # NexFusion must refuse an app Morphe also mounts, and one outside its Vector scope.
    nexfusionAndMorphe =
      (device {
        extensions.morphe = {
          enable = true;
          apps."com.bereal.ft" = {
            version = "0";
            stock.url = "https://example.invalid/stock.apkm";
            stock.hash = lib.fakeHash;
          };
        };
      }).config.extensions;
    nexfusionOutOfScope =
      (device {
        extensions.kernelsu.vectorScopes."io.github.a092devs.nexfusion" = ["com.example.other"];
      }).config.extensions;
    # Morphe install mode evaluates with a signing key and refuses to without one.
    morpheInstall = signing:
      (device {
        extensions.morphe = {
          enable = true;
          mode = "install";
          inherit signing;
          apps."com.example.app" = {
            version = "1";
            stock.url = "https://example.invalid/stock.apk";
            stock.hash = lib.fakeHash;
            stockFormat = "apk";
            replaceStock = true;
          };
        };
      }).config.extensions;
    nexfusionInScope =
      (device {
        extensions.kernelsu.vectorScopes."io.github.a092devs.nexfusion" = ["com.bereal.ft"];
      }).config.extensions;
    mock = name: status:
      pkgs.writeShellScriptBin name ''
        echo "${name}''${*:+ $*}" >> "$log"
        exit "${status}"
      '';
    mockDevice = deployment: packages: {
      converge = mock "nix-android-converge-test" "$base";
      config.device.name = "test";
      config.extensions = {
        prefix = "test";
        inherit deployment packages;
      };
    };
    wrapped = self.lib.withDeployment pkgs (mockDevice ["keyboard" "koreader-deploy"] {
      test-keyboard = mock "test-keyboard" "$keyboard";
      test-koreader-deploy = mock "test-koreader-deploy" "0";
    });
    unwrapped = mockDevice [] {};
    duplicateDeployment = self.lib.withDeployment pkgs (mockDevice ["keyboard" "keyboard"] {
      test-keyboard = mock "test-keyboard" "0";
    });
    missingToolDeployment = self.lib.withDeployment pkgs (mockDevice ["keyboard"] {});
    src = ../modules;
  in {
    checks = {
      deployment = assert (self.lib.withDeployment pkgs unwrapped).converge == unwrapped.converge;
      assert !(builtins.tryEval duplicateDeployment.converge.drvPath).success;
      assert !(builtins.tryEval missingToolDeployment.converge.drvPath).success;
        pkgs.runCommand "android-deployment-test" {} ''
          export log=$PWD/log base=3 keyboard=0
          engine=${wrapped.converge}/bin/nix-android-converge-test
          status=0
          "$engine" --serial S || status=$?
          test "$status" = 3
          diff -u - "$log" <<EOF
          nix-android-converge-test --serial S
          test-keyboard --serial S plan
          test-koreader-deploy --serial S
          EOF
          : > "$log"
          export base=0 keyboard=3
          status=0
          "$engine" --serial=S || status=$?
          test "$status" = 3
          diff -u - "$log" <<EOF
          nix-android-converge-test --serial=S
          test-keyboard --serial S plan
          test-koreader-deploy --serial S
          EOF
          : > "$log"
          export base=0 keyboard=0
          ANDROID_SERIAL=S "$engine"
          diff -u - "$log" <<EOF
          nix-android-converge-test
          test-keyboard --serial S plan
          test-koreader-deploy --serial S
          EOF
          : > "$log"
          "$engine" --serial S --apply --record
          diff -u - "$log" <<EOF
          nix-android-converge-test --serial S --apply --record
          test-keyboard --serial S apply
          test-koreader-deploy --serial S --apply
          EOF
          : > "$log"
          export keyboard=1
          status=0
          "$engine" --serial S --apply || status=$?
          test "$status" = 1
          test "$(wc -l < "$log")" -eq 2
          : > "$log"
          export base=4
          status=0
          "$engine" --serial S || status=$?
          test "$status" = 4
          test "$(wc -l < "$log")" -eq 1
          touch "$out"
        '';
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
      nexfusion-guards = assert !(builtins.tryEval nexfusionAndMorphe.packages.example-nexfusion.drvPath).success;
      assert !(builtins.tryEval nexfusionOutOfScope.packages.example-nexfusion.drvPath).success;
      assert (builtins.tryEval nexfusionInScope.packages.example-nexfusion.drvPath).success;
        pkgs.runCommand "nix-android-extensions-nexfusion-guards" {} "touch $out";
      morphe-install-mode = assert (builtins.tryEval
        (morpheInstall {
          keystore = "/run/agenix/morphe-keystore";
          passwordFile = "/run/agenix/morphe-keystore-pass";
        }).packages.example-morphe.drvPath).success;
      assert !(builtins.tryEval (morpheInstall null).packages.example-morphe.drvPath).success;
        pkgs.runCommand "nix-android-extensions-morphe-install-mode" {} "touch $out";
    };
  };
}
