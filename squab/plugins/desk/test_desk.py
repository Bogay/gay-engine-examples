#!/usr/bin/env python3
"""python3 squab/plugins/desk/test_desk.py: what desk.py makes of the compositors' answers."""
import unittest

import desk


def client(name, space, **more):
    return {"address": name, "mapped": True, "hidden": False, "at": [0, 40], "size": [500, 400], "workspace": {"name": space}, "fullscreen": 0, "focusHistoryID": 3, **more}


class Hyprland(unittest.TestCase):
    MONITORS = [{"name": "DP-1", "activeWorkspace": {"id": 1, "name": "1"}, "specialWorkspace": {"id": 0, "name": ""}}]

    def ids(self, *clients, monitors=MONITORS):
        return [w["id"] for w in desk.hypr_windows(monitors, list(clients))]

    def test_only_what_is_shown(self):
        self.assertEqual(self.ids(client("a", "1"), client("b", "2"), client("c", "1", hidden=True), client("d", "2", pinned=True)), ["a", "d"])

    def test_front_first(self):
        m = [{**self.MONITORS[0], "specialWorkspace": {"name": "special:term"}}]
        got = self.ids(client("tiled", "1", focusHistoryID=0), client("old", "1", floating=True), client("new", "1", floating=True, focusHistoryID=1), client("sp", "special:term"), monitors=m)
        self.assertEqual(got, ["sp", "new", "old", "tiled"])

    def test_a_fullscreen_window_covers_its_workspace(self):
        got = desk.hypr_windows(self.MONITORS, [client("a", "1"), client("b", "1", fullscreen=2, focusHistoryID=0)])
        self.assertEqual(got, [{"id": "b", "x": 0, "y": 40, "w": 500, "h": 400, "focus": True, "full": True}])


class Sway(unittest.TestCase):
    def test_title_bars_and_floating_windows(self):
        def con(i, **more):
            return {"id": i, "pid": 9, "visible": True, "rect": {"x": 0, "y": 20, "width": 300, "height": 200}, "deco_rect": {"height": 20}, **more}

        tree = {"nodes": [{"nodes": [con(1), con(2, visible=False)], "floating_nodes": [con(3, focused=True)]}]}
        got = desk.sway_windows(tree)
        self.assertEqual([(w["id"], w["y"], w["h"], w["focus"]) for w in got], [("3", 0, 220, True), ("1", 0, 220, False)])


if __name__ == "__main__":
    unittest.main()
