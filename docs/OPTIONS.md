# nix-android-extensions options

Generated from the module declarations by `update-docs`; do not edit by hand.

## extensions\.packages

Controller-side tools for this device, exported as flake packages\.



*Type:*
lazy attribute set of package



*Default:*

```nix
{ }
```

*Declared by:*
 - [modules/extensions\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/extensions.nix)



## extensions\.checks

Device-free tests for this device, exported as flake checks\.



*Type:*
lazy attribute set of package



*Default:*

```nix
{ }
```

*Declared by:*
 - [modules/extensions\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/extensions.nix)



## extensions\.enforcedoze\.enable



Whether to enable declarative EnforceDoze setup\.



*Type:*
boolean



*Default:*

```nix
false
```



*Example:*

```nix
true
```

*Declared by:*
 - [modules/enforcedoze\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/enforcedoze.nix)



## extensions\.enforcedoze\.package



Android package name\.



*Type:*
string



*Default:*

```nix
"com.akylas.enforcedoze"
```

*Declared by:*
 - [modules/enforcedoze\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/enforcedoze.nix)



## extensions\.enforcedoze\.allow



Packages added to Android’s Doze allowlist (` dumpsys deviceidle whitelist `)\.
Packages already there, including ones added in the app, are kept\.



*Type:*
list of string



*Default:*

```nix
[ ]
```



*Example:*

```nix
[
  "com.tailscale.ipn"
  "com.termux.launcher.nix"
]
```

*Declared by:*
 - [modules/enforcedoze\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/enforcedoze.nix)



## extensions\.enforcedoze\.identity



getprop values the connected device must report\.



*Type:*
attribute set of string



*Default:*

```nix
config.extensions.identity
```

*Declared by:*
 - [modules/enforcedoze\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/enforcedoze.nix)



## extensions\.enforcedoze\.settings



EnforceDoze SharedPreferences (keys from the app’s prefs\.xml)\.



*Type:*
attribute set of (boolean or signed integer or string)



*Default:*

```nix
{ }
```



*Example:*

```nix
{
  dozeEnterDelay = 0;
  executionMode = "root";
  turnOffWiFiInDoze = false;
}
```

*Declared by:*
 - [modules/enforcedoze\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/enforcedoze.nix)



## extensions\.identity



getprop values the connected device must report\. The default ` identity `
of every reconciler that checks the device before changing it\.



*Type:*
attribute set of string



*Default:*

```nix
{ }
```



*Example:*

```nix
{
  "ro.product.model" = "CPH2767";
}
```

*Declared by:*
 - [modules/extensions\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/extensions.nix)



## extensions\.kernelsu\.enable



Whether to enable the KernelSU module and root-settings reconciler\.



*Type:*
boolean



*Default:*

```nix
false
```



*Example:*

```nix
true
```

*Declared by:*
 - [modules/kernelsu\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/kernelsu.nix)



## extensions\.kernelsu\.appNuker



System packages System App Nuker removes, written exactly; reboot to apply\.



*Type:*
null or (list of string)



*Default:*

```nix
null
```

*Declared by:*
 - [modules/kernelsu\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/kernelsu.nix)



## extensions\.kernelsu\.appNukerWhiteouts



Raw paths System App Nuker hides at boot (its raw_whiteouts\.txt), e\.g\. ColorOS del-app installers; reboot to apply\.



*Type:*
null or (list of string)



*Default:*

```nix
null
```

*Declared by:*
 - [modules/kernelsu\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/kernelsu.nix)



## extensions\.kernelsu\.detach



Packages zygisk-detach hides from Play Store updates, written exactly\. The same list becomes Aurora Store’s update blacklist\.



*Type:*
null or (list of string)



*Default:*

```nix
null
```

*Declared by:*
 - [modules/kernelsu\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/kernelsu.nix)



## extensions\.kernelsu\.disable



Apps neither App Nuker nor ` pm uninstall ` can reach (e\.g\. ColorOS opex apps), kept ` pm disable-user --user 0 ` now and on every boot via a service\.d script\. Dropping an entry does not re-enable it\.



*Type:*
null or (list of string)



*Default:*

```nix
null
```

*Declared by:*
 - [modules/kernelsu\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/kernelsu.nix)



## extensions\.kernelsu\.duckusb



DuckUSB (Zygisk) config keys and targets; unlisted keys keep their device value\.



*Type:*
null or (attribute set of anything)



*Default:*

```nix
null
```

*Declared by:*
 - [modules/kernelsu\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/kernelsu.nix)



## extensions\.kernelsu\.hiding



ksud features, susfs4ksu config keys and paths that must be absent\.



*Type:*
null or (attribute set of anything)



*Default:*

```nix
null
```

*Declared by:*
 - [modules/kernelsu\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/kernelsu.nix)



## extensions\.kernelsu\.hma



HMA-OSS config, in the app’s own export format minus ` configVersion `\.



*Type:*
null or (attribute set of anything)



*Default:*

```nix
null
```

*Declared by:*
 - [modules/kernelsu\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/kernelsu.nix)



## extensions\.kernelsu\.identity



getprop values the device must report before anything is read as root or changed\. At least one is required\.



*Type:*
attribute set of string



*Default:*

```nix
config.extensions.identity
```

*Declared by:*
 - [modules/kernelsu\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/kernelsu.nix)



## extensions\.kernelsu\.modules



KernelSU modules by ID; each name must equal the zip’s module\.prop ` id= `\.



*Type:*
attribute set of (submodule)



*Default:*

```nix
{ }
```

*Declared by:*
 - [modules/kernelsu\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/kernelsu.nix)



## extensions\.kernelsu\.modules\.\<name>\.enable



Whether the module stays enabled after install\.



*Type:*
boolean



*Default:*

```nix
true
```

*Declared by:*
 - [modules/kernelsu\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/kernelsu.nix)



## extensions\.kernelsu\.modules\.\<name>\.absent



Uninstall this module instead of installing it\.



*Type:*
boolean



*Default:*

```nix
false
```

*Declared by:*
 - [modules/kernelsu\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/kernelsu.nix)



## extensions\.kernelsu\.modules\.\<name>\.archive



Module zip to install\. Takes precedence over ` url `\.



*Type:*
null or absolute path



*Default:*

```nix
null
```

*Declared by:*
 - [modules/kernelsu\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/kernelsu.nix)



## extensions\.kernelsu\.modules\.\<name>\.order



Install order; lower goes first (e\.g\. a Zygisk framework before modules whose installer needs it)\. Ties keep name order\.



*Type:*
signed integer



*Default:*

```nix
100
```

*Declared by:*
 - [modules/kernelsu\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/kernelsu.nix)



## extensions\.kernelsu\.modules\.\<name>\.sha256



Hash of the module zip at ` url `\.



*Type:*
null or string



*Default:*

```nix
null
```

*Declared by:*
 - [modules/kernelsu\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/kernelsu.nix)



## extensions\.kernelsu\.modules\.\<name>\.url



Release URL of the module zip, fetched with ` sha256 `\.



*Type:*
null or string



*Default:*

```nix
null
```

*Declared by:*
 - [modules/kernelsu\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/kernelsu.nix)



## extensions\.kernelsu\.pythonPath



PYTHONPATH for ksu\.py; must provide the shared ` deploy ` module\.



*Type:*
list of absolute path



*Default:*

```nix
[./keyboard]
```

*Declared by:*
 - [modules/kernelsu\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/kernelsu.nix)



## extensions\.kernelsu\.rootGrants



Packages allowed root in the KernelSU manager; every other app is revoked\. ` com.android.shell ` is never touched\.



*Type:*
null or (list of string)



*Default:*

```nix
null
```

*Declared by:*
 - [modules/kernelsu\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/kernelsu.nix)



## extensions\.kernelsu\.shellscaled



Shellscaled client preferences (` hostname `, ` magicDNS `, ` acceptRoutes `), applied when the ` shellscaled ` module is declared and enabled\.



*Type:*
null or (attribute set of anything)



*Default:*

```nix
null
```

*Declared by:*
 - [modules/kernelsu\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/kernelsu.nix)



## extensions\.kernelsu\.uninstall



Preinstalled user apps to ` pm uninstall --user 0 `\.



*Type:*
null or (list of string)



*Default:*

```nix
null
```

*Declared by:*
 - [modules/kernelsu\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/kernelsu.nix)



## extensions\.kernelsu\.vectorScopes



Vector (LSPosed) module -> app scope list\.



*Type:*
null or (attribute set of list of string)



*Default:*

```nix
null
```

*Declared by:*
 - [modules/kernelsu\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/kernelsu.nix)



## extensions\.keyboard\.enable



Whether to enable the Unexpected Keyboard reconciler\.



*Type:*
boolean



*Default:*

```nix
false
```



*Example:*

```nix
true
```

*Declared by:*
 - [modules/keyboard\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/keyboard.nix)



## extensions\.keyboard\.args



Extra arguments passed to the driver before user arguments\.



*Type:*
list of string



*Default:*

```nix
[ ]
```

*Declared by:*
 - [modules/keyboard\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/keyboard.nix)



## extensions\.keyboard\.driver



Directory with the device’s keyboard\.py and test_keyboard\.py\.



*Type:*
absolute path

*Declared by:*
 - [modules/keyboard\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/keyboard.nix)



## extensions\.keyboard\.layout



Unexpected Keyboard layout XML to install\.



*Type:*
absolute path



*Default:*

```nix
./keyboard/layout.xml
```

*Declared by:*
 - [modules/keyboard\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/keyboard.nix)



## extensions\.keyboard\.pythonPath



Extra PYTHONPATH entries the driver imports from\.



*Type:*
list of absolute path



*Default:*

```nix
[ ]
```

*Declared by:*
 - [modules/keyboard\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/keyboard.nix)



## extensions\.koreader\.enable



Whether to enable the KOReader configuration bundle\.



*Type:*
boolean



*Default:*

```nix
false
```



*Example:*

```nix
true
```

*Declared by:*
 - [modules/koreader\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/koreader.nix)



## extensions\.koreader\.extraBackups



Reader files besides settings\.reader\.lua and settings/profiles\.lua to back up before deploying, such as settings a plugin rewrites at startup\.



*Type:*
list of string



*Default:*

```nix
[ ]
```



*Example:*

```nix
[
  "settings/fastreader.lua"
]
```

*Declared by:*
 - [modules/koreader\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/koreader.nix)



## extensions\.koreader\.managed



Bundle paths that replace the reader’s copies, in order\. Must include the bundle manifest\.



*Type:*
list of string



*Default:*

```nix
the payload's patches/, settings/ and news/ files, then each plugin, then ".${prefix}-manifest.sha256"
```

*Declared by:*
 - [modules/koreader\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/koreader.nix)



## extensions\.koreader\.plugins



Plugins from sources\.json to unpack into the bundle\.



*Type:*
list of string



*Default:*

```nix
[ ]
```

*Declared by:*
 - [modules/koreader\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/koreader.nix)



## extensions\.koreader\.source



Directory with sources\.json (plugin pins), payload/ and test_config\.lua\.



*Type:*
absolute path

*Declared by:*
 - [modules/koreader\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/koreader.nix)



## extensions\.magisk\.enable



Whether to enable the Magisk module and root-settings reconciler\.



*Type:*
boolean



*Default:*

```nix
false
```



*Example:*

```nix
true
```

*Declared by:*
 - [modules/magisk\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/magisk.nix)



## extensions\.magisk\.appNuker



System packages System App Nuker removes, written exactly; reboot to apply\.



*Type:*
null or (list of string)



*Default:*

```nix
null
```

*Declared by:*
 - [modules/magisk\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/magisk.nix)



## extensions\.magisk\.appNukerWhiteouts



Raw paths System App Nuker hides at boot (its raw_whiteouts\.txt), e\.g\. ColorOS del-app installers; reboot to apply\.



*Type:*
null or (list of string)



*Default:*

```nix
null
```

*Declared by:*
 - [modules/magisk\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/magisk.nix)



## extensions\.magisk\.detach



Packages zygisk-detach hides from Play Store updates, written exactly\. The same list becomes Aurora Store’s update blacklist\.



*Type:*
null or (list of string)



*Default:*

```nix
null
```

*Declared by:*
 - [modules/magisk\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/magisk.nix)



## extensions\.magisk\.disable



Apps neither App Nuker nor ` pm uninstall ` can reach (e\.g\. ColorOS opex apps), kept ` pm disable-user --user 0 ` now and on every boot via a service\.d script\. Dropping an entry does not re-enable it\.



*Type:*
null or (list of string)



*Default:*

```nix
null
```

*Declared by:*
 - [modules/magisk\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/magisk.nix)



## extensions\.magisk\.duckusb



DuckUSB (Zygisk) config keys and targets; unlisted keys keep their device value\.



*Type:*
null or (attribute set of anything)



*Default:*

```nix
null
```

*Declared by:*
 - [modules/magisk\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/magisk.nix)



## extensions\.magisk\.hma



HMA-OSS config, in the app’s own export format minus ` configVersion `\.



*Type:*
null or (attribute set of anything)



*Default:*

```nix
null
```

*Declared by:*
 - [modules/magisk\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/magisk.nix)



## extensions\.magisk\.identity



getprop values the device must report before anything is read as root or changed\. At least one is required\.



*Type:*
attribute set of string



*Default:*

```nix
config.extensions.identity
```

*Declared by:*
 - [modules/magisk\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/magisk.nix)



## extensions\.magisk\.modules



Magisk modules by ID; each name must equal the zip’s module\.prop ` id= `\.



*Type:*
attribute set of (submodule)



*Default:*

```nix
{ }
```

*Declared by:*
 - [modules/magisk\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/magisk.nix)



## extensions\.magisk\.modules\.\<name>\.enable



Whether the module stays enabled after install\.



*Type:*
boolean



*Default:*

```nix
true
```

*Declared by:*
 - [modules/magisk\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/magisk.nix)



## extensions\.magisk\.modules\.\<name>\.absent



Uninstall this module instead of installing it\.



*Type:*
boolean



*Default:*

```nix
false
```

*Declared by:*
 - [modules/magisk\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/magisk.nix)



## extensions\.magisk\.modules\.\<name>\.archive



Module zip to install\. Takes precedence over ` url `\.



*Type:*
null or absolute path



*Default:*

```nix
null
```

*Declared by:*
 - [modules/magisk\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/magisk.nix)



## extensions\.magisk\.modules\.\<name>\.order



Install order; lower goes first (e\.g\. a Zygisk framework before modules whose installer needs it)\. Ties keep name order\.



*Type:*
signed integer



*Default:*

```nix
100
```

*Declared by:*
 - [modules/magisk\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/magisk.nix)



## extensions\.magisk\.modules\.\<name>\.sha256



Hash of the module zip at ` url `\.



*Type:*
null or string



*Default:*

```nix
null
```

*Declared by:*
 - [modules/magisk\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/magisk.nix)



## extensions\.magisk\.modules\.\<name>\.url



Release URL of the module zip, fetched with ` sha256 `\.



*Type:*
null or string



*Default:*

```nix
null
```

*Declared by:*
 - [modules/magisk\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/magisk.nix)



## extensions\.magisk\.pythonPath



PYTHONPATH for ksu\.py; must provide the shared ` deploy ` module\.



*Type:*
list of absolute path



*Default:*

```nix
[./keyboard]
```

*Declared by:*
 - [modules/magisk\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/magisk.nix)



## extensions\.magisk\.shellscaled



Shellscaled client preferences (` hostname `, ` magicDNS `, ` acceptRoutes `), applied when the ` shellscaled ` module is declared and enabled\.



*Type:*
null or (attribute set of anything)



*Default:*

```nix
null
```

*Declared by:*
 - [modules/magisk\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/magisk.nix)



## extensions\.magisk\.uninstall



Preinstalled user apps to ` pm uninstall --user 0 `\.



*Type:*
null or (list of string)



*Default:*

```nix
null
```

*Declared by:*
 - [modules/magisk\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/magisk.nix)



## extensions\.magisk\.vectorScopes



Vector (LSPosed) module -> app scope list\.



*Type:*
null or (attribute set of list of string)



*Default:*

```nix
null
```

*Declared by:*
 - [modules/magisk\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/magisk.nix)



## extensions\.managedConfig\.apps



Per-package restriction bundles\. A listed package’s file is replaced exactly\.



*Type:*
attribute set of attribute set of (boolean or signed integer or string or list of anything or attribute set of anything)



*Default:*

```nix
{ }
```



*Example:*

```nix
{
  "io.github.jqssun.helium" = {
    MetricsReportingEnabled = false;
    URLBlocklist = [
      "example.com"
    ];
  };
}
```

*Declared by:*
 - [modules/managed-config\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/managed-config.nix)



## extensions\.managedConfig\.identity



getprop values the connected device must report\.



*Type:*
attribute set of string



*Default:*

```nix
config.extensions.identity
```

*Declared by:*
 - [modules/managed-config\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/managed-config.nix)



## extensions\.morphe\.enable



Whether to enable Morphe-patched apps, mounted over stock with root or installed re-signed without it\.



*Type:*
boolean



*Default:*

```nix
false
```



*Example:*

```nix
true
```

*Declared by:*
 - [modules/morphe\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/morphe.nix)



## extensions\.morphe\.apps



Apps to patch, keyed by Android package name\.



*Type:*
attribute set of (submodule)



*Default:*

```nix
{ }
```

*Declared by:*
 - [modules/morphe\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/morphe.nix)



## extensions\.morphe\.apps\.\<name>\.enable



Patch and mount this app\. ` false ` unmounts it and leaves the stock install\.



*Type:*
boolean



*Default:*

```nix
true
```

*Declared by:*
 - [modules/morphe\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/morphe.nix)



## extensions\.morphe\.apps\.\<name>\.package



Android package name (the attribute name)\.



*Type:*
string *(read only)*



*Default:*

```nix
"‹name›"
```

*Declared by:*
 - [modules/morphe\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/morphe.nix)



## extensions\.morphe\.apps\.\<name>\.bundles



Names from ` extensions.morphe.bundles ` to patch with\.



*Type:*
list of string



*Default:*

```nix
attrNames config.extensions.morphe.bundles
```

*Declared by:*
 - [modules/morphe\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/morphe.nix)



## extensions\.morphe\.apps\.\<name>\.exclude



Patch names to disable (` -d `)\.



*Type:*
list of string



*Default:*

```nix
[ ]
```

*Declared by:*
 - [modules/morphe\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/morphe.nix)



## extensions\.morphe\.apps\.\<name>\.exclusive



Apply only ` include ` patches (` --exclusive `)\.



*Type:*
boolean



*Default:*

```nix
false
```

*Declared by:*
 - [modules/morphe\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/morphe.nix)



## extensions\.morphe\.apps\.\<name>\.force



Patch even if the bundles don’t list ` version ` as supported (` -f `)\.



*Type:*
boolean



*Default:*

```nix
false
```

*Declared by:*
 - [modules/morphe\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/morphe.nix)



## extensions\.morphe\.apps\.\<name>\.include



Patch names to enable on top of each bundle’s defaults (` -e `)\.



*Type:*
list of string



*Default:*

```nix
[ ]
```

*Declared by:*
 - [modules/morphe\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/morphe.nix)



## extensions\.morphe\.apps\.\<name>\.options



Patch options by patch name, then option key (` -O key=value ` after ` -e `)\.



*Type:*
attribute set of attribute set of anything



*Default:*

```nix
{ }
```



*Example:*

```nix
{
  "Hide navigation buttons" = {
    hideCalendar = true;
  };
}
```

*Declared by:*
 - [modules/morphe\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/morphe.nix)



## extensions\.morphe\.apps\.\<name>\.replaceStock



Install mode: uninstall an installed build with another signer (its data is lost) before installing the patched one\.



*Type:*
boolean



*Default:*

```nix
false
```

*Declared by:*
 - [modules/morphe\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/morphe.nix)



## extensions\.morphe\.apps\.\<name>\.stock



Stock APK, or an APKM/XAPK split bundle, for the phone’s ABI\.



*Type:*
submodule

*Declared by:*
 - [modules/morphe\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/morphe.nix)



## extensions\.morphe\.apps\.\<name>\.stock\.hash



SRI hash of the file at ` url `\.



*Type:*
null or string



*Default:*

```nix
null
```

*Declared by:*
 - [modules/morphe\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/morphe.nix)



## extensions\.morphe\.apps\.\<name>\.stock\.path



Local file instead of ` url ` (e\.g\. ` requireFile ` for stores without stable URLs)\.



*Type:*
null or absolute path



*Default:*

```nix
null
```

*Declared by:*
 - [modules/morphe\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/morphe.nix)



## extensions\.morphe\.apps\.\<name>\.stock\.url



Download URL, fetched with ` hash `\.



*Type:*
null or string



*Default:*

```nix
null
```

*Declared by:*
 - [modules/morphe\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/morphe.nix)



## extensions\.morphe\.apps\.\<name>\.stockFormat



Container of ` stock `; the patcher detects splits by extension\.



*Type:*
one of “apk”, “apkm”, “xapk”



*Default:*

```nix
"apkm"
```

*Declared by:*
 - [modules/morphe\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/morphe.nix)



## extensions\.morphe\.apps\.\<name>\.version



versionName of ` stock `; the phone is moved to this exact version\.



*Type:*
string

*Declared by:*
 - [modules/morphe\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/morphe.nix)



## extensions\.morphe\.builds



The patched builds (` base.apk `, ` result.json `, the stock input), for inspection\.



*Type:*
attribute set of package *(read only)*



*Default:*

```nix
patched app per enabled package
```

*Declared by:*
 - [modules/morphe\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/morphe.nix)



## extensions\.morphe\.bundles



Patch bundles (\.mpp) by name\.



*Type:*
attribute set of (submodule)



*Default:*

```nix
{ }
```



*Example:*

```nix
{
  hxreborn = {
    url = "https://github.com/hxreborn/morphe-patches/releases/download/v1.104.0/patches-1.104.0.mpp";
    hash = "sha256-...";
  };
}

```

*Declared by:*
 - [modules/morphe\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/morphe.nix)



## extensions\.morphe\.bundles\.\<name>\.hash



SRI hash of the file at ` url `\.



*Type:*
null or string



*Default:*

```nix
null
```

*Declared by:*
 - [modules/morphe\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/morphe.nix)



## extensions\.morphe\.bundles\.\<name>\.path



Local file instead of ` url ` (e\.g\. ` requireFile ` for stores without stable URLs)\.



*Type:*
null or absolute path



*Default:*

```nix
null
```

*Declared by:*
 - [modules/morphe\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/morphe.nix)



## extensions\.morphe\.bundles\.\<name>\.url



Download URL, fetched with ` hash `\.



*Type:*
null or string



*Default:*

```nix
null
```

*Declared by:*
 - [modules/morphe\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/morphe.nix)



## extensions\.morphe\.cli



morphe-desktop ` -all.jar `, whose CLI does the patching\.



*Type:*
absolute path



*Default:*

```nix
morphe-desktop 2.7.0 jar
```

*Declared by:*
 - [modules/morphe\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/morphe.nix)



## extensions\.morphe\.identity



getprop values the connected device must report before anything is changed\.



*Type:*
attribute set of string



*Default:*

```nix
config.extensions.identity
```

*Declared by:*
 - [modules/morphe\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/morphe.nix)



## extensions\.morphe\.jdk



Java runtime for the patcher\.



*Type:*
package



*Default:*

```nix
pkgs.jdk21_headless
```

*Declared by:*
 - [modules/morphe\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/morphe.nix)



## extensions\.morphe\.mode



` mount `: bind-mount the patched base\.apk over the stock install (needs
KernelSU or Magisk; keeps Google’s signature)\. ` install `: sign the
patched app with ` signing ` and install it (no root)\.



*Type:*
one of “mount”, “install”



*Default:*

```nix
"mount"
```

*Declared by:*
 - [modules/morphe\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/morphe.nix)



## extensions\.morphe\.signing



Signing key for ` mode = "install" `\.



*Type:*
null or (submodule)



*Default:*

```nix
null
```

*Declared by:*
 - [modules/morphe\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/morphe.nix)



## extensions\.morphe\.signing\.alias



Key alias, when the keystore holds more than one key\.



*Type:*
null or string



*Default:*

```nix
null
```

*Declared by:*
 - [modules/morphe\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/morphe.nix)



## extensions\.morphe\.signing\.keystore



Keystore path on the controller, read at plan/apply time\. Keep it out of the Nix store\.



*Type:*
string



*Example:*

```nix
"/run/agenix/morphe-keystore"
```

*Declared by:*
 - [modules/morphe\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/morphe.nix)



## extensions\.morphe\.signing\.passwordFile



File holding the keystore password (apksigner ` --ks-pass file: `)\.



*Type:*
string



*Example:*

```nix
"/run/agenix/morphe-keystore-pass"
```

*Declared by:*
 - [modules/morphe\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/morphe.nix)



## extensions\.nexfusion\.enable



Whether to enable declarative NexFusion patch sources and switches (needs root and Vector)\.



*Type:*
boolean



*Default:*

```nix
false
```



*Example:*

```nix
true
```

*Declared by:*
 - [modules/nexfusion\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/nexfusion.nix)



## extensions\.nexfusion\.package



Package name of the NexFusion manager, which is also its Vector module\.



*Type:*
string



*Default:*

```nix
"io.github.a092devs.nexfusion"
```

*Declared by:*
 - [modules/nexfusion\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/nexfusion.nix)



## extensions\.nexfusion\.identity



getprop values the connected device must report\.



*Type:*
attribute set of string



*Default:*

```nix
config.extensions.identity
```

*Declared by:*
 - [modules/nexfusion\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/nexfusion.nix)



## extensions\.nexfusion\.patches



Patch switches: bundle id, then target app package, then patch name\. Only
declared switches are written; the rest keep the bundle’s ` use ` default
or what was set in the app\.



*Type:*
attribute set of attribute set of attribute set of boolean



*Default:*

```nix
{ }
```



*Example:*

```nix
{
  "io.github.a092devs.nexfusion.bundle.m1" = {
    "com.bereal.ft" = {
      "Hide ads" = true;
    };
  };
}
```

*Declared by:*
 - [modules/nexfusion\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/nexfusion.nix)



## extensions\.nexfusion\.sources



Patch sources by id\. Sources added in the app and not declared here are kept\.



*Type:*
attribute set of (submodule)



*Default:*

```nix
{ }
```

*Declared by:*
 - [modules/nexfusion\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/nexfusion.nix)



## extensions\.nexfusion\.sources\.\<name>\.enabled



Use this source for discovery and updates\.



*Type:*
boolean



*Default:*

```nix
true
```

*Declared by:*
 - [modules/nexfusion\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/nexfusion.nix)



## extensions\.nexfusion\.sources\.\<name>\.name



Name shown in NexFusion’s Patches tab\.



*Type:*
string



*Default:*

```nix
<id>
```

*Declared by:*
 - [modules/nexfusion\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/nexfusion.nix)



## extensions\.nexfusion\.sources\.\<name>\.prerelease



Also consider GitHub pre-releases\.



*Type:*
boolean



*Default:*

```nix
false
```

*Declared by:*
 - [modules/nexfusion\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/nexfusion.nix)



## extensions\.nexfusion\.sources\.\<name>\.url



` owner/repo ` (bundles from its latest release’s ` .nxb ` assets) or an https bundle JSON URL\.



*Type:*
string



*Example:*

```nix
"DivitMittal/morphe-nexfusion"
```

*Declared by:*
 - [modules/nexfusion\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/nexfusion.nix)



## extensions\.nexfusion\.sources\.\<name>\.version



Release that must be installed from this source\. ` apply ` fails until it is\.



*Type:*
null or string



*Default:*

```nix
null
```



*Example:*

```nix
"1.0.2"
```

*Declared by:*
 - [modules/nexfusion\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/nexfusion.nix)



## extensions\.nexfusion\.targets



Apps the declared switches cover; each must be in NexFusion’s Vector scope\.



*Type:*
list of string *(read only)*



*Default:*

```nix
app packages named in patches
```

*Declared by:*
 - [modules/nexfusion\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/nexfusion.nix)



## extensions\.prefix



Prefix for this device’s flake package and check names\.



*Type:*
string



*Default:*

```nix
lib.toLower config.device.name
```

*Declared by:*
 - [modules/extensions\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/extensions.nix)



## extensions\.rexpocket\.enable



Whether to enable declarative RexPocket hosts and preferences\.



*Type:*
boolean



*Default:*

```nix
false
```



*Example:*

```nix
true
```

*Declared by:*
 - [modules/rexpocket\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/rexpocket.nix)



## extensions\.rexpocket\.package



Android package name of RexPocket\.



*Type:*
string



*Default:*

```nix
"me.leaver.rexpocket"
```

*Declared by:*
 - [modules/rexpocket\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/rexpocket.nix)



## extensions\.rexpocket\.hosts



Rex servers\. Declared IDs are replaced; hosts added in the app are kept\.



*Type:*
attribute set of (submodule)



*Default:*

```nix
{ }
```

*Declared by:*
 - [modules/rexpocket\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/rexpocket.nix)



## extensions\.rexpocket\.hosts\.\<name>\.host



Address or MagicDNS name of the Rex server\.



*Type:*
string

*Declared by:*
 - [modules/rexpocket\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/rexpocket.nix)



## extensions\.rexpocket\.hosts\.\<name>\.label



Name shown in the host list\.



*Type:*
string



*Default:*

```nix
"‹name›"
```

*Declared by:*
 - [modules/rexpocket\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/rexpocket.nix)



## extensions\.rexpocket\.hosts\.\<name>\.plaintext



Plain HTTP/WebSocket (a Rex ` --extra-listen ` port) instead of TLS\.



*Type:*
boolean



*Default:*

```nix
true
```

*Declared by:*
 - [modules/rexpocket\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/rexpocket.nix)



## extensions\.rexpocket\.hosts\.\<name>\.port



Rex listener port, or the SSH port for SSH hosts\. Default 7297, or 22 with ` sshUser `\.



*Type:*
null or 16 bit unsigned integer; between 0 and 65535 (both inclusive)



*Default:*

```nix
null
```

*Declared by:*
 - [modules/rexpocket\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/rexpocket.nix)



## extensions\.rexpocket\.hosts\.\<name>\.sshUser



SSH account; non-empty reaches Rex through an SSH tunnel instead of a listener\.



*Type:*
string



*Default:*

```nix
""
```

*Declared by:*
 - [modules/rexpocket\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/rexpocket.nix)



## extensions\.rexpocket\.hosts\.\<name>\.viaTailscale



Dial through the app’s built-in Tailscale node\.



*Type:*
boolean



*Default:*

```nix
false
```

*Declared by:*
 - [modules/rexpocket\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/rexpocket.nix)



## extensions\.rexpocket\.identity



getprop values the connected device must report before anything is changed\.



*Type:*
attribute set of string



*Default:*

```nix
config.extensions.identity
```



*Example:*

```nix
{
  "ro.product.model" = "CPH2767";
}
```

*Declared by:*
 - [modules/rexpocket\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/rexpocket.nix)



## extensions\.rexpocket\.settings



Raw SharedPreferences keys (see RexPocket’s HostStore\.kt)\. Booleans,
strings and floats map to the matching XML element; ints to \<int>\.
Unlisted keys are left alone\.



*Type:*
attribute set of (boolean or string or floating point number or signed integer)



*Default:*

```nix
{ }
```



*Example:*

```nix
{
  background_alerts = true;
  design_mode = "Dark";
  font_scale = 1.0;
}
```

*Declared by:*
 - [modules/rexpocket\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/rexpocket.nix)



## extensions\.shared



Python helpers a device’s own tools can put on ` PYTHONPATH `:
` keyboard ` (` deploy `: AdbDevice, root_shell) and ` lib ` (` prefs ` and the
reconcilers)\.



*Type:*
attribute set of absolute path *(read only)*



*Default:*

```nix
{ keyboard = ./keyboard; lib = ./lib; }
```

*Declared by:*
 - [modules/extensions\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/extensions.nix)



## extensions\.sounds\.enable



Whether to enable a declarative ringtone and notification sound\.



*Type:*
boolean



*Default:*

```nix
false
```



*Example:*

```nix
true
```

*Declared by:*
 - [modules/sounds\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/sounds.nix)



## extensions\.sounds\.notification



This option has no description\.



*Type:*
submodule

*Declared by:*
 - [modules/sounds\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/sounds.nix)



## extensions\.sounds\.notification\.duration



Clip length in seconds when ` start ` is set\.



*Type:*
floating point number



*Default:*

```nix
3.0
```

*Declared by:*
 - [modules/sounds\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/sounds.nix)



## extensions\.sounds\.notification\.fadeOut



Fade-out length at the end of a trimmed clip\.



*Type:*
floating point number



*Default:*

```nix
0.4
```

*Declared by:*
 - [modules/sounds\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/sounds.nix)



## extensions\.sounds\.notification\.name



Basename on the device; also the title the picker shows\.



*Type:*
string

*Declared by:*
 - [modules/sounds\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/sounds.nix)



## extensions\.sounds\.notification\.source



Audio file for the notification (e\.g\. a pkgs\.requireFile pin)\.



*Type:*
package

*Declared by:*
 - [modules/sounds\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/sounds.nix)



## extensions\.sounds\.notification\.start



Trim start in seconds; null keeps the file untouched (lossless copy)\.



*Type:*
null or floating point number



*Default:*

```nix
null
```

*Declared by:*
 - [modules/sounds\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/sounds.nix)



## extensions\.sounds\.notificationKeys



` settings system ` keys set to the notification URI\.



*Type:*
list of string



*Default:*

```nix
[
  "notification_sound"
]
```

*Declared by:*
 - [modules/sounds\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/sounds.nix)



## extensions\.sounds\.ringtone



This option has no description\.



*Type:*
submodule

*Declared by:*
 - [modules/sounds\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/sounds.nix)



## extensions\.sounds\.ringtone\.duration



Clip length in seconds when ` start ` is set\.



*Type:*
floating point number



*Default:*

```nix
3.0
```

*Declared by:*
 - [modules/sounds\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/sounds.nix)



## extensions\.sounds\.ringtone\.fadeOut



Fade-out length at the end of a trimmed clip\.



*Type:*
floating point number



*Default:*

```nix
0.4
```

*Declared by:*
 - [modules/sounds\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/sounds.nix)



## extensions\.sounds\.ringtone\.name



Basename on the device; also the title the picker shows\.



*Type:*
string

*Declared by:*
 - [modules/sounds\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/sounds.nix)



## extensions\.sounds\.ringtone\.source



Audio file for the ringtone (e\.g\. a pkgs\.requireFile pin)\.



*Type:*
package

*Declared by:*
 - [modules/sounds\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/sounds.nix)



## extensions\.sounds\.ringtone\.start



Trim start in seconds; null keeps the file untouched (lossless copy)\.



*Type:*
null or floating point number



*Default:*

```nix
null
```

*Declared by:*
 - [modules/sounds\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/sounds.nix)



## extensions\.sounds\.ringtoneKeys



` settings system ` keys set to the ringtone URI (add OEM-specific ones here)\.



*Type:*
list of string



*Default:*

```nix
[
  "ringtone"
  "ringtone_sim2"
]
```

*Declared by:*
 - [modules/sounds\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/sounds.nix)



## extensions\.syncthing\.enable



Whether to enable declarative Syncthing-Fork setup\.



*Type:*
boolean



*Default:*

```nix
false
```



*Example:*

```nix
true
```

*Declared by:*
 - [modules/syncthing\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/syncthing.nix)



## extensions\.syncthing\.package



Android package name\.



*Type:*
string



*Default:*

```nix
"com.github.catfriend1.syncthingfork"
```

*Declared by:*
 - [modules/syncthing\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/syncthing.nix)



## extensions\.syncthing\.devices



Remote devices, keyed by name\. Devices added on the phone are kept\.



*Type:*
attribute set of (submodule)



*Default:*

```nix
{ }
```

*Declared by:*
 - [modules/syncthing\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/syncthing.nix)



## extensions\.syncthing\.devices\.\<name>\.addresses



Device addresses\.



*Type:*
list of string



*Default:*

```nix
[
  "dynamic"
]
```

*Declared by:*
 - [modules/syncthing\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/syncthing.nix)



## extensions\.syncthing\.devices\.\<name>\.id



Syncthing device ID\.



*Type:*
string

*Declared by:*
 - [modules/syncthing\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/syncthing.nix)



## extensions\.syncthing\.folders



Folders, keyed by Syncthing folder ID (must match the peers’ IDs)\.



*Type:*
attribute set of (submodule)



*Default:*

```nix
{ }
```

*Declared by:*
 - [modules/syncthing\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/syncthing.nix)



## extensions\.syncthing\.folders\.\<name>\.devices



Names from ` devices ` to share this folder with\.



*Type:*
list of string



*Default:*

```nix
[ ]
```

*Declared by:*
 - [modules/syncthing\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/syncthing.nix)



## extensions\.syncthing\.folders\.\<name>\.label



Folder label; defaults to the folder ID\.



*Type:*
null or string



*Default:*

```nix
null
```

*Declared by:*
 - [modules/syncthing\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/syncthing.nix)



## extensions\.syncthing\.folders\.\<name>\.path



Absolute path under /storage/emulated/0\.



*Type:*
string

*Declared by:*
 - [modules/syncthing\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/syncthing.nix)



## extensions\.syncthing\.folders\.\<name>\.type



Folder type\.



*Type:*
one of “sendreceive”, “sendonly”, “receiveonly”, “receiveencrypted”



*Default:*

```nix
"sendreceive"
```

*Declared by:*
 - [modules/syncthing\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/syncthing.nix)



## extensions\.syncthing\.identity



getprop values the connected device must report\.



*Type:*
attribute set of string



*Default:*

```nix
config.extensions.identity
```

*Declared by:*
 - [modules/syncthing\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/syncthing.nix)



## extensions\.syncthing\.name



This phone’s Syncthing device name\.



*Type:*
string



*Default:*

```nix
config.device.name
```

*Declared by:*
 - [modules/syncthing\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/syncthing.nix)



## extensions\.syncthing\.settings



App SharedPreferences (keys from the app’s Constants\.java)\.



*Type:*
attribute set of (boolean or string or signed integer or floating point number)



*Default:*

```nix
{ }
```



*Example:*

```nix
{
  always_run_in_background = true;
  run_on_mobile_data = false;
}
```

*Declared by:*
 - [modules/syncthing\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/syncthing.nix)



## extensions\.thunderbird\.enable



Whether to enable Thunderbird for Android account import\.



*Type:*
boolean



*Default:*

```nix
false
```



*Example:*

```nix
true
```

*Declared by:*
 - [modules/thunderbird\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/thunderbird.nix)



## extensions\.thunderbird\.package



Android package id of the Thunderbird build to launch\.



*Type:*
string



*Default:*

```nix
"net.thunderbird.android"
```

*Declared by:*
 - [modules/thunderbird\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/thunderbird.nix)



## extensions\.thunderbird\.accounts



home-manager ` accounts.email.accounts `; those with thunderbird\.enable are exported\.



*Type:*
lazy attribute set of raw value



*Default:*

```nix
{ }
```

*Declared by:*
 - [modules/thunderbird\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/thunderbird.nix)



## extensions\.thunderbird\.passwordSecret



age-encrypted ` accountName=appPassword ` file for non-OAuth accounts\.



*Type:*
string

*Declared by:*
 - [modules/thunderbird\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/thunderbird.nix)



## extensions\.thunderbird\.uuidNamespace



Seed for stable per-account UUIDs\. Changing it duplicates accounts on re-import\.



*Type:*
string



*Default:*

```nix
"infra-nixCfg/example/thunderbird"
```

*Declared by:*
 - [modules/thunderbird\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/thunderbird.nix)



## extensions\.titanium\.extensions



Chrome Web Store IDs to declare through Titanium’s external extension loader\. Unlisted declarations are left alone\.



*Type:*
list of string



*Default:*

```nix
[ ]
```

*Declared by:*
 - [modules/titanium\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/titanium.nix)



## extensions\.titanium\.identity



Required Android getprop values\.



*Type:*
attribute set of string



*Default:*

```nix
config.extensions.identity
```

*Declared by:*
 - [modules/titanium\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/titanium.nix)



## extensions\.vector\.enable



Whether to enable declarative Vector module settings\.



*Type:*
boolean



*Default:*

```nix
false
```



*Example:*

```nix
true
```

*Declared by:*
 - [modules/vector\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/vector.nix)



## extensions\.vector\.identity



getprop values the connected device must report\.



*Type:*
attribute set of string



*Default:*

```nix
config.extensions.identity
```

*Declared by:*
 - [modules/vector\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/vector.nix)



## extensions\.vector\.modules



Vector modules to reconcile, by the name known to lib/vectorprefs\.py\.



*Type:*
attribute set of (submodule)



*Default:*

```nix
{ }
```

*Declared by:*
 - [modules/vector\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/vector.nix)



## extensions\.vector\.modules\.\<name>\.settings



Switches merged over the store’s defaults\. Keys must exist in that store\.



*Type:*
attribute set of boolean



*Default:*

```nix
{ }
```

*Declared by:*
 - [modules/vector\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/vector.nix)


