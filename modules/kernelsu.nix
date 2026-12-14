# KernelSU/ReSukiSU modules and root-side settings for a rooted device,
# reconciled over adb by ./kernelsu/ksu.py as `<prefix>-ksu`
# (`nix run .#<prefix>-ksu -- --serial SERIAL plan|apply`).
# Options and wrapper are shared with ./magisk.nix in ./root-manager.nix.
import ./root-manager.nix "kernelsu"
