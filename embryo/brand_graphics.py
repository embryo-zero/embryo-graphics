#!/usr/bin/env python3
"""Embryo Graphics visible name (2026-11-27). Changes only what people see; Graphite's credit and copyright lines stay.
usage: brand_graphics.py <graphite source dir>"""
import os, sys
G = sys.argv[1]
EDITS = {
 "frontend/index.html": [("<title>Graphite</title>", "<title>Embryo Graphics</title>")],
 "editor/src/messages/menu_bar/menu_bar_message_handler.rs": [
   ('"About Graphite…"', '"About Embryo Graphics…"'), ('"About Graphite"', '"About Embryo Graphics"'),
   ('TextButton::new("Graphite")', 'TextButton::new("Embryo Graphics")'),
   ('url: "https://graphite.art".into() }', 'url: "https://embryo-zero.com".into() }'),
   ('"Hide Graphite"', '"Hide Embryo Graphics"')],
 "editor/src/messages/dialog/simple_dialogs/about_graphite_dialog.rs": [
   ('const TITLE: &\'static str = "About Graphite";', 'const TITLE: &\'static str = "About Embryo Graphics";'),
   ('("GraphiteLogo", "Website", "https://graphite.art")', '("GraphiteLogo", "Based on Graphite", "https://graphite.art")')],
 "frontend/src/utility-functions/service-worker.ts": [('register("/service-worker.js", { scope: "/" })', 'register("./service-worker.js", { scope: "./" })')],
 "editor/src/messages/dialog/simple_dialogs/licenses_dialog.rs": [
   ('"Graphite is free, open source software"', '"Embryo Graphics (based on Graphite) is free, open source software"'),
   ('"Branding License"', '"Icons: Material Design, Apache-2.0"')],
}
for rel, pairs in EDITS.items():
    p = os.path.join(G, rel); s = open(p).read(); n = 0
    for a, b in pairs:
        if a in s: s = s.replace(a, b); n += 1
    open(p, "w").write(s); print(rel, f"{n}/{len(pairs)}")
