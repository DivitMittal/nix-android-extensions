# nix-android extension modules. Plain Nix (no flake-parts), so a consumer can
# also `import` this file directly. Each module is an ordinary Nix module for
# nix-android's `lib.mkDevice`; `default` imports all of them. Selective
# imports must also include `extensions`.
let
  all = {imports = [./blackout.nix ./cucuto.nix ./davx5.nix ./enforcedoze.nix ./extensions.nix ./kernelsu.nix ./keyboard.nix ./koreader.nix ./lightningdsp.nix ./magisk.nix ./managed-config.nix ./morphe.nix ./nexfusion.nix ./ntfy.nix ./rexpocket.nix ./sounds.nix ./syncthing.nix ./termux-launcher.nix ./thunderbird.nix ./titanium.nix ./vector.nix ./xgesture.nix];};
in {
  inherit all;
  default = all;
  blackout = import ./blackout.nix;
  cucuto = import ./cucuto.nix;
  davx5 = import ./davx5.nix;
  enforcedoze = import ./enforcedoze.nix;
  extensions = import ./extensions.nix;
  kernelsu = import ./kernelsu.nix;
  keyboard = import ./keyboard.nix;
  koreader = import ./koreader.nix;
  lightningdsp = import ./lightningdsp.nix;
  magisk = import ./magisk.nix;
  managed-config = import ./managed-config.nix;
  morphe = import ./morphe.nix;
  nexfusion = import ./nexfusion.nix;
  ntfy = import ./ntfy.nix;
  rexpocket = import ./rexpocket.nix;
  sounds = import ./sounds.nix;
  syncthing = import ./syncthing.nix;
  termux-launcher = import ./termux-launcher.nix;
  thunderbird = import ./thunderbird.nix;
  titanium = import ./titanium.nix;
  vector = import ./vector.nix;
  xgesture = import ./xgesture.nix;
}
