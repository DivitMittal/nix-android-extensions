{
  common-on,
  common-permissions,
  common-actions,
  ...
}: {
  flake.actions-nix.workflows.".github/workflows/tests.yml" = {
    on = common-on;
    jobs.testing = {
      permissions = common-permissions;
      steps =
        common-actions
        ++ [
          {
            name = "Python reconciler tests";
            run = "nix -L build .#checks.x86_64-linux.python-tests";
          }
          {
            name = "Example device through mkDevice";
            run = "nix -L build .#checks.x86_64-linux.example-device";
          }
          {
            name = "Option docs are current";
            run = "nix -L build .#checks.x86_64-linux.options-doc";
          }
        ];
    };
  };
}
