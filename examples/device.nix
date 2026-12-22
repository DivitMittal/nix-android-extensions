# A device that turns on every extension that needs no private fixtures. CI
# evaluates it against nix-android's own options and builds its checks and
# tools, so a module that stops evaluating or a reconciler whose manifest
# check fails breaks the build. Nothing here contacts a phone.
{
  device.name = "example";
  device.abi = "arm64-v8a";

  extensions = {
    identity = {
      "ro.product.model" = "EXAMPLE";
      "ro.product.device" = "example";
    };

    enforcedoze = {
      enable = true;
      allow = ["com.tailscale.ipn"];
      settings = {
        executionMode = "root";
        dozeEnterDelay = 0;
      };
    };

    kernelsu.enable = true;

    managedConfig.apps."io.github.jqssun.helium" = {
      MetricsReportingEnabled = false;
      URLBlocklist = ["example.com"];
    };

    nexfusion = {
      enable = true;
      sources.morphe-nexfusion = {
        url = "DivitMittal/morphe-nexfusion";
        version = "1.0.2";
      };
      patches."io.github.a092devs.nexfusion.bundle.m1"."com.bereal.ft"."Hide ads" = true;
    };

    rexpocket = {
      enable = true;
      hosts.workstation = {
        host = "workstation.example.ts.net";
        sshUser = "user";
      };
    };

    syncthing = {
      enable = true;
      devices.laptop.id = "AAAAAAA-AAAAAAA-AAAAAAA-AAAAAAA-AAAAAAA-AAAAAAA-AAAAAAA-AAAAAAA";
      folders.notes = {
        path = "/storage/emulated/0/Notes";
        devices = ["laptop"];
      };
    };

    thunderbird = {
      enable = true;
      passwordSecret = "/run/agenix/app-passwords";
    };

    termux-launcher = {
      enable = true;
      stores = {
        main.terminal_engine = "ghostty";
        layouts.home.jsonMerge = {
          dock_design = "glass_tray";
          portrait."dress.status_bar" = false;
        };
      };
    };

    titanium.extensions = ["nngceckbapebfimnlniiiahkandclblb"];

    vector.enable = true;
  };
}
