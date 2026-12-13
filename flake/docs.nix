# Option reference for the `extensions.*` namespace, rendered from the module
# declarations. `checks.options-doc` fails when docs/OPTIONS.md is stale;
# `update-docs` in the devshell rewrites it.
{
  inputs,
  self,
  ...
}: {
  perSystem = {
    pkgs,
    lib,
    ...
  }: let
    eval = lib.evalModules {
      modules = [
        (inputs.nix-android + "/modules/options.nix")
        self.androidModules.default
        {
          device.name = "example";
          _module.args.pkgs = pkgs;
        }
      ];
    };
    root = "${toString self}/";
    repo = "https://github.com/DivitMittal/nix-android-extensions/blob/main/";
    optionsDoc = pkgs.nixosOptionsDoc {
      options = {inherit (eval.options) extensions;};
      warningsAreErrors = false;
      transformOptions = opt:
        opt
        // {
          declarations =
            map (decl: let
              rel = lib.removePrefix root (toString decl);
            in {
              name = rel;
              url = repo + rel;
            })
            opt.declarations;
        };
    };
    rendered = pkgs.runCommand "nix-android-extensions-options.md" {} ''
      {
        echo "# nix-android-extensions options"
        echo
        echo "Generated from the module declarations by \`update-docs\`; do not edit by hand."
        echo
        cat ${optionsDoc.optionsCommonMark}
      } > "$out"
    '';
  in {
    packages.options-doc = rendered;
    checks.options-doc = pkgs.runCommand "nix-android-extensions-options-doc-check" {} ''
      if ! diff -u ${../docs/OPTIONS.md} ${rendered}; then
        echo "docs/OPTIONS.md is stale: run update-docs in the devshell" >&2
        exit 1
      fi
      touch "$out"
    '';
  };
}
