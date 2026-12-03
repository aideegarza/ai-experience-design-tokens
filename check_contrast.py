#!/usr/bin/env python3
"""Contrast check for the Pfizer portfolio design tokens.

Reads tokens.json next to this script, computes the WCAG contrast ratio
of every declared text/background pair from the token values themselves,
and prints PASS/FAIL against WCAG 2.1 AA criterion 1.4.3
(normal text 4.5:1, large text 3:1).

Nothing is hardcoded as passing: every ratio is computed here from the
hex values in tokens.json. Retired tokens are reported for the record
only and do not count toward the result. Tokens listed under
'unresolved' in tokens.json are printed as warnings; they are not
checked because no verified hex exists for them.

Usage:  python3 check_contrast.py
Exit code 0 when every checked pair passes, 1 otherwise.
Standard library only.
"""

import json
import sys
from pathlib import Path

TOKENS_PATH = Path(__file__).resolve().with_name("tokens.json")


def hex_to_rgb(hex_value):
    """'#RRGGBB' -> (r, g, b) floats in 0..1."""
    hex_value = hex_value.strip().lstrip("#")
    if len(hex_value) != 6:
        raise ValueError(f"not a 6-digit hex color: {hex_value!r}")
    return tuple(int(hex_value[i : i + 2], 16) / 255.0 for i in (0, 2, 4))


def relative_luminance(rgb):
    """WCAG relative luminance of an sRGB color."""
    def linear(channel):
        return channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4

    r, g, b = (linear(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(hex_a, hex_b):
    """WCAG contrast ratio between two hex colors."""
    lum_a = relative_luminance(hex_to_rgb(hex_a))
    lum_b = relative_luminance(hex_to_rgb(hex_b))
    lighter, darker = max(lum_a, lum_b), min(lum_a, lum_b)
    return (lighter + 0.05) / (darker + 0.05)


def resolve_token(tokens, path):
    """Resolve a dotted token path like 'color.blue.700' to its $value."""
    node = tokens
    for part in path.split("."):
        node = node[part]
    value = node["$value"]
    return value


def main():
    with open(TOKENS_PATH, encoding="utf-8") as handle:
        tokens = json.load(handle)

    wcag = tokens["wcag"]
    thresholds = {
        "normal": wcag["normal-text-min-ratio"],
        "large": wcag["large-text-min-ratio"],
    }

    print(f"Standard: {wcag['standard']}")
    print(f"Thresholds: normal text {thresholds['normal']}:1, "
          f"large text {thresholds['large']}:1")
    print(f"Source: {tokens['source']['portfolio']}")
    print()

    failures = 0
    for check in tokens.get("checks", []):
        text_hex = resolve_token(tokens, check["text"])
        bg_hex = resolve_token(tokens, check["background"])
        ratio = contrast_ratio(text_hex, bg_hex)
        threshold = thresholds[check["size"]]
        passed = ratio >= threshold
        if not passed:
            failures += 1
        status = "PASS" if passed else "FAIL"
        line = (f"[{status}] {check['id']}: {check['text']} {text_hex} on "
                f"{check['background']} {bg_hex} = {ratio:.2f}:1 "
                f"(needs {threshold}:1, {check['size']} text)")
        recorded = check.get("recorded_ratio")
        if recorded is not None:
            line += f" | recorded {recorded:.2f}:1"
            if abs(ratio - recorded) > 0.1:
                line += " | WARNING: computed differs from recorded"
        print(line)

    for item in tokens.get("retired", []):
        bg_hex = resolve_token(tokens, item["checked_against"])
        ratio = contrast_ratio(item["value"], bg_hex)
        print(f"[RETIRED] {item['token']} {item['value']} on "
              f"{item['checked_against']} {bg_hex} = {ratio:.2f}:1 "
              f"(below 4.5:1; {item['reason']})")

    unresolved = tokens.get("unresolved", [])
    if unresolved:
        print()
        print("Unresolved (not checked, no verified hex):")
        for item in unresolved:
            print(f"  - {item['token']}: {item['known']}")

    print()
    if failures:
        print(f"RESULT: {failures} pair(s) FAILED")
        return 1
    print("RESULT: all checked pairs PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
