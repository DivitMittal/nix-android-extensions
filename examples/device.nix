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

    davx5 = {
      enable = true;
      accounts.personal = {
        userName = "user@example.com";
        imap.host = "imap.example.com";
      };
      passwordCommand = name: ["pass" "email/${name}"];
      servers."imap.example.com" = ["https://dav.example.com/%u/"];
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
      bwsProjectId = "00000000-0000-0000-0000-000000000000";
      passwordAliases.personal = "personal_mail";
      passwordSecret = "/run/agenix/app-passwords";
      accounts.personal = {
        realName = "Example User";
        address = "user@example.com";
        userName = "user@example.com";
        imap = {
          host = "imap.example.com";
          port = 993;
          tls = {
            enable = true;
            useStartTls = false;
          };
        };
        smtp = {
          host = "smtp.example.com";
          port = 465;
          tls = {
            enable = true;
            useStartTls = false;
          };
        };
        thunderbird = {
          enable = true;
          settings = _: {};
        };
      };
      accounts.work = {
        realName = "Example Work";
        address = "work@example.com";
        userName = "work@example.com";
        imap = {
          host = "imap.example.com";
          port = 993;
          tls = {
            enable = true;
            useStartTls = false;
          };
        };
        smtp = {
          host = "smtp.example.com";
          port = 587;
          tls = {
            enable = true;
            useStartTls = true;
          };
        };
        thunderbird = {
          enable = true;
          settings = id: {
            "mail.server.server_${id}.authMethod" = 10;
          };
        };
      };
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
      folders.chat = {
        title = "Chat";
        apps = ["chat.simplex.app" "org.telegram.messenger.web"];
      };
      dock = ["launcher:entry/terminal"];
    };

    titanium.extensions = ["nngceckbapebfimnlniiiahkandclblb"];

    blackout = {
      enable = true;
      prefer = "root";
      switches = {
        lsp_on = true;
        web_black = true;
        pg_hue = true;
      };
      sliders = {
        pg_r = 0.0;
        pg_g = 0.0;
        pg_b = 0.0;
        pg_text = 235.0;
      };
      appLists = {
        fd_apps = ["com.example.app"];
        smart_apps = ["com.example.app"];
      };
    };

    xgesture = {
      enable = true;
      settings = {
        service_enabled = true;
        privilege_mode = "root";
        predictive_back_enabled = true;
      };
      triggers.left.default = {
        topFraction = 0.3;
        heightFraction = 0.38;
        enabled = true;
      };
      gestures = [
        {
          side = "left";
          trigger = "short_swipe_in";
          action = "back";
        }
      ];
      dock.dock_enabled = false;
    };

    cucuto = {
      enable = true;
      settings.routing_enabled = true;
      repositories = [
        {
          url = "https://cucuto.mauri.app/repo/index.json";
          name = "Cucuto demo packs";
          isDefault = true;
          enabled = true;
        }
      ];
    };

    ntfy = {
      enable = true;
      settings = {
        DarkMode = "2";
        ConnectionProtocol = "ws";
        UnifiedPushEnabled = true;
      };
    };

    lightningdsp = {
      enable = true;
      settings.appearance_pure_black = true;
      activePreset = "Voice";
      presets.Voice = {
        dsp_output_control = {
          output_postgain = 15.0;
          limiter_threshold = -0.1;
          limiter_release = 47.01352;
        };
        dsp_equalizer = {
          eq_enable = true;
          eq_filter_type = "0";
          eq_interpolation = "0";
        };
      };
    };

    vector.enable = true;
    vector.modules = {
      xgesture.settings.service_enabled = true;
      blackout.settings.lsp_on = true;
      aanext.settings.no_lockouts = true;
      cucuto.settings.routing_enabled = true;
    };
  };
}
