"""Device-free tests for the Termux Launcher reconciler."""

import json
import unittest
import xml.etree.ElementTree as ET

import termux_launcher as tl

XML = b"""<?xml version='1.0' encoding='utf-8' standalone='yes' ?>
<map>
    <int name="look.depth" value="18" />
    <long name="stamp" value="99" />
    <boolean name="fullscreen" value="false" />
    <string name="tint">a &amp; &quot;b&quot;</string>
    <set name="tags"><string>y</string><string>x</string></set>
    <string name="home">{"version":1,"dock_design":"glass_tray","portrait":{"dress.status_bar":false,"widget_columns":6}}</string>
    <string name="app_launcher_az_usage_stats_v1">{}</string>
    <int name="place.migrated" value="17" />
    <long name="wallpaper_motion_applied_at" value="1797764554419" />
    <float name="layout.portrait.keyboard_float_x" value="0.0" />
</map>
"""


class TermuxLauncherTests(unittest.TestCase):
    def test_plan_store_preserves_types_and_untouched_keys(self):
        root = ET.fromstring(XML)
        drift, merged = tl.plan_store(root, {"look.depth": 20, "stamp": 5, "fullscreen": False})
        self.assertEqual(len(drift), 2)
        self.assertEqual(merged.find("./int[@name='look.depth']").get("value"), "20")
        self.assertEqual(merged.find("./long[@name='stamp']").get("value"), "5")
        self.assertIsNotNone(merged.find("./string[@name='app_launcher_az_usage_stats_v1']"))

    def test_plan_store_noop_set_order_and_remove(self):
        root = ET.fromstring(XML)
        drift, _ = tl.plan_store(root, {"tint": 'a & "b"', "tags": ["x", "y"]})
        self.assertEqual(drift, [])
        drift, merged = tl.plan_store(root, {"tint": None, "missing": None})
        self.assertEqual(len(drift), 1)
        self.assertIsNone(merged.find("./*[@name='tint']"))

    def test_json_merge_preserves_phone_fields(self):
        root = ET.fromstring(XML)
        drift, merged = tl.plan_store(
            root,
            {"home": {"jsonMerge": {"dock_design": "glass_tray", "portrait": {"dress.status_bar": False}}}},
        )
        self.assertEqual(drift, [])
        drift, merged = tl.plan_store(
            root,
            {"home": {"jsonMerge": {"portrait": {"dress.status_bar": True}}}},
        )
        self.assertEqual(len(drift), 1)
        obj = json.loads(merged.find("./string[@name='home']").text)
        self.assertTrue(obj["portrait"]["dress.status_bar"])
        self.assertEqual(obj["portrait"]["widget_columns"], 6)

    def test_pinned_items_semantic_diff(self):
        current = {
            "schemaVersion": 5,
            "items": [{"type": "app", "packageName": "a"}],
            "folders": [{"id": "11111111-0000", "apps": [{"packageName": "p1", "activityName": "a1"}]}],
        }
        desired = {
            "schemaVersion": 5,
            "items": [{"type": "app", "packageName": "a"}],
            "folders": [
                {
                    "id": "11111111-0000",
                    "apps": [
                        {"packageName": "p1", "activityName": "a1"},
                        {"packageName": "p2", "activityName": "a2"},
                    ],
                }
            ],
        }
        root = ET.Element("map")
        node = ET.SubElement(root, "string", {"name": tl.PINNED_KEY})
        node.text = json.dumps(current)
        drift, _ = tl.plan_store(root, {tl.PINNED_KEY: {"json": desired}})
        self.assertEqual(drift, ["app_launcher_pinned_items_v2.folder[11111111]: +p2"])

    def test_dump_skips_volatile_and_pinned_by_default(self):
        root = ET.fromstring(XML)
        pinned = ET.SubElement(root, "string", {"name": tl.PINNED_KEY})
        pinned.text = "{}"
        out = tl.dump_stores({"main": root})
        self.assertIn('"look.depth" = 18;', out)
        self.assertIn('stamp = { type = "long"; value = 99; };', out)
        self.assertNotIn("usage_stats", out)
        self.assertNotIn("place.migrated", out)
        self.assertNotIn("wallpaper_motion_applied_at", out)
        self.assertNotIn("keyboard_float_x", out)
        self.assertNotIn(tl.PINNED_KEY, out)
        self.assertIn(tl.PINNED_KEY, tl.dump_stores({"main": root}, include_pinned=True))

    def test_check_manifest_rejects_duplicate_pinned(self):
        with self.assertRaises(ValueError):
            tl.check_manifest(
                {
                    "package": "com.termux.launcher.nix",
                    "activity": "com.termux.app.TermuxActivity",
                    "stores": {"main": {tl.PINNED_KEY: "{}"}},
                    "pinnedItems": {"schemaVersion": 5, "items": [], "folders": []},
                    "folders": {},
                    "dock": [],
                }
            )


def app(name, **extra):
    return {"packageName": f"org.{name}", "activityName": f"org.{name}.Main", **extra}


def folder(fid, *apps, **extra):
    return {"id": fid, "title": "Folder", **tl.FOLDER_LOOK, **extra, "apps": list(apps)}


def ref(fid):
    return {"type": "folderRef", "folderId": fid}


def pinned(items=(), folders=()):
    return {"schemaVersion": 5, "items": list(items), "folders": list(folders), "appIconOverrides": [{"x": 1}]}


ICONS = {f"org.{name}": [f"org.{name}.Main"] for name in "abcdefgh"}
CHAT = {"chat": {"title": "Chat", "apps": ["org.a", "org.b"]}}


def merge(current, folders=CHAT, dock=(), icons=ICONS):
    return tl.merge_pinned(current, {"folders": folders, "dock": list(dock)}, icons)


class OwnedFolderTests(unittest.TestCase):
    def test_creates_owned_folder_and_keeps_the_rest(self):
        mine = folder("uuid-1", app("c"), app("d"), title="Mine", drawerAnchor="", tintColor=7)
        dock = [{"type": "app", **app("e")}, ref("uuid-1")]
        merged = merge(pinned(dock, [mine]))
        self.assertEqual(merged["items"], dock)
        self.assertEqual(merged["folders"][0], mine)
        self.assertEqual(merged["folders"][1], folder("nix-chat", app("a"), app("b"), title="Chat"))
        self.assertEqual(merged["appIconOverrides"], [{"x": 1}])
        self.assertEqual(merge(merged), merged)

    def test_declared_app_leaves_other_folders_with_its_icon(self):
        icon = app("a", iconOverride={"drawableName": "i"})
        merged = merge(pinned(folders=[folder("uuid-1", icon, app("c"), app("d"))]))
        self.assertEqual(merged["folders"][0]["apps"], [app("c"), app("d")])
        self.assertEqual(merged["folders"][1]["apps"], [icon, app("b")])

    def test_other_folder_left_with_one_app_dissolves(self):
        folders = [folder("uuid-1", app("a"), app("c")), folder("uuid-2", app("a"), app("b"))]
        merged = merge(pinned([ref("uuid-2"), ref("uuid-1"), {"type": "app", **app("e")}], folders))
        self.assertEqual([f["id"] for f in merged["folders"]], ["nix-chat"])
        self.assertEqual(merged["items"], [{"type": "app", **app("c")}, {"type": "app", **app("e")}])

    def test_owned_folder_keeps_added_apps_order_look_and_place(self):
        owned = folder("nix-chat", app("b"), app("h"), title="Old", rows=4, drawerAnchor="")
        other = folder("uuid-1", app("c"), app("d"))
        merged = merge(pinned([ref("nix-chat")], [owned, other]))
        self.assertEqual(
            merged["folders"], [{**owned, "title": "Chat", "apps": [app("b"), app("h"), app("a")]}, other]
        )
        self.assertEqual(merged["items"], [ref("nix-chat")])
        self.assertEqual(merge(merged), merged)

    def test_app_moves_between_owned_folders_and_added_ones_stay(self):
        both = {**CHAT, "more": {"title": "More", "apps": ["org.c", "org.d"]}}
        current = merge(pinned(), folders=both)
        current["folders"][1]["apps"].append(app("h"))
        swapped = {
            "chat": {"title": "Chat", "apps": ["org.a", "org.b", "org.c"]},
            "more": {"title": "More", "apps": ["org.d"]},
        }
        merged = merge(current, folders=swapped)
        self.assertEqual([f["apps"] for f in merged["folders"]], [[app("a"), app("b"), app("c")], [app("d"), app("h")]])

    def test_dropped_folder_stays_but_gives_up_declared_apps(self):
        current = pinned(folders=[folder("nix-old", app("c"), app("d"), app("a"))])
        self.assertEqual(merge(current, folders={}), current)
        self.assertEqual(merge(current)["folders"][0]["apps"], [app("c"), app("d")])
        merged = pinned([ref("nix-old")], [folder("nix-old", app("a"), app("b"))])
        self.assertEqual([f["id"] for f in merge(merged)["folders"]], ["nix-chat"])
        self.assertEqual(merge(merged)["items"], [])

    def test_single_app_joins_a_folder_but_makes_none(self):
        one = {"gov": {"title": "Gov", "apps": ["org.a"]}}
        loose = pinned(folders=[folder("uuid-1", app("a"), app("c"))])
        self.assertEqual(merge(loose, folders=one), loose)
        merged = merge(pinned(folders=[folder("nix-gov", app("c"))]), folders=one)
        self.assertEqual(merged["folders"][0]["apps"], [app("c"), app("a")])

    def test_folder_over_the_limit_is_refused(self):
        full = folder("nix-chat", *(app(f"x{n}") for n in range(tl.FOLDER_MAX - 1)))
        with self.assertRaises(ValueError):
            merge(pinned(folders=[full]))

    def test_other_profile_copy_is_another_app(self):
        clone = app("a", userId=999, userSerialNumber=999, clonedProfile=True)
        mine = folder("uuid-1", clone, app("c"))
        self.assertEqual(merge(pinned(folders=[mine]))["folders"][0], mine)

    def test_apps_without_icon_are_skipped(self):
        icons = {"org.a": ["org.a.Main", "org.a.Second"]}
        merged = merge(pinned(), icons=icons)
        self.assertEqual([a["activityName"] for a in merged["folders"][0]["apps"]], icons["org.a"])
        icons = {"org.a": ["org.a.Main"]}
        self.assertEqual(merge(pinned(), icons=icons)["folders"], [])
        notes = tl.skipped({"folders": CHAT, "dock": []}, icons)
        self.assertEqual(notes, ["org.b has no launcher icon"])

    def test_dock_only_adds_missing_apps(self):
        terminal = "launcher:entry/terminal"
        current = pinned([{"type": "app", **app("c")}, {"type": "app", **app("a")}])
        merged = merge(current, folders={}, dock=["org.a", terminal, "org.zz"])
        self.assertEqual(merged["items"][:2], current["items"])
        self.assertEqual(
            merged["items"][2:], [{"type": "app", "packageName": "launcher:entry", "activityName": "terminal"}]
        )

    def test_unknown_or_broken_list_is_refused(self):
        with self.assertRaises(ValueError):
            merge({**pinned(), "schemaVersion": 6})
        root = ET.Element("map")
        ET.SubElement(root, "string", {"name": tl.PINNED_KEY}).text = "{broken"
        stores = tl._effective_stores({"stores": {}, "pinnedItems": None, "folders": CHAT, "dock": []}, ICONS)
        with self.assertRaises(ValueError):
            tl.plan_store(root, stores["main"])

    def test_plan_from_unset_list_then_no_drift(self):
        stores = tl._effective_stores({"stores": {}, "pinnedItems": None, "folders": CHAT, "dock": []}, ICONS)
        drift, merged = tl.plan_store(ET.Element("map"), stores["main"])
        self.assertIn(f"{tl.PINNED_KEY}.folder[nix-chat]: new", drift)
        self.assertEqual(tl.plan_store(merged, stores["main"])[0], [])

    def test_parse_launchable(self):
        out = "org.a/.Main\norg.a/org.other.Alias\norg.b/org.b.Main\n"
        self.assertEqual(
            tl.parse_launchable(out), {"org.a": ["org.a.Main", "org.other.Alias"], "org.b": ["org.b.Main"]}
        )
        with self.assertRaises(RuntimeError):
            tl.parse_launchable("No activities found")

    def test_linux_and_launcher_entries(self):
        apps = [
            "x11:linux/org.neovim.nvim",
            "x11:linux/session:openbox",
            "x11:linux/distro:my-debian:firefox-esr",
            "x11:linux/distro:my-debian:session:xfce",
            "launcher:entry/display",
        ]
        folders = {"linux": {"title": "Linux", "apps": apps}}
        tl.check_manifest(
            {"package": "org.x", "activity": "A", "stores": {}, "pinnedItems": None, "folders": folders, "dock": []}
        )
        merged = merge(pinned(), folders)
        self.assertEqual([f"{a['packageName']}/{a['activityName']}" for a in merged["folders"][0]["apps"]], apps)
        self.assertEqual(merge(merged, folders), merged)

    def test_check_manifest_rejects_bad_folders(self):
        base = {"package": "org.x", "activity": "A", "stores": {}, "pinnedItems": None, "folders": {}, "dock": []}
        tl.check_manifest({**base, "folders": CHAT, "dock": ["launcher:entry/terminal"]})
        for bad in (
            {"folders": {"none": {"title": "None", "apps": []}}},
            {"folders": {**CHAT, "more": {"title": "More", "apps": ["org.b/org.b.Main", "org.c"]}}},
            {"folders": {"x": {"title": "X", "apps": ["org.a", "not a package"]}}},
            {"folders": {"x": {"title": "X", "apps": ["x11:linux/session:open box"]}}},
            {"folders": {"x": {"title": "X", "apps": ["org.a/b/c"]}}},
            {"folders": CHAT, "pinnedItems": pinned()},
        ):
            with self.subTest(bad), self.assertRaises(ValueError):
                tl.check_manifest({**base, **bad})


if __name__ == "__main__":
    unittest.main()
