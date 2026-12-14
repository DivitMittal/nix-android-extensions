# Magisk modules and root-side settings for a rooted device, reconciled over
# adb by ./kernelsu/ksu.py with `--backend magisk` as `<prefix>-magisk`
# (`nix run .#<prefix>-magisk -- --serial SERIAL plan|apply`).
# Same options as ./kernelsu.nix minus the KernelSU-only ones (rootGrants,
# hiding); see ./root-manager.nix.
import ./root-manager.nix "magisk"
