#!/usr/bin/env python3
"""Build video.mp4 for the Astral Age Sprint entry.

Four AI-generated original stills (assets/scene-*.webp, 1152x2048) become four
16-second shots with a slow Ken Burns zoom, joined by 1-second crossfades
(61 seconds total, 1080x1920, 30 fps, H.264). The soundtrack is an original
ambient pad synthesized with ffmpeg's sine sources (A minor drone stack with
slow tremolo), mixed to AAC. Nothing is borrowed: all visuals and sound are
generated for this entry.

Run from the repository root:  python3 build_video.py
Requires: ffmpeg / ffprobe on PATH.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(os.path.dirname(HERE), "assets")
SCENES = [
    ("media-generation-astral-scene-1-opening-0-855efa87-2a30-458f-bb9d-b261bb5f28e6.webp", "opening"),
    ("media-generation-astral-scene-2-phoenix-0-2398a78c-e416-4fe4-b32c-422863723fbc.webp", "phoenix"),
    ("media-generation-astral-scene-3-observatory-0-97c551b0-9853-4947-9156-d8bc2b2d4037.webp", "observatory"),
    ("media-generation-astral-scene-4-finale-0-dd90a01a-f90b-4b01-adf0-c067676489af.webp", "finale"),
]
SHOT = 16          # seconds per shot
FADE = 1           # crossfade seconds
FPS = 30
OUT_W, OUT_H = 1080, 1920


def run(cmd):
    print("+", " ".join(cmd))
    subprocess.run(cmd, check=True)


def build_shot(image, tag):
    seg = os.path.join(HERE, f"seg-{tag}.mp4")
    vf = (
        "scale=2160:3840,"
        "zoompan=z='min(zoom+0.00027,1.12)':d=%d:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=%dx%d:fps=%d,"
        "format=yuv420p"
    ) % (SHOT * FPS, OUT_W, OUT_H, FPS)
    run([
        "ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", image,
        "-vf", vf, "-t", str(SHOT), "-c:v", "libx264", "-preset", "medium",
        "-crf", "26", "-r", str(FPS), seg,
    ])
    return seg


def build_audio():
    total = SHOT * len(SCENES) - FADE * (len(SCENES) - 1)
    audio = os.path.join(HERE, "audio.m4a")
    freqs = [110.0, 164.81, 220.0, 329.63, 440.0, 880.0]
    inputs = []
    for f in freqs:
        inputs += ["-f", "lavfi", "-i", f"sine=frequency={f}:duration={total}"]
    filt = (
        "[0:a]volume=0.30[a0];[1:a]volume=0.22[a1];[2:a]volume=0.18[a2];"
        "[3:a]volume=0.12[a3];[4:a]volume=0.08[a4];[5:a]volume=0.04,tremolo=f=0.15:d=0.6[a5];"
        "[a0][a1][a2][a3][a4][a5]amix=inputs=6:normalize=0,"
        "lowpass=f=1400,volume=0.5,"
        "afade=t=in:st=0:d=3,afade=t=out:st=%d:d=3[out]" % (total - 3)
    )
    run(["ffmpeg", "-v", "error", "-y"] + inputs + [
        "-filter_complex", filt, "-map", "[out]", "-t", str(total),
        "-c:a", "aac", "-b:a", "128k", audio,
    ])
    return audio, total


def main():
    segs = [build_shot(os.path.join(ASSETS, name), tag) for name, tag in SCENES]
    audio, total = build_audio()
    # Crossfade chain: 16s shots, 1s fades at offsets 15, 30, 45 -> 61s total.
    filt = (
        "[0:v][1:v]xfade=transition=fade:duration=1:offset=15[x1];"
        "[x1][2:v]xfade=transition=fade:duration=1:offset=30[x2];"
        "[x2][3:v]xfade=transition=fade:duration=1:offset=45[vout]"
    )
    cmd = ["ffmpeg", "-v", "error", "-y"]
    for s in segs:
        cmd += ["-i", s]
    cmd += ["-i", audio, "-filter_complex", filt,
            "-map", "[vout]", "-map", "4:a",
            "-c:v", "libx264", "-preset", "medium", "-crf", "26",
            "-pix_fmt", "yuv420p", "-r", str(FPS),
            "-c:a", "copy", "-movflags", "+faststart",
            os.path.join(HERE, "video.mp4")]
    run(cmd)
    for f in segs + [audio]:
        os.remove(f)
    print("built video.mp4, %d seconds" % total)


if __name__ == "__main__":
    main()
