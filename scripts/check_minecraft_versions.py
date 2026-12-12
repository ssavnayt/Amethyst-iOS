#!/usr/bin/env python3
"""Fetch authoritative Minecraft version metadata and produce a reproducible report.

This script does NOT test game launch, rendering or FPS. It only verifies that
version manifests exist and records the Java / LWJGL / assets requirements
declared by Mojang. Runtime compatibility must be tested on the real device.

Usage:
    python3 scripts/check_minecraft_versions.py [output.json] [output.md]

Sources:
    https://piston-meta.mojang.com/mc/game/version_manifest_v2.json
"""

import datetime
import json
import re
import sys
import urllib.request
from pathlib import Path

MANIFEST_URL = "https://piston-meta.mojang.com/mc/game/version_manifest_v2.json"
CONTROL_VERSIONS = [
    "1.16.5", "1.18.2", "1.19.4", "1.20.1", "1.20.4",
    "1.21", "1.21.1", "1.21.4", "1.21.5", "1.21.8", "1.21.11",
]
LWJGL_RE = re.compile(r"org\.lwjgl:lwjgl(?::|$)")


def fetch_json(url, timeout=30):
    request = urllib.request.Request(url, headers={"User-Agent": "pojav-air-edition-audit/1.0"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.load(response)


def collect():
    manifest = fetch_json(MANIFEST_URL)
    by_id = {entry["id"]: entry for entry in manifest["versions"]}
    rows = {}

    for version in CONTROL_VERSIONS:
        entry = by_id.get(version)
        if entry is None:
            rows[version] = {"status": "not_in_manifest"}
            continue
        try:
            details = fetch_json(entry["url"])
        except Exception as exc:  # network / JSON error: report, do not guess
            rows[version] = {"status": "fetch_error", "error": str(exc), "url": entry["url"]}
            continue

        lwjgl_versions = sorted({
            lib["name"].split(":")[2]
            for lib in details.get("libraries", [])
            if LWJGL_RE.search(lib.get("name", ""))
            and len(lib["name"].split(":")) >= 3
        })
        asset_index = details.get("assetIndex") or {}
        rows[version] = {
            "status": "metadata_ok",
            "version_json_url": entry["url"],
            "version_json_sha1": entry.get("sha1"),
            "type": details.get("type"),
            "java_major": details.get("javaVersion", {}).get("majorVersion"),
            "minimum_launcher_version": details.get("minimumLauncherVersion"),
            "assets": details.get("assets"),
            "asset_index_sha1": asset_index.get("sha1"),
            "lwjgl_versions": lwjgl_versions,
        }

    return {
        "retrieved_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "manifest_url": MANIFEST_URL,
        "manifest_latest": manifest.get("latest"),
        "manifest_version_count": len(manifest["versions"]),
        "runtime_status": "not_tested_on_device",
        "versions": rows,
    }


def markdown(report):
    lines = [
        "# Minecraft version metadata (authoritative, runtime not tested)",
        "",
        f"Retrieved: `{report['retrieved_utc']}`  ",
        f"Source: `{report['manifest_url']}`  ",
        f"Manifest latest: `{report['manifest_latest']}`  ",
        f"Versions in manifest: {report['manifest_version_count']}",
        "",
        "> This is **metadata only**. `Запуск на iPad Air 2 не проверен` for every row.",
        "> Regenerate with: `python3 scripts/check_minecraft_versions.py`",
        "",
        "| Minecraft | Manifest | Java (major) | Assets | LWJGL | Runtime on iPad Air 2 |",
        "|---|---|---:|---|---|---|",
    ]
    for version, row in report["versions"].items():
        if row["status"] == "not_in_manifest":
            lines.append(f"| {version} | absent | — | — | — | не проверено |")
            continue
        if row["status"] == "fetch_error":
            lines.append(f"| {version} | fetch error | — | — | — | не проверено |")
            continue
        lwjgl = ", ".join(row["lwjgl_versions"]) or "—"
        lines.append(
            f"| {version} | ok (`{row['type']}`) | {row['java_major']} | "
            f"{row['assets']} | {lwjgl} | не проверено |"
        )
    lines += [
        "",
        "## Notes",
        "",
        "- `java_major` is taken from `javaVersion.majorVersion` of the version JSON; "
        "the launcher selects an installed JRE dynamically in `getSelectedJavaHome()`.",
        "- JRE 8, 17, 21 and 25 iOS/arm64 archives are referenced by the upstream Makefile; "
        "their HTTP availability was checked separately (see `docs/AUDIT.md`).",
        "- LWJGL native classifiers in Mojang JSON (linux/windows/macos) are not iOS natives. "
        "iOS uses the bundled LWJGL dylibs; do not claim support from metadata alone.",
        "",
    ]
    return "\n".join(lines)


def main():
    json_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("audit/minecraft_version_metadata.json")
    md_path = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("docs/MINECRAFT_VERSION_METADATA.md")
    report = collect()
    for path, content in ((json_path, json.dumps(report, indent=2, ensure_ascii=False) + "\n"),
                          (md_path, markdown(report))):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        print(f"wrote {path}")
    print(f"versions: {len(report['versions'])}, runtime_status: {report['runtime_status']}")


if __name__ == "__main__":
    main()
