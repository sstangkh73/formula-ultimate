"""Add an ElevenLabs English voice-over to the recorded demo video.

Usage: python make_voiceover.py <video.webm> <scenes.json> <output.mp4>
Reads the key from ELEVENLABS_API_KEY only; never prints or stores it.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import httpx

VOICE_ID = os.environ.get("ELEVENLABS_VOICE_ID", "nPczCjzI2devNBz1zQrb")  # premade "Brian"
MODEL_ID = "eleven_multilingual_v2"


def ffprobe_duration(path: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        capture_output=True, text=True, check=True,
    )
    return float(out.stdout.strip())


def tts(text: str, target: Path, key: str) -> None:
    if target.exists() and target.stat().st_size > 0:
        return
    response = httpx.post(
        f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}",
        params={"output_format": "mp3_44100_128"},
        headers={"xi-api-key": key, "accept": "audio/mpeg"},
        json={
            "text": text,
            "model_id": MODEL_ID,
            "voice_settings": {"stability": 0.45, "similarity_boost": 0.8, "style": 0.35, "use_speaker_boost": True},
        },
        timeout=120,
    )
    if response.status_code != 200:
        raise SystemExit(f"ElevenLabs HTTP {response.status_code}: {response.text[:300]}")
    target.write_bytes(response.content)


def main() -> None:
    video, scenes_path, output = (Path(a) for a in sys.argv[1:4])
    key = os.environ.get("ELEVENLABS_API_KEY")
    if not key:
        raise SystemExit("Set ELEVENLABS_API_KEY first.")
    document = json.loads(scenes_path.read_text(encoding="utf-8"))
    cuts = sorted(document.get("cuts", []), key=lambda c: c["start_s"])

    def edited(t: float) -> float:
        removed = 0.0
        for c in cuts:
            if t >= c["end_s"]:
                removed += c["end_s"] - c["start_s"]
            elif t > c["start_s"]:
                removed += t - c["start_s"]
        return t - removed

    scenes = [
        dict(s, start_s=edited(s["start_s"]), end_s=edited(s["end_s"])) for s in document["scenes"]
    ]
    voice_dir = output.parent / "voice"
    voice_dir.mkdir(parents=True, exist_ok=True)

    inputs: list[str] = ["-i", str(video)]
    filters: list[str] = []
    if cuts:
        keep = "+".join(f"between(t,{c['start_s']:.3f},{c['end_s']:.3f})" for c in cuts)
        filters.append(f"[0:v]fps=25,select='not({keep})',setpts=N/25/TB[v]")
    else:
        filters.append("[0:v]fps=25[v]")
    labels: list[str] = []
    for index, scene in enumerate(scenes):
        digest = hashlib.sha256(scene["text"].encode("utf-8")).hexdigest()[:12]
        clip = voice_dir / f"{scene['name']}_{digest}.mp3"
        tts(scene["text"], clip, key)
        length = ffprobe_duration(clip)
        room = scene["end_s"] - scene["start_s"]
        tempo = 1.0
        if length > room:
            tempo = min(1.25, length / max(room - 0.1, 0.1))
        print(f"{scene['name']:<11} start {scene['start_s']:6.1f}s room {room:5.1f}s voice {length:5.1f}s tempo {tempo:.2f}")
        inputs += ["-i", str(clip)]
        delay_ms = int(round((scene["start_s"] + 0.25) * 1000))
        chain = f"[{index + 1}:a]"
        chain += f"atempo={tempo:.3f}," if tempo > 1.0 else ""
        chain += f"adelay={delay_ms}|{delay_ms}[a{index}]"
        filters.append(chain)
        labels.append(f"[a{index}]")
    filters.append(f"{''.join(labels)}amix=inputs={len(labels)}:normalize=0,loudnorm=I=-16:TP=-1.5,apad[aout]")

    command = [
        "ffmpeg", "-y", *inputs, "-filter_complex", ";".join(filters),
        "-map", "[v]", "-map", "[aout]", "-r", "25", "-t", f"{scenes[-1]['end_s'] + 0.5:.2f}",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(output),
    ]
    subprocess.run(command, check=True, capture_output=True)
    print(f"wrote {output} ({output.stat().st_size / 1e6:.1f} MB, {ffprobe_duration(output):.1f} s)")


if __name__ == "__main__":
    if shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None:
        raise SystemExit("ffmpeg and ffprobe must be on PATH")
    main()
