#!/usr/bin/env python3
"""Create or rebuild .m3u playlist entries for FLAC folders after Picard tagging."""
import os
import subprocess
import sys

target_dir = next(iter(sys.argv[1:]), ".")

for root, _, files in os.walk(target_dir):
    flacs = sorted(f for f in files if f.lower().endswith(".flac"))
    if not flacs:
        continue

    m3us = [f for f in files if f.lower().endswith(".m3u")]
    if m3us:
        m3u_name = next(iter(m3us))
        action = "Updated"
    else:
        folder_name = os.path.basename(os.path.abspath(root))
        m3u_name = f"{folder_name}.m3u"
        action = "Created"

    m3u_path = os.path.join(root, m3u_name)
    with open(m3u_path, "w", encoding="utf-8") as out:
        out.write("#EXTM3U\n")
        for f in flacs:
            flac_path = os.path.join(root, f)
            dur = round(float(subprocess.check_output((
                "ffprobe", "-v", "error", "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1", flac_path
            )).strip()))
            out.write(f"#EXTINF:{dur},{f}\n{f}\n")
    print(f"{action}: {m3u_path} ({len(flacs)} tracks)")

