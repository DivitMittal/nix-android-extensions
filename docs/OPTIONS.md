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



## extensions\.blackout\.enable



Whether to enable declarative BlackOut OLED dark-mode configuration\.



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
 - [modules/blackout\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/blackout.nix)



## extensions\.blackout\.package



BlackOut Android package name\.



*Type:*
string



*Default:*

```nix
"com.umutk.blackout"
```

*Declared by:*
 - [modules/blackout\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/blackout.nix)



## extensions\.blackout\.appLists\.crush_apps

Packages with black crush enabled\.



*Type:*
null or (list of string)



*Default:*

```nix
null
```

*Declared by:*
 - [modules/blackout\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/blackout.nix)



## extensions\.blackout\.appLists\.editor_apps



Packages with recolor editor enabled\.



*Type:*
null or (list of string)



*Default:*

```nix
null
```

*Declared by:*
 - [modules/blackout\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/blackout.nix)



## extensions\.blackout\.appLists\.fd_apps



Packages with Force Dark enabled\.



*Type:*
null or (list of string)



*Default:*

```nix
null
```

*Declared by:*
 - [modules/blackout\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/blackout.nix)



## extensions\.blackout\.appLists\.inv_apps



Packages with inversion enabled\.



*Type:*
null or (list of string)



*Default:*

```nix
null
```

*Declared by:*
 - [modules/blackout\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/blackout.nix)



## extensions\.blackout\.appLists\.lsp_off



Packages excluded from LSPosed hooks\.



*Type:*
null or (list of string)



*Default:*

```nix
null
```

*Declared by:*
 - [modules/blackout\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/blackout.nix)



## extensions\.blackout\.appLists\.ly_apps



Packages with overlay dimming enabled\.



*Type:*
null or (list of string)



*Default:*

```nix
null
```

*Declared by:*
 - [modules/blackout\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/blackout.nix)



## extensions\.blackout\.appLists\.pages_apps



Packages in the Pages list\.



*Type:*
null or (list of string)



*Default:*

```nix
null
```

*Declared by:*
 - [modules/blackout\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/blackout.nix)



## extensions\.blackout\.appLists\.pgmod_apps



Packages with Dark Pages module hook enabled\.



*Type:*
null or (list of string)



*Default:*

```nix
null
```

*Declared by:*
 - [modules/blackout\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/blackout.nix)



## extensions\.blackout\.appLists\.smart_apps



Packages with Smart Dark enabled\.



*Type:*
null or (list of string)



*Default:*

```nix
null
```

*Declared by:*
 - [modules/blackout\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/blackout.nix)



## extensions\.blackout\.apps



Per-package BlackOut rules (` rc_* `, ` ov_* `, ` ovno_* `, ` pgview_* `)\.



*Type:*
attribute set of (submodule)



*Default:*

```nix
{ }
```

*Declared by:*
 - [modules/blackout\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/blackout.nix)



## extensions\.blackout\.apps\.\<name>\.overlay



Resource overlay color map string written to ` ov_<pkg> ` (` name=rrggbb;... `)\.



*Type:*
null or string



*Default:*

```nix
null
```

*Declared by:*
 - [modules/blackout\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/blackout.nix)



## extensions\.blackout\.apps\.\<name>\.overlayRefused



Whether overlay application is refused (` ovno_<pkg> `)\.



*Type:*
null or boolean



*Default:*

```nix
null
```

*Declared by:*
 - [modules/blackout\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/blackout.nix)



## extensions\.blackout\.apps\.\<name>\.pageViews



View class/ID names for Dark Pages view-effect hooks (` pgview_<pkg> `)\.



*Type:*
null or (list of string)



*Default:*

```nix
null
```

*Declared by:*
 - [modules/blackout\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/blackout.nix)



## extensions\.blackout\.apps\.\<name>\.recolor



Recolor rule string written to ` rc_<pkg> `\.



*Type:*
null or string



*Default:*

```nix
null
```

*Declared by:*
 - [modules/blackout\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/blackout.nix)



## extensions\.blackout\.extraSettings



Additional raw SharedPreferences keys merged into ` blackout.xml ` (` null ` deletes a key)\.



*Type:*
attribute set of anything



*Default:*

```nix
{ }
```

*Declared by:*
 - [modules/blackout\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/blackout.nix)



## extensions\.blackout\.file



SharedPreferences XML file inside BlackOut’s shared_prefs directory\.



*Type:*
string



*Default:*

```nix
"blackout.xml"
```

*Declared by:*
 - [modules/blackout\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/blackout.nix)



## extensions\.blackout\.identity



getprop values the connected device must report\.



*Type:*
attribute set of string



*Default:*

```nix
config.extensions.identity
```

*Declared by:*
 - [modules/blackout\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/blackout.nix)



## extensions\.blackout\.prefer



Preferred privilege backend (` prefer `)\.



*Type:*
null or one of “root”, “shizuku”, “adb”



*Default:*

```nix
null
```



*Example:*

```nix
"root"
```

*Declared by:*
 - [modules/blackout\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/blackout.nix)



## extensions\.blackout\.sliders\.crush_level



Black crush level\.



*Type:*
null or signed integer or floating point number



*Default:*

```nix
null
```

*Declared by:*
 - [modules/blackout\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/blackout.nix)



## extensions\.blackout\.sliders\.dim_level



Root extra-dim level\.



*Type:*
null or signed integer or floating point number



*Default:*

```nix
null
```

*Declared by:*
 - [modules/blackout\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/blackout.nix)



## extensions\.blackout\.sliders\.keep



Percentage of original grey to keep (0\.0 = pure black)\.



*Type:*
null or signed integer or floating point number



*Default:*

```nix
null
```

*Declared by:*
 - [modules/blackout\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/blackout.nix)



## extensions\.blackout\.sliders\.limit



Maximum dark grey luminance threshold to crush to black (default 56\.0)\.



*Type:*
null or signed integer or floating point number



*Default:*

```nix
null
```

*Declared by:*
 - [modules/blackout\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/blackout.nix)



## extensions\.blackout\.sliders\.ly_alpha



Overlay dimming layer alpha\.



*Type:*
null or signed integer or floating point number



*Default:*

```nix
null
```

*Declared by:*
 - [modules/blackout\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/blackout.nix)



## extensions\.blackout\.sliders\.ly_color



Overlay dimming layer color integer\.



*Type:*
null or signed integer



*Default:*

```nix
null
```

*Declared by:*
 - [modules/blackout\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/blackout.nix)



## extensions\.blackout\.sliders\.pg_b



Dark Pages background blue channel (0\.0-255\.0)\.



*Type:*
null or signed integer or floating point number



*Default:*

```nix
null
```

*Declared by:*
 - [modules/blackout\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/blackout.nix)



## extensions\.blackout\.sliders\.pg_g



Dark Pages background green channel (0\.0-255\.0)\.



*Type:*
null or signed integer or floating point number



*Default:*

```nix
null
```

*Declared by:*
 - [modules/blackout\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/blackout.nix)



## extensions\.blackout\.sliders\.pg_r



Dark Pages background red channel (0\.0-255\.0)\.



*Type:*
null or signed integer or floating point number



*Default:*

```nix
null
```

*Declared by:*
 - [modules/blackout\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/blackout.nix)



## extensions\.blackout\.sliders\.pg_strength



Dark Pages inversion strength\.



*Type:*
null or signed integer or floating point number



*Default:*

```nix
null
```

*Declared by:*
 - [modules/blackout\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/blackout.nix)



## extensions\.blackout\.sliders\.pg_text



Dark Pages text brightness (0\.0-255\.0)\.



*Type:*
null or signed integer or floating point number



*Default:*

```nix
null
```

*Declared by:*
 - [modules/blackout\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/blackout.nix)



## extensions\.blackout\.sliders\.tint



Optional ARGB tint integer for crushed greys (0 = none)\.



*Type:*
null or signed integer



*Default:*

```nix
null
```

*Declared by:*
 - [modules/blackout\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/blackout.nix)



## extensions\.blackout\.switches\.amo_soft



Soften near-white text/surfaces on AMOLED to reduce halation\.



*Type:*
null or boolean



*Default:*

```nix
null
```

*Declared by:*
 - [modules/blackout\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/blackout.nix)



## extensions\.blackout\.switches\.fdsys_on



Enable system-wide Force Dark\.



*Type:*
null or boolean



*Default:*

```nix
null
```

*Declared by:*
 - [modules/blackout\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/blackout.nix)



## extensions\.blackout\.switches\.glob_pure



Enable global pure black mode\.



*Type:*
null or boolean



*Default:*

```nix
null
```

*Declared by:*
 - [modules/blackout\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/blackout.nix)



## extensions\.blackout\.switches\.hook_test



Enable BlackOut hook diagnostics/counters\.



*Type:*
null or boolean



*Default:*

```nix
null
```

*Declared by:*
 - [modules/blackout\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/blackout.nix)



## extensions\.blackout\.switches\.inv_on



Enable display inversion\.



*Type:*
null or boolean



*Default:*

```nix
null
```

*Declared by:*
 - [modules/blackout\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/blackout.nix)



## extensions\.blackout\.switches\.lsp_on



Enable LSPosed/Vector hooks\.



*Type:*
null or boolean



*Default:*

```nix
null
```

*Declared by:*
 - [modules/blackout\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/blackout.nix)



## extensions\.blackout\.switches\.ly_on



Enable overlay dimming layer\.



*Type:*
null or boolean



*Default:*

```nix
null
```

*Declared by:*
 - [modules/blackout\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/blackout.nix)



## extensions\.blackout\.switches\.ly_protect



Protect the overlay dimming layer\.



*Type:*
null or boolean



*Default:*

```nix
null
```

*Declared by:*
 - [modules/blackout\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/blackout.nix)



## extensions\.blackout\.switches\.pg_hue



Preserve hue when inverting light pages\.



*Type:*
null or boolean



*Default:*

```nix
null
```

*Declared by:*
 - [modules/blackout\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/blackout.nix)



## extensions\.blackout\.switches\.pg_on



Enable Dark Pages mode\.



*Type:*
null or boolean



*Default:*

```nix
null
```

*Declared by:*
 - [modules/blackout\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/blackout.nix)



## extensions\.blackout\.switches\.sysdark_on



Force system dark theme\.



*Type:*
null or boolean



*Default:*

```nix
null
```

*Declared by:*
 - [modules/blackout\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/blackout.nix)



## extensions\.blackout\.switches\.web_black



Turn dark WebView backgrounds pure black\.



*Type:*
null or boolean



*Default:*

```nix
null
```

*Declared by:*
 - [modules/blackout\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/blackout.nix)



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



## extensions\.cucuto\.enable



Whether to enable declarative Cucuto sound packs, repositories, and per-contact voice routing\.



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
 - [modules/cucuto\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/cucuto.nix)



## extensions\.cucuto\.package



Cucuto Android package name\.



*Type:*
string



*Default:*

```nix
"app.mauri.cucuto"
```

*Declared by:*
 - [modules/cucuto\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/cucuto.nix)



## extensions\.cucuto\.contacts



Per-contact voice and ringtone assignments upserted into ` cucuto.db `\.
For private phone numbers / JIDs, you can keep this empty and pass
` --contacts-file /path/to/contacts.json ` at deploy time instead\.



*Type:*
attribute set of (submodule)



*Default:*

```nix
{ }
```

*Declared by:*
 - [modules/cucuto\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/cucuto.nix)



## extensions\.cucuto\.contacts\.\<name>\.displayName



Contact display name in Cucuto\.



*Type:*
string



*Default:*

```nix
<name>
```

*Declared by:*
 - [modules/cucuto\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/cucuto.nix)



## extensions\.cucuto\.contacts\.\<name>\.groupPolicy



Group routing policy (` GROUP `, etc\.)\.



*Type:*
string



*Default:*

```nix
"GROUP"
```

*Declared by:*
 - [modules/cucuto\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/cucuto.nix)



## extensions\.cucuto\.contacts\.\<name>\.isGroup



Whether this entry represents a group conversation\.



*Type:*
boolean



*Default:*

```nix
false
```

*Declared by:*
 - [modules/cucuto\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/cucuto.nix)



## extensions\.cucuto\.contacts\.\<name>\.keys



Contact keys (` PHONE_NUMBER `, ` PHONE_JID `, ` LID `, etc\.) matched by Cucuto\.



*Type:*
list of (submodule)



*Default:*

```nix
[ ]
```

*Declared by:*
 - [modules/cucuto\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/cucuto.nix)



## extensions\.cucuto\.contacts\.\<name>\.keys\.\*\.packageName



Messaging app package name (empty string for generic ` PHONE_NUMBER ` keys)\.



*Type:*
string



*Default:*

```nix
""
```



*Example:*

```nix
"com.whatsapp"
```

*Declared by:*
 - [modules/cucuto\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/cucuto.nix)



## extensions\.cucuto\.contacts\.\<name>\.keys\.\*\.displayName



Optional key-level display name\.



*Type:*
null or string



*Default:*

```nix
null
```

*Declared by:*
 - [modules/cucuto\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/cucuto.nix)



## extensions\.cucuto\.contacts\.\<name>\.keys\.\*\.kind



Key kind (` PHONE_NUMBER `, ` PHONE_JID `, ` LID `, etc\.)\.



*Type:*
string



*Example:*

```nix
"PHONE_JID"
```

*Declared by:*
 - [modules/cucuto\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/cucuto.nix)



## extensions\.cucuto\.contacts\.\<name>\.keys\.\*\.value



Contact identifier value for ` kind `\.



*Type:*
string

*Declared by:*
 - [modules/cucuto\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/cucuto.nix)



## extensions\.cucuto\.contacts\.\<name>\.ringtone



Optional phone ringtone assignment for this contact\.



*Type:*
null or (submodule)



*Default:*

```nix
null
```

*Declared by:*
 - [modules/cucuto\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/cucuto.nix)



## extensions\.cucuto\.contacts\.\<name>\.ringtone\.characterId



Character ID for call ringtone\.



*Type:*
null or string



*Default:*

```nix
null
```

*Declared by:*
 - [modules/cucuto\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/cucuto.nix)



## extensions\.cucuto\.contacts\.\<name>\.ringtone\.choice



Ringtone choice kind (` CHARACTER `, etc\.)\.



*Type:*
string



*Default:*

```nix
"CHARACTER"
```

*Declared by:*
 - [modules/cucuto\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/cucuto.nix)



## extensions\.cucuto\.contacts\.\<name>\.ringtone\.followsVoice



Whether the ringtone follows the contact’s voice assignment\.



*Type:*
boolean



*Default:*

```nix
true
```

*Declared by:*
 - [modules/cucuto\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/cucuto.nix)



## extensions\.cucuto\.contacts\.\<name>\.ringtone\.mode



Ringtone selection mode\.



*Type:*
string



*Default:*

```nix
"RANDOM"
```

*Declared by:*
 - [modules/cucuto\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/cucuto.nix)



## extensions\.cucuto\.contacts\.\<name>\.ringtone\.packId



Pack ID for call ringtone (null when following voice or system)\.



*Type:*
null or string



*Default:*

```nix
null
```

*Declared by:*
 - [modules/cucuto\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/cucuto.nix)



## extensions\.cucuto\.contacts\.\<name>\.ringtone\.rules



Optional serialized ringtone rules JSON\.



*Type:*
null or string



*Default:*

```nix
null
```

*Declared by:*
 - [modules/cucuto\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/cucuto.nix)



## extensions\.cucuto\.contacts\.\<name>\.ringtone\.variant



Specific ringtone variant file if fixed\.



*Type:*
null or string



*Default:*

```nix
null
```

*Declared by:*
 - [modules/cucuto\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/cucuto.nix)



## extensions\.cucuto\.contacts\.\<name>\.voice



Notification voice assignment for this contact\.



*Type:*
null or (submodule)



*Default:*

```nix
null
```

*Declared by:*
 - [modules/cucuto\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/cucuto.nix)



## extensions\.cucuto\.contacts\.\<name>\.voice\.characterId



Character ID inside ` packId `\.



*Type:*
string



*Example:*

```nix
"frog"
```

*Declared by:*
 - [modules/cucuto\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/cucuto.nix)



## extensions\.cucuto\.contacts\.\<name>\.voice\.disabledClips



Clip paths disabled for this contact\.



*Type:*
list of string



*Default:*

```nix
[ ]
```

*Declared by:*
 - [modules/cucuto\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/cucuto.nix)



## extensions\.cucuto\.contacts\.\<name>\.voice\.hapticOverride



Optional JSON haptic override string\.



*Type:*
null or string



*Default:*

```nix
null
```

*Declared by:*
 - [modules/cucuto\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/cucuto.nix)



## extensions\.cucuto\.contacts\.\<name>\.voice\.packId



Installed sound pack ID\.



*Type:*
string



*Example:*

```nix
"app.mauri.demo.chiptune-critters"
```

*Declared by:*
 - [modules/cucuto\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/cucuto.nix)



## extensions\.cucuto\.datastore



AndroidX Preferences DataStore name inside ` files/datastore/ `\.



*Type:*
string



*Default:*

```nix
"settings"
```

*Declared by:*
 - [modules/cucuto\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/cucuto.nix)



## extensions\.cucuto\.identity



getprop values the connected device must report\.



*Type:*
attribute set of string



*Default:*

```nix
config.extensions.identity
```

*Declared by:*
 - [modules/cucuto\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/cucuto.nix)



## extensions\.cucuto\.packs



Declarative sound packs installed into ` files/packs/<packId>/<version>/ ` and registered in ` installed_packs `\.



*Type:*
attribute set of (submodule)



*Default:*

```nix
{ }
```

*Declared by:*
 - [modules/cucuto\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/cucuto.nix)



## extensions\.cucuto\.packs\.\<name>\.downloadUrl



Optional download URL recorded on the ` installed_packs ` row (defaults to ` url `)\.



*Type:*
null or string



*Default:*

```nix
null
```

*Declared by:*
 - [modules/cucuto\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/cucuto.nix)



## extensions\.cucuto\.packs\.\<name>\.hash



SRI hash for ` url `\.



*Type:*
null or string



*Default:*

```nix
null
```

*Declared by:*
 - [modules/cucuto\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/cucuto.nix)



## extensions\.cucuto\.packs\.\<name>\.path



Local directory or Nix derivation containing an unpacked Cucuto pack (` pack.json ` + clips)\.



*Type:*
null or absolute path



*Default:*

```nix
null
```

*Declared by:*
 - [modules/cucuto\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/cucuto.nix)



## extensions\.cucuto\.packs\.\<name>\.repositoryUrl



Optional repository URL recorded on the ` installed_packs ` row\.



*Type:*
null or string



*Default:*

```nix
null
```

*Declared by:*
 - [modules/cucuto\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/cucuto.nix)



## extensions\.cucuto\.packs\.\<name>\.url



URL of a ` .cucuto ` / ` .zip ` sound pack archive to fetch and unpack in Nix\.



*Type:*
null or string



*Default:*

```nix
null
```

*Declared by:*
 - [modules/cucuto\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/cucuto.nix)



## extensions\.cucuto\.removeUndeclaredPacks



When true, remove installed packs not listed in ` packs `\.



*Type:*
boolean



*Default:*

```nix
false
```

*Declared by:*
 - [modules/cucuto\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/cucuto.nix)



## extensions\.cucuto\.repositories



Pack repositories upserted into ` cucuto.db ` (` repositories ` table)\.



*Type:*
list of (submodule)



*Default:*

```nix
[ ]
```

*Declared by:*
 - [modules/cucuto\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/cucuto.nix)



## extensions\.cucuto\.repositories\.\*\.enabled



Whether this repository is enabled\.



*Type:*
boolean



*Default:*

```nix
true
```

*Declared by:*
 - [modules/cucuto\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/cucuto.nix)



## extensions\.cucuto\.repositories\.\*\.authType



Repository auth type (` NONE `, etc\.)\.



*Type:*
string



*Default:*

```nix
"NONE"
```

*Declared by:*
 - [modules/cucuto\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/cucuto.nix)



## extensions\.cucuto\.repositories\.\*\.isDefault



Whether this repository is marked as default\.



*Type:*
boolean



*Default:*

```nix
false
```

*Declared by:*
 - [modules/cucuto\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/cucuto.nix)



## extensions\.cucuto\.repositories\.\*\.name



Display name shown in Cucuto’s Discover tab\.



*Type:*
string

*Declared by:*
 - [modules/cucuto\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/cucuto.nix)



## extensions\.cucuto\.repositories\.\*\.url



Repository index JSON URL\.



*Type:*
string



*Example:*

```nix
"https://cucuto.mauri.app/repo/index.json"
```

*Declared by:*
 - [modules/cucuto\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/cucuto.nix)



## extensions\.cucuto\.settings



DataStore keys merged into ` settings.preferences_pb ` (e\.g\. ` routing_enabled `, ` onboarding_completed `)\.



*Type:*
attribute set of anything



*Default:*

```nix
{
  routing_enabled = true;
}
```

*Declared by:*
 - [modules/cucuto\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/cucuto.nix)



## extensions\.davx5\.enable



Whether to enable DAVx5 accounts for calendars and contacts\.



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
 - [modules/davx5\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/davx5.nix)



## extensions\.davx5\.package



Android package name\.



*Type:*
string



*Default:*

```nix
"at.bitfire.davdroid"
```

*Declared by:*
 - [modules/davx5\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/davx5.nix)



## extensions\.davx5\.accounts



home-manager ` accounts.email.accounts `\. Those with an app password and a known server are added\.



*Type:*
lazy attribute set of raw value



*Default:*

```nix
config.extensions.thunderbird.accounts
```

*Declared by:*
 - [modules/davx5\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/davx5.nix)



## extensions\.davx5\.identity



getprop values the connected device must report\.



*Type:*
attribute set of string



*Default:*

```nix
config.extensions.identity
```

*Declared by:*
 - [modules/davx5\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/davx5.nix)



## extensions\.davx5\.overrides



Exceptions by account name\. A URL may also be that of a single calendar, as
copied from the provider’s settings\.



*Type:*
attribute set of (submodule)



*Default:*

```nix
{ }
```



*Example:*

```nix
{
  work.services = ["caldav"];
  home.urls = ["https://dav.example.com/calendars/family/"];
}

```

*Declared by:*
 - [modules/davx5\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/davx5.nix)



## extensions\.davx5\.overrides\.\<name>\.services



What the account has to offer: calendars (` caldav `), contacts (` carddav `) or both\.



*Type:*
list of (one of “caldav”, “carddav”)



*Default:*

```nix
[
  "caldav"
  "carddav"
]
```

*Declared by:*
 - [modules/davx5\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/davx5.nix)



## extensions\.davx5\.overrides\.\<name>\.urls



DAV URLs to use instead of the ones in ` servers `\.



*Type:*
null or (list of string)



*Default:*

```nix
null
```

*Declared by:*
 - [modules/davx5\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/davx5.nix)



## extensions\.davx5\.passwordCommand



Command that prints an account’s app password on its first line, given the
account name\. It runs on the controller, which must be able to find it\.



*Type:*
function that evaluates to a(n) list of string



*Default:*

```nix
name: cfg.accounts.${name}.passwordCommand
```



*Example:*

```nix
name: ["pass" "email/${name}"]
```

*Declared by:*
 - [modules/davx5\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/davx5.nix)



## extensions\.davx5\.preselect



Collections DAVx5 starts syncing when it first sees them: the account’s own,
all of them, or none\. Ones already seen keep the choice made in the app\. Where
the URL is a calendar itself, as with Zoho, tick it once in DAVx5\.



*Type:*
one of “none”, “personal”, “all”



*Default:*

```nix
"personal"
```

*Declared by:*
 - [modules/davx5\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/davx5.nix)



## extensions\.davx5\.servers



DAV base URLs by IMAP host\. ` %u ` stands for the user name, and ` %i ` for an
account ID that is looked up under the user name on every run\. DAVx5 looks for
calendars and contacts from the first URL\. Each later one is used only for
what the earlier ones lack, and becomes a DAVx5 account of its own\.



*Type:*
attribute set of list of string



*Default:*

```nix
{
  "imap.gmail.com" = [
    "https://www.google.com/calendar/dav/%u/user"
    "https://www.googleapis.com/carddav/v1/principals/%u"
  ];
  "imap.mail.me.com" = [
    "https://icloud.com/"
  ];
  "imap.zoho.com" = [
    "https://calendar.zoho.com/caldav/%i/events/"
    "https://contacts.zoho.com/"
  ];
  "imap.zoho.eu" = [
    "https://calendar.zoho.eu/caldav/%i/events/"
    "https://contacts.zoho.eu/"
  ];
  "imap.zoho.in" = [
    "https://calendar.zoho.in/caldav/%i/events/"
    "https://contacts.zoho.in/"
  ];
}
```



*Example:*

```nix
{
  "imap.example.com" = [
    "https://dav.example.com/%u/"
  ];
}
```

*Declared by:*
 - [modules/davx5\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/davx5.nix)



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



## extensions\.lightningdsp\.enable



Whether to enable declarative LightningDSP / JamesDSP settings and presets\.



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
 - [modules/lightningdsp\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/lightningdsp.nix)



## extensions\.lightningdsp\.package



LightningDSP (or RootlessJamesDSP) Android package name\.



*Type:*
string



*Default:*

```nix
"com.lightning.dsp"
```

*Declared by:*
 - [modules/lightningdsp\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/lightningdsp.nix)



## extensions\.lightningdsp\.activePreset



Optional preset name from ` presets ` to apply to active ` shared_prefs/dsp_*.xml ` stores\.



*Type:*
null or string



*Default:*

```nix
null
```



*Example:*

```nix
"Voice"
```

*Declared by:*
 - [modules/lightningdsp\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/lightningdsp.nix)



## extensions\.lightningdsp\.dsp



Explicit ` dsp_* ` SharedPreferences stores merged on top of ` activePreset ` into ` shared_prefs/<store>.xml `\.



*Type:*
attribute set of attribute set of anything



*Default:*

```nix
{ }
```

*Declared by:*
 - [modules/lightningdsp\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/lightningdsp.nix)



## extensions\.lightningdsp\.identity



getprop values the connected device must report\.



*Type:*
attribute set of string



*Default:*

```nix
config.extensions.identity
```

*Declared by:*
 - [modules/lightningdsp\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/lightningdsp.nix)



## extensions\.lightningdsp\.presets



Named presets written as deterministic ` <name>.tar ` archives under ` /storage/emulated/0/Android/data/<package>/files/Presets/ `\.



*Type:*
attribute set of attribute set of attribute set of anything



*Default:*

```nix
{ }
```



*Example:*

```nix
{
  Voice = {
    dsp_equalizer = {
      eq_enable = true;
      eq_filter_type = "0";
      eq_interpolation = "0";
    };
    dsp_output_control = {
      limiter_release = 47.01352;
      limiter_threshold = -0.1;
      output_postgain = 15.0;
    };
  };
}
```

*Declared by:*
 - [modules/lightningdsp\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/lightningdsp.nix)



## extensions\.lightningdsp\.prunePresets



Delete undeclared ` .tar ` files from the app’s ` Presets/ ` directory\.



*Type:*
boolean



*Default:*

```nix
false
```

*Declared by:*
 - [modules/lightningdsp\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/lightningdsp.nix)



## extensions\.lightningdsp\.settings



SharedPreferences keys merged into ` shared_prefs/application.xml `\.



*Type:*
attribute set of anything



*Default:*

```nix
{ }
```



*Example:*

```nix
{
  appearance_app_theme = "MONET";
  appearance_pure_black = true;
}
```

*Declared by:*
 - [modules/lightningdsp\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/lightningdsp.nix)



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



## extensions\.ntfy\.enable



Whether to enable declarative ntfy settings and topic subscriptions\.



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
 - [modules/ntfy\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/ntfy.nix)



## extensions\.ntfy\.package



ntfy Android package name\.



*Type:*
string



*Default:*

```nix
"io.heckel.ntfy"
```

*Declared by:*
 - [modules/ntfy\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/ntfy.nix)



## extensions\.ntfy\.defaultBaseUrl



Default ntfy server base URL for declared subscriptions\.



*Type:*
string



*Default:*

```nix
"https://ntfy.sh"
```

*Declared by:*
 - [modules/ntfy\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/ntfy.nix)



## extensions\.ntfy\.identity



getprop values the connected device must report\.



*Type:*
attribute set of string



*Default:*

```nix
config.extensions.identity
```

*Declared by:*
 - [modules/ntfy\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/ntfy.nix)



## extensions\.ntfy\.settings



SharedPreferences keys merged into ` io.heckel.ntfy_preferences.xml `\.



*Type:*
attribute set of anything



*Default:*

```nix
{ }
```



*Example:*

```nix
{
  AutoDelete = "2592000";
  AutoDownload = "1048576";
  BroadcastEnabled = true;
  ConnectionProtocol = "ws";
  DarkMode = "2";
  InsistentMaxPriority = false;
  MinPriority = "1";
  UnifiedPushEnabled = true;
}
```

*Declared by:*
 - [modules/ntfy\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/ntfy.nix)



## extensions\.ntfy\.subscriptions



Topic subscriptions upserted into ` databases/AppDatabase ` (` Subscription ` table)\.



*Type:*
list of (submodule)



*Default:*

```nix
[ ]
```

*Declared by:*
 - [modules/ntfy\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/ntfy.nix)



## extensions\.ntfy\.subscriptions\.\*\.autoDelete



Per-topic auto-delete seconds (-1 = use global default, 0 = never)\.



*Type:*
signed integer



*Default:*

```nix
-1
```

*Declared by:*
 - [modules/ntfy\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/ntfy.nix)



## extensions\.ntfy\.subscriptions\.\*\.baseUrl



ntfy server base URL (without trailing slash)\.



*Type:*
string



*Default:*

```nix
config.extensions.ntfy.defaultBaseUrl
```

*Declared by:*
 - [modules/ntfy\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/ntfy.nix)



## extensions\.ntfy\.subscriptions\.\*\.dedicatedChannels



Create dedicated Android notification channels for this topic\.



*Type:*
boolean



*Default:*

```nix
false
```

*Declared by:*
 - [modules/ntfy\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/ntfy.nix)



## extensions\.ntfy\.subscriptions\.\*\.displayName



Optional custom display name in ntfy\.



*Type:*
null or string



*Default:*

```nix
null
```

*Declared by:*
 - [modules/ntfy\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/ntfy.nix)



## extensions\.ntfy\.subscriptions\.\*\.insistent



Per-topic insistent max-priority override (-1 = use global default, 0 = off, 1 = on)\.



*Type:*
signed integer



*Default:*

```nix
-1
```

*Declared by:*
 - [modules/ntfy\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/ntfy.nix)



## extensions\.ntfy\.subscriptions\.\*\.instant



Keep an instant-delivery connection open (recommended on F-Droid builds without FCM)\.



*Type:*
boolean



*Default:*

```nix
true
```

*Declared by:*
 - [modules/ntfy\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/ntfy.nix)



## extensions\.ntfy\.subscriptions\.\*\.minPriority



Per-topic minimum priority override (0 = use global default, 1…5 = explicit priority)\.



*Type:*
signed integer



*Default:*

```nix
0
```

*Declared by:*
 - [modules/ntfy\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/ntfy.nix)



## extensions\.ntfy\.subscriptions\.\*\.topic



Topic name on ` baseUrl `\.



*Type:*
string



*Example:*

```nix
"homelab-alerts"
```

*Declared by:*
 - [modules/ntfy\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/ntfy.nix)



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



## extensions\.sounds\.appNotificationSounds



Per-app notification channel sounds, reconciled by ` <prefix>-app-sounds `
(independent of ` ringtone `/` notification ` so it does not require private
FLACs in the store)\. Installs a KernelSU/Magisk ` post-fs-data.d ` script
that updates ` /data/system/notification_policy.xml ` before ` system_server `
boots\.



*Type:*
attribute set of (submodule)



*Default:*

```nix
{ }
```

*Declared by:*
 - [modules/sounds\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/sounds.nix)



## extensions\.sounds\.appNotificationSounds\.\<name>\.packages



Android package names whose audible notification channels use this sound\.



*Type:*
list of string



*Default:*

```nix
[ ]
```

*Declared by:*
 - [modules/sounds\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/sounds.nix)



## extensions\.sounds\.appNotificationSounds\.\<name>\.duration



Clip length in seconds when ` start ` is set\.



*Type:*
floating point number



*Default:*

```nix
3.0
```

*Declared by:*
 - [modules/sounds\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/sounds.nix)



## extensions\.sounds\.appNotificationSounds\.\<name>\.fadeOut



Fade-out length in seconds when ` start ` is set\.



*Type:*
floating point number



*Default:*

```nix
0.4
```

*Declared by:*
 - [modules/sounds\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/sounds.nix)



## extensions\.sounds\.appNotificationSounds\.\<name>\.minImportance



Minimum Android NotificationChannel importance to patch (default 3 = DEFAULT/audible)\.



*Type:*
integer between 1 and 5 (both inclusive)



*Default:*

```nix
3
```

*Declared by:*
 - [modules/sounds\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/sounds.nix)



## extensions\.sounds\.appNotificationSounds\.\<name>\.name



Basename in ` /storage/emulated/0/Notifications/<name>.flac `\.



*Type:*
string

*Declared by:*
 - [modules/sounds\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/sounds.nix)



## extensions\.sounds\.appNotificationSounds\.\<name>\.source



Audio file for these apps’ notification channels\.



*Type:*
package

*Declared by:*
 - [modules/sounds\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/sounds.nix)



## extensions\.sounds\.appNotificationSounds\.\<name>\.start



Optional trim start in seconds; null copies the source as-is (or converts to FLAC)\.



*Type:*
null or floating point number



*Default:*

```nix
null
```

*Declared by:*
 - [modules/sounds\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/sounds.nix)



## extensions\.sounds\.identity



getprop values the connected device must report for ` <prefix>-app-sounds `\.



*Type:*
attribute set of string



*Default:*

```nix
config.extensions.identity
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



## extensions\.termux-launcher\.enable



Whether to enable declarative Termux Launcher settings\.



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
 - [modules/termux-launcher\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/termux-launcher.nix)



## extensions\.termux-launcher\.package



Termux Launcher Android package name\.



*Type:*
string



*Default:*

```nix
"com.termux.launcher.nix"
```

*Declared by:*
 - [modules/termux-launcher\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/termux-launcher.nix)



## extensions\.termux-launcher\.activity



Launcher activity restarted after applying settings\.



*Type:*
string



*Default:*

```nix
"com.termux.app.TermuxActivity"
```

*Declared by:*
 - [modules/termux-launcher\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/termux-launcher.nix)



## extensions\.termux-launcher\.dock



Apps that must be on the dock, written as in ` folders.<name>.apps `\. Missing ones are
added at the end; the order and the rest of the dock stay as set on the phone\.



*Type:*
list of string



*Default:*

```nix
[ ]
```



*Example:*

```nix
[
  "com.termux.launcher.nix"
  "launcher:entry/terminal"
]
```

*Declared by:*
 - [modules/termux-launcher\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/termux-launcher.nix)



## extensions\.termux-launcher\.folders



Launcher folders for apps this config names, stored on the phone with the id
` nix-<name> `\. An app listed here is taken out of every other folder\. Everything
else stays as set on the phone: other folders, apps added to these ones, their
order, size and tint\. What is dropped from here stays where it is on the phone\.



*Type:*
attribute set of (submodule)



*Default:*

```nix
{ }
```



*Example:*

```nix
{
  chat = {
    apps = [
      "chat.simplex.app"
      "org.telegram.messenger.web"
    ];
    title = "Chat";
  };
}
```

*Declared by:*
 - [modules/termux-launcher\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/termux-launcher.nix)



## extensions\.termux-launcher\.folders\.\<name>\.apps



1 to 36 apps, as ` package ` (each launcher icon of that app) or
` package/activity ` (one icon)\. Packages without an icon on the phone are skipped\.
Linux apps are ` x11:linux/<desktop file id> ` or ` x11:linux/session:<id> `, and the
launcher’s own entries ` launcher:entry/display ` or ` launcher:entry/terminal `\.
The launcher only shows folders of two or more\.



*Type:*
list of string



*Default:*

```nix
[ ]
```

*Declared by:*
 - [modules/termux-launcher\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/termux-launcher.nix)



## extensions\.termux-launcher\.folders\.\<name>\.title



Name shown under the folder\.



*Type:*
string



*Default:*

```nix
"‹name›"
```

*Declared by:*
 - [modules/termux-launcher\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/termux-launcher.nix)



## extensions\.termux-launcher\.identity



getprop values the connected device must report\.



*Type:*
attribute set of string



*Default:*

```nix
config.extensions.identity
```

*Declared by:*
 - [modules/termux-launcher\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/termux-launcher.nix)



## extensions\.termux-launcher\.pinnedItems



Optional path to a JSON file reconciled against ` main.app_launcher_pinned_items_v2 `\.
This replaces every folder and dock app on the phone; use ` folders ` and ` dock ` to
own only some of them\.
Refresh from the phone with ` <prefix>-launcher --serial SERIAL dump-pinned `\.



*Type:*
null or absolute path



*Default:*

```nix
null
```

*Declared by:*
 - [modules/termux-launcher\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/termux-launcher.nix)



## extensions\.termux-launcher\.stores



SharedPreferences stores to merge (` main ` maps to ` <package>_preferences.xml `)\.
Undeclared keys are kept; ` null ` deletes a key\.



*Type:*
attribute set of attribute set of anything



*Default:*

```nix
{ }
```



*Example:*

```nix
{
  layouts = {
    home = {
      jsonMerge = {
        dock_design = "glass_tray";
        portrait = {
          "dress.status_bar" = false;
        };
      };
    };
  };
  main = {
    terminal_engine = "ghostty";
    x11_display_dpi = 312;
  };
}
```

*Declared by:*
 - [modules/termux-launcher\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/termux-launcher.nix)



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



## extensions\.thunderbird\.bwsProjectId



Bitwarden Secrets Manager project UUID holding ` <secretPrefix><alias> ` app passwords (read via controller’s wrapped ` bws `)\.



*Type:*
null or string



*Default:*

```nix
null
```

*Declared by:*
 - [modules/thunderbird\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/thunderbird.nix)



## extensions\.thunderbird\.identity



Required Android getprop values checked before pushing credentials\.



*Type:*
attribute set of string



*Default:*

```nix
config.extensions.identity
```

*Declared by:*
 - [modules/thunderbird\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/thunderbird.nix)



## extensions\.thunderbird\.passwordAliases



Map from Thunderbird account name to secret alias suffix (defaults to the account name itself)\.



*Type:*
attribute set of string



*Default:*

```nix
{ }
```



*Example:*

```nix
{
  "1mitDivG" = "mitDivG";
}
```

*Declared by:*
 - [modules/thunderbird\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/thunderbird.nix)



## extensions\.thunderbird\.passwordSecret



Optional age-encrypted ` accountName=appPassword ` fallback file for non-OAuth accounts\.



*Type:*
null or string



*Default:*

```nix
null
```

*Declared by:*
 - [modules/thunderbird\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/thunderbird.nix)



## extensions\.thunderbird\.secretPrefix



Key prefix for app-password secrets inside ` bwsProjectId `\.



*Type:*
string



*Default:*

```nix
"MAIL_"
```

*Declared by:*
 - [modules/thunderbird\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/thunderbird.nix)



## extensions\.thunderbird\.uuidNamespace



Seed for deterministic per-account UUIDs\. Note: re-importing in Thunderbird Android creates duplicates with a fresh UUID and ’ (1)’ suffix\.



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



*Example:*

```nix
{
  cucuto = {
    settings = {
      routing_enabled = true;
    };
  };
  xgesture = {
    settings = {
      service_enabled = true;
    };
  };
}
```

*Declared by:*
 - [modules/vector\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/vector.nix)



## extensions\.vector\.modules\.\<name>\.settings



Switches merged over the store’s defaults\. Keys must exist in that store\.



*Type:*
attribute set of (boolean or signed integer or floating point number or string or list of string)



*Default:*

```nix
{ }
```



*Example:*

```nix
{
  left_edge_enabled = true;
  service_enabled = true;
}
```

*Declared by:*
 - [modules/vector\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/vector.nix)



## extensions\.xgesture\.enable



Whether to enable declarative XGesture configuration (DataStore, triggers, gesture rules, dock, multitouch, physical keys)\.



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
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.package



XGesture Android package name\.



*Type:*
string



*Default:*

```nix
"com.slideindex.app"
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.datastore



AndroidX Preferences DataStore name inside ` files/datastore/ `\.



*Type:*
string



*Default:*

```nix
"slide_index_settings"
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.dock



SharedPreferences keys merged into ` dock_settings.xml `\.



*Type:*
attribute set of anything



*Default:*

```nix
{ }
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.extraStores



Additional SharedPreferences XML files (without ` .xml `) to merge inside ` shared_prefs/ `\.



*Type:*
attribute set of attribute set of anything



*Default:*

```nix
{ }
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.gestures



Edge gesture rules encoded into ` gesture_rules ` (merged by rule ID unless ` replaceRules = true `)\.



*Type:*
list of (submodule)



*Default:*

```nix
[ ]
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.gestures\.\*\.enabled



Whether this rule is enabled\.



*Type:*
boolean



*Default:*

```nix
true
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.gestures\.\*\.action



Action name (e\.g\. ` back `, ` home `, ` recents `, ` task_switcher `, ` floating_pointer `) or integer ID\.



*Type:*
string or signed integer



*Example:*

```nix
"back"
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.gestures\.\*\.body



Optional action payload string (e\.g\. package name, panel ID, component ID)\.



*Type:*
string



*Default:*

```nix
""
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.gestures\.\*\.handleId

Trigger handle ID on ` side `\.



*Type:*
string



*Default:*

```nix
"default"
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.gestures\.\*\.id



Optional explicit rule ID (defaults to ` slot-<side>-<handleId>-<triggerId> `)\.



*Type:*
null or string



*Default:*

```nix
null
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.gestures\.\*\.priority



Rule priority\.



*Type:*
signed integer



*Default:*

```nix
0
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.gestures\.\*\.side



Edge side for this gesture rule\.



*Type:*
one of “left”, “right”, “bottom”, “top”

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.gestures\.\*\.trigger



Trigger type name (e\.g\. ` short_swipe_in `, ` long_swipe_in `, ` short_single_tap `) or integer ID\.



*Type:*
string or signed integer



*Example:*

```nix
"short_swipe_in"
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.gestures\.\*\.triggerMode



Trigger dispatch mode (` default `, ` on_release `, ` continuous `, ` immediate `, or integer ID)\.



*Type:*
one of “default”, “on_release”, “continuous”, “immediate” or signed integer



*Default:*

```nix
"default"
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.identity



getprop values the connected device must report\.



*Type:*
attribute set of string



*Default:*

```nix
config.extensions.identity
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.multitouch



SharedPreferences keys merged into ` multitouch_gesture_settings.xml `\.



*Type:*
attribute set of anything



*Default:*

```nix
{ }
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.physicalKey



SharedPreferences keys merged into ` physical_key_gesture_settings.xml `\.



*Type:*
attribute set of anything



*Default:*

```nix
{ }
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.replaceRules



When true, ` gestures ` replaces the entire ` gesture_rules ` set instead of merging by rule ID\.



*Type:*
boolean



*Default:*

```nix
false
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.settings



Scalar DataStore keys merged into ` slide_index_settings.preferences_pb `\.
Mirror XMLs (` gesture_service_enabled_mirror.xml `,
` predictive_back_startup_mirror.xml `, ` shake_enabled_mirror.xml `) are
updated automatically when their corresponding keys are declared\.



*Type:*
attribute set of anything



*Default:*

```nix
{ }
```



*Example:*

```nix
{
  accessibility_keep_alive = true;
  hide_from_recents = true;
  predictive_back_enabled = true;
  privilege_mode = "root";
  service_enabled = true;
  system_gesture_takeover_bottom = true;
  system_gesture_takeover_sides = true;
  system_gesture_takeover_top = false;
}
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.bottom



Bottom-edge trigger handles (` bottom_trigger_handles `), merged by handle ID\.



*Type:*
attribute set of (submodule)



*Default:*

```nix
{ }
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.bottom\.\<name>\.enabled



Whether this trigger handle is active\.



*Type:*
null or boolean



*Default:*

```nix
null
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.bottom\.\<name>\.alignOppositeDesign



Mirror visual design with the opposite edge\.



*Type:*
null or boolean



*Default:*

```nix
null
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.bottom\.\<name>\.alignOppositeGestures



Share gesture bindings with the opposite edge handle\.



*Type:*
null or boolean



*Default:*

```nix
null
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.bottom\.\<name>\.alignOppositeSide



Mirror handle position with the opposite edge\.



*Type:*
null or boolean



*Default:*

```nix
null
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.bottom\.\<name>\.edgeWidthDp



Explicit edge trigger width in dp (null inherits side default)\.



*Type:*
null or signed integer or floating point number



*Default:*

```nix
null
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.bottom\.\<name>\.heightFraction



Length fraction along the edge (0\.0 to 1\.0)\.



*Type:*
null or signed integer or floating point number



*Default:*

```nix
null
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.bottom\.\<name>\.id



Handle ID (the built-in handle is ` default `)\.



*Type:*
string



*Default:*

```nix
<name>
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.bottom\.\<name>\.longSwipeDistanceDp



Long swipe threshold in dp (default 120\.0)\.



*Type:*
null or signed integer or floating point number



*Default:*

```nix
null
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.bottom\.\<name>\.passthrough



Enable touch passthrough on this handle\.



*Type:*
null or boolean



*Default:*

```nix
null
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.bottom\.\<name>\.shortSwipeDistanceDp



Short swipe threshold in dp (default 60\.0)\.



*Type:*
null or signed integer or floating point number



*Default:*

```nix
null
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.bottom\.\<name>\.topFraction



Top/start offset fraction along the edge (0\.0 to 1\.0)\.



*Type:*
null or signed integer or floating point number



*Default:*

```nix
null
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.left



Left-edge trigger handles (` left_trigger_handles `), merged by handle ID\.



*Type:*
attribute set of (submodule)



*Default:*

```nix
{ }
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.left\.\<name>\.enabled



Whether this trigger handle is active\.



*Type:*
null or boolean



*Default:*

```nix
null
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.left\.\<name>\.alignOppositeDesign



Mirror visual design with the opposite edge\.



*Type:*
null or boolean



*Default:*

```nix
null
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.left\.\<name>\.alignOppositeGestures



Share gesture bindings with the opposite edge handle\.



*Type:*
null or boolean



*Default:*

```nix
null
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.left\.\<name>\.alignOppositeSide



Mirror handle position with the opposite edge\.



*Type:*
null or boolean



*Default:*

```nix
null
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.left\.\<name>\.edgeWidthDp



Explicit edge trigger width in dp (null inherits side default)\.



*Type:*
null or signed integer or floating point number



*Default:*

```nix
null
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.left\.\<name>\.heightFraction



Length fraction along the edge (0\.0 to 1\.0)\.



*Type:*
null or signed integer or floating point number



*Default:*

```nix
null
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.left\.\<name>\.id



Handle ID (the built-in handle is ` default `)\.



*Type:*
string



*Default:*

```nix
<name>
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.left\.\<name>\.longSwipeDistanceDp



Long swipe threshold in dp (default 120\.0)\.



*Type:*
null or signed integer or floating point number



*Default:*

```nix
null
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.left\.\<name>\.passthrough



Enable touch passthrough on this handle\.



*Type:*
null or boolean



*Default:*

```nix
null
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.left\.\<name>\.shortSwipeDistanceDp



Short swipe threshold in dp (default 60\.0)\.



*Type:*
null or signed integer or floating point number



*Default:*

```nix
null
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.left\.\<name>\.topFraction



Top/start offset fraction along the edge (0\.0 to 1\.0)\.



*Type:*
null or signed integer or floating point number



*Default:*

```nix
null
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.right



Right-edge trigger handles (` right_trigger_handles `), merged by handle ID\.



*Type:*
attribute set of (submodule)



*Default:*

```nix
{ }
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.right\.\<name>\.enabled



Whether this trigger handle is active\.



*Type:*
null or boolean



*Default:*

```nix
null
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.right\.\<name>\.alignOppositeDesign



Mirror visual design with the opposite edge\.



*Type:*
null or boolean



*Default:*

```nix
null
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.right\.\<name>\.alignOppositeGestures



Share gesture bindings with the opposite edge handle\.



*Type:*
null or boolean



*Default:*

```nix
null
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.right\.\<name>\.alignOppositeSide



Mirror handle position with the opposite edge\.



*Type:*
null or boolean



*Default:*

```nix
null
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.right\.\<name>\.edgeWidthDp



Explicit edge trigger width in dp (null inherits side default)\.



*Type:*
null or signed integer or floating point number



*Default:*

```nix
null
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.right\.\<name>\.heightFraction



Length fraction along the edge (0\.0 to 1\.0)\.



*Type:*
null or signed integer or floating point number



*Default:*

```nix
null
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.right\.\<name>\.id



Handle ID (the built-in handle is ` default `)\.



*Type:*
string



*Default:*

```nix
<name>
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.right\.\<name>\.longSwipeDistanceDp



Long swipe threshold in dp (default 120\.0)\.



*Type:*
null or signed integer or floating point number



*Default:*

```nix
null
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.right\.\<name>\.passthrough



Enable touch passthrough on this handle\.



*Type:*
null or boolean



*Default:*

```nix
null
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.right\.\<name>\.shortSwipeDistanceDp



Short swipe threshold in dp (default 60\.0)\.



*Type:*
null or signed integer or floating point number



*Default:*

```nix
null
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.right\.\<name>\.topFraction



Top/start offset fraction along the edge (0\.0 to 1\.0)\.



*Type:*
null or signed integer or floating point number



*Default:*

```nix
null
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.top



Top-edge trigger handles (` top_trigger_handles `), merged by handle ID\.



*Type:*
attribute set of (submodule)



*Default:*

```nix
{ }
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.top\.\<name>\.enabled



Whether this trigger handle is active\.



*Type:*
null or boolean



*Default:*

```nix
null
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.top\.\<name>\.alignOppositeDesign



Mirror visual design with the opposite edge\.



*Type:*
null or boolean



*Default:*

```nix
null
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.top\.\<name>\.alignOppositeGestures



Share gesture bindings with the opposite edge handle\.



*Type:*
null or boolean



*Default:*

```nix
null
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.top\.\<name>\.alignOppositeSide



Mirror handle position with the opposite edge\.



*Type:*
null or boolean



*Default:*

```nix
null
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.top\.\<name>\.edgeWidthDp



Explicit edge trigger width in dp (null inherits side default)\.



*Type:*
null or signed integer or floating point number



*Default:*

```nix
null
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.top\.\<name>\.heightFraction



Length fraction along the edge (0\.0 to 1\.0)\.



*Type:*
null or signed integer or floating point number



*Default:*

```nix
null
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.top\.\<name>\.id



Handle ID (the built-in handle is ` default `)\.



*Type:*
string



*Default:*

```nix
<name>
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.top\.\<name>\.longSwipeDistanceDp



Long swipe threshold in dp (default 120\.0)\.



*Type:*
null or signed integer or floating point number



*Default:*

```nix
null
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.top\.\<name>\.passthrough



Enable touch passthrough on this handle\.



*Type:*
null or boolean



*Default:*

```nix
null
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.top\.\<name>\.shortSwipeDistanceDp



Short swipe threshold in dp (default 60\.0)\.



*Type:*
null or signed integer or floating point number



*Default:*

```nix
null
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)



## extensions\.xgesture\.triggers\.top\.\<name>\.topFraction



Top/start offset fraction along the edge (0\.0 to 1\.0)\.



*Type:*
null or signed integer or floating point number



*Default:*

```nix
null
```

*Declared by:*
 - [modules/xgesture\.nix](https://github.com/DivitMittal/nix-android-extensions/blob/main/modules/xgesture.nix)


