# Exported as `androidModules.<name>`, following infra-nixCfg's
# `homeManagerModules`/`darwinModules` convention.
_: {
  flake.androidModules = import ../modules;
}
