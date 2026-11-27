#!/usr/bin/env python3
"""Embryo Graphics (our Graphite fork) branding set, 2026-11-27.

Graphite's own icons/logos are under the separate "Graphite Branding License", which forbids using them in forks
(forks "must substitute these assets"). So we never download them. This script writes a replacement `branding/` folder:
- every icon path the editor imports gets a Material Design icon (Google, Apache-2.0, npm @material-design-icons/svg 0.14.15),
  picked by name (synonym table + word match), with a plain fallback shape when nothing matches;
- the logotype is our own "Embryo Graphics" wordmark; favicons are made from the Embryo-Zero app icon.
usage: make_graphics_branding.py <graphite source dir> <material icons package dir> <embryo icon png>
"""
import json, os, re, sys
from PIL import Image

SRC, MDI, LOGO = sys.argv[1:4]
OUT = os.path.join(SRC, "branding")
FILLED = os.path.join(MDI, "filled")
NAMES = {f[:-4] for f in os.listdir(FILLED) if f.endswith(".svg")}

SYN = {  # Graphite word(s) -> Material icon name
    "add": "add", "checkmark": "check", "close-x": "close", "close": "close", "delay": "schedule", "clipped": "content_cut",
    "dropdown-arrow": "arrow_drop_down", "failure": "error", "success": "check_circle", "warning": "warning", "info": "info",
    "fullscreen-enter": "fullscreen", "fullscreen-exit": "fullscreen_exit", "dot": "fiber_manual_record", "dot-thick": "circle",
    "edit": "edit", "empty": "check_box_outline_blank", "eyedropper": "colorize", "gradient": "gradient", "pen": "edit",
    "path": "timeline", "ellipse": "circle", "rectangle": "crop_square", "polygon": "pentagon", "line": "horizontal_rule",
    "text": "title", "spline": "gesture", "fill": "format_color_fill", "brush": "brush", "freehand": "draw", "select": "near_me",
    "navigate": "pan_tool", "artboard": "dashboard", "zoom": "zoom_in", "undo": "undo", "redo": "redo", "layer": "layers",
    "layers": "layers", "folder": "folder", "file": "description", "save": "save", "copy": "content_copy", "paste": "content_paste",
    "trash": "delete", "visible": "visibility", "hidden": "visibility_off", "lock": "lock", "unlock": "lock_open",
    "unlocked": "lock_open", "locked": "lock", "flip": "flip", "mouse": "mouse", "keyboard": "keyboard", "blur": "blur_on",
    "noise": "grain", "transform": "transform", "merge": "merge", "boolean": "join_inner", "union": "join_full",
    "subtract": "join_left", "intersect": "join_inner", "difference": "join_right", "image": "image", "raster": "image",
    "color": "palette", "colors": "palette", "brightness": "brightness_6", "contrast": "contrast", "hue": "palette",
    "saturation": "invert_colors", "invert": "invert_colors", "threshold": "tonality", "levels": "tune", "curves": "show_chart",
    "math": "calculate", "add-node": "add", "multiply": "close", "divide": "percent", "modulo": "percent", "power": "superscript",
    "sqrt": "functions", "log": "functions", "sine": "waves", "cosine": "waves", "tangent": "show_chart", "random": "casino",
    "max": "vertical_align_top", "maximum": "vertical_align_top", "min": "vertical_align_bottom", "minimum": "vertical_align_bottom",
    "round": "rounded_corner", "floor": "vertical_align_bottom", "ceiling": "vertical_align_top", "abs": "functions",
    "bool": "toggle_on", "integer": "pin", "number": "pin", "string": "text_fields", "graphic": "category", "vector": "polyline",
    "arrow": "arrow_forward", "memoize": "memory", "median": "filter", "filter": "filter_alt", "repeat": "repeat",
    "mirror": "flip", "scatter": "scatter_plot", "grid": "grid_on", "circle": "circle", "star": "star", "spiral": "cyclone",
    "offset": "open_with", "bevel": "rounded_corner", "stroke": "border_style", "solidify": "format_paint", "morph": "animation",
    "sample": "colorize", "point": "fiber_manual_record", "points": "scatter_plot", "bounding": "crop_free", "box": "crop_free",
    "instance": "content_copy", "index": "format_list_numbered", "count": "tag", "length": "straighten", "area": "square_foot",
    "centroid": "center_focus_strong", "position": "place", "rotate": "rotate_right", "rotation": "rotate_right", "scale": "open_in_full",
    "translate": "open_with", "skew": "transform", "matrix": "grid_view", "time": "schedule", "animation": "animation",
    "frame": "crop_free", "monitor": "monitor", "output": "output", "input": "input", "reference": "link", "identity": "fingerprint",
    "passthrough": "trending_flat", "switch": "alt_route", "compare": "compare_arrows", "equals": "drag_handle", "logic": "account_tree",
    "and": "join_inner", "or": "join_full", "not": "block", "xor": "join_left", "split": "call_split", "join": "call_merge",
    "channel": "tune", "mask": "masks", "opacity": "opacity", "blend": "blender", "shadow": "shadow", "glow": "flare",
    "sharpen": "details", "posterize": "gradient", "dither": "grain", "pixel": "grid_4x4", "crop": "crop", "resize": "photo_size_select_large",
    "align": "format_align_center", "left": "format_align_left", "right": "format_align_right", "center": "format_align_center",
    "justify": "format_align_justify", "top": "vertical_align_top", "bottom": "vertical_align_bottom", "middle": "vertical_align_center",
    "distribute": "horizontal_distribute", "snapping": "grid_goldenratio", "snap": "grid_goldenratio", "overlays": "layers",
    "help": "help", "settings": "settings", "menu": "menu", "search": "search", "home": "home", "new": "note_add", "open": "folder_open",
    "import": "file_download", "export": "file_upload", "download": "download", "upload": "upload", "link": "link", "unlink": "link_off",
    "pin": "push_pin", "unpin": "push_pin", "expand": "expand_more", "collapse": "expand_less", "reset": "restart_alt",
    "refresh": "refresh", "play": "play_arrow", "pause": "pause", "stop": "stop", "record": "fiber_manual_record", "node": "hub",
    "graph": "account_tree", "group": "workspaces", "ungroup": "workspaces_outline", "clip": "content_cut", "spacer": "space_bar",
    "tool": "build", "tools": "build", "view": "visibility", "heart": "favorite", "github": "code", "volunteer": "volunteer_activism",
    "license": "gavel", "checkbox-checked": "check_box", "checkbox-unchecked": "check_box_outline_blank", "checked": "check_box",
    "unchecked": "check_box_outline_blank", "exponent": "superscript", "absolute": "functions", "regex": "manage_search",
    "sign": "exposure", "reverse": "swap_horiz", "find": "search", "replace": "find_replace", "length": "straighten", "credits": "groups", "about": "info", "keyboard-shortcut": "keyboard", "close-x-12px": "close",
}
FALLBACK = {"12x12": "fiber_manual_record", "16x16-nodes": "hub", "16x16": "widgets", "24x24": "build"}


def pick(stem):
    s = re.sub(r"^(node|tool)-|-(tool|node|12px|16px|24px)$", "", stem)
    if s in SYN and SYN[s] in NAMES:
        return SYN[s], "synonym"
    if s.replace("-", "_") in NAMES:
        return s.replace("-", "_"), "same name"
    words = [w for w in s.split("-") if w]
    for w in reversed(words):  # last (most specific) word with a synonym or a Material name of its own
        if w in SYN and SYN[w] in NAMES:
            return SYN[w], "word"
        if w in NAMES:
            return w, "word"
    best, score = None, 0
    for n in NAMES:  # most shared words
        parts = set(n.split("_"))
        k = len(parts) if parts <= set(words) else 0  # every word of the Material name must appear
        if k > score or (k == score and k and len(n) < len(best)):
            best, score = n, k
    return (best, "words") if score else (None, "fallback")


def svg(name, size):
    t = open(os.path.join(FILLED, name + ".svg")).read()
    return re.sub(r'width="24" height="24"', f'width="{size}" height="{size}"', t, count=1)


def main():
    used = sorted(set(re.findall(r'/\.\./branding/(assets/[^"\')\s]+\.svg)', "".join(
        open(os.path.join(dp, f), errors="replace").read() for dp, _, fs in os.walk(os.path.join(SRC, "frontend", "src"))
        for f in fs if f.endswith((".ts", ".svelte", ".js"))))))
    report = {}
    for rel in used:
        dst = os.path.join(OUT, rel); os.makedirs(os.path.dirname(dst), exist_ok=True)
        stem = os.path.basename(rel)[:-4]
        if stem.endswith("logotype"):
            open(dst, "w").write('<svg xmlns="http://www.w3.org/2000/svg" width="200" height="24" viewBox="0 0 200 24">'
                                 '<text x="0" y="18" font-family="system-ui, sans-serif" font-size="18" font-weight="700">Embryo Graphics</text></svg>')
            report[rel] = "Embryo wordmark"; continue
        folder = rel.split("/")[1]
        size = int(folder.split("x")[0]) if folder[0].isdigit() else 16
        name, how = pick(stem)
        if not name:
            name = next(v for k, v in FALLBACK.items() if folder.startswith(k))
        open(dst, "w").write(svg(name, size))
        report[rel] = f"{name} ({how})"
    fav = os.path.join(OUT, "favicons"); os.makedirs(fav, exist_ok=True)
    im = Image.open(LOGO).convert("RGBA")
    for n, s in (("favicon-16x16.png", 16), ("favicon-32x32.png", 32), ("apple-touch-icon.png", 180),
                 ("android-chrome-192x192.png", 192), ("android-chrome-512x512.png", 512)):
        im.resize((s, s), Image.LANCZOS).save(os.path.join(fav, n))
    im.resize((48, 48), Image.LANCZOS).save(os.path.join(fav, "favicon.ico"), sizes=[(16, 16), (32, 32), (48, 48)])
    open(os.path.join(fav, "safari-pinned-tab.svg"), "w").write(svg("hub", 16))
    json.dump({"name": "Embryo Graphics", "short_name": "Embryo Graphics", "icons": [
        {"src": "android-chrome-192x192.png", "sizes": "192x192", "type": "image/png"},
        {"src": "android-chrome-512x512.png", "sizes": "512x512", "type": "image/png"}],
        "theme_color": "#2f6fe4", "background_color": "#ffffff", "display": "standalone"}, open(os.path.join(fav, "site.webmanifest"), "w"))
    open(os.path.join(OUT, "LICENSES.md"), "w").write(
        "# Embryo Graphics branding\n\nThese files replace Graphite's own branded assets (Graphite Branding License, not used in forks).\n\n"
        "- Icons: Material Design icons by Google, Apache License 2.0 (npm @material-design-icons/svg 0.14.15). See LICENSE-material-icons.\n"
        "- Logotype and favicons: Embryo-Zero's own.\n")
    import shutil; shutil.copy(os.path.join(MDI, "LICENSE"), os.path.join(OUT, "LICENSE-material-icons"))
    json.dump(report, open(os.path.join(OUT, "icon-map.json"), "w"), indent=1)
    hows = {}
    for v in report.values():
        k = v.split("(")[-1].rstrip(")"); hows[k] = hows.get(k, 0) + 1
    print(len(report), "assets", hows)


main()
