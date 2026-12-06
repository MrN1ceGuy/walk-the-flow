"""Render a Walk the Flow storyboard as a narrated MP4, or audition the voice."""

import argparse
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

RUNTIME = Path.home() / ".local" / "share" / "walk-the-flow" / "video"


def use_runtime():
    python = os.getenv("WALK_THE_FLOW_VIDEO_PYTHON")
    if python is None:
        default = RUNTIME / "venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        if not default.is_file():
            return
        python = str(default)
    python = os.path.abspath(os.path.expanduser(python))
    # Resolving the symlink would equate two venvs based on the same Python.
    if os.path.normcase(python) != os.path.normcase(os.path.abspath(sys.executable)):
        os.execv(python, [python, *sys.argv])


def fields(obj, allowed, where):
    if not isinstance(obj, dict):
        raise ValueError(f"{where} must be an object.")
    extra = obj.keys() - set(allowed.split())
    if extra:
        raise ValueError(f"{where} has unrecognized fields: {', '.join(sorted(extra))}")


def string(value, where):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{where} must contain text.")
    return value


def array(value, where):
    if not isinstance(value, list) or not value:
        raise ValueError(f"{where} must be a nonempty list.")
    return value


def numeric(value):
    return type(value) in (int, float) and math.isfinite(value)


def cast(actors):
    for actor in array(actors, "actors"):
        string(actor, "actor name")
    if len(actors) > 4 or len(set(actors)) != len(actors):
        raise ValueError("Use one to four distinct actor names per scene.")


def validate(story):
    from video_frames import COLORS, Frames, actors_for
    fields(story, "title example actors voice language speed phonemes scenes", "story")
    for name in ("title", "example"):
        string(story.get(name), name)
    for name in ("voice", "language"):
        if name in story:
            string(story[name], name)
    speed = story.get("speed", 1)
    if not numeric(speed) or not .5 <= speed <= 2:
        raise ValueError("Choose a voice speed between 0.5 and 2.")
    mapping = story.get("phonemes", {})
    if not isinstance(mapping, dict):
        raise ValueError("phonemes must map displayed terms to spoken phonemes.")
    for key, value in mapping.items():
        string(key, "pronunciation term")
        string(value, "phonemes")
    cast(story.get("actors"))
    cues = []
    for index, scene in enumerate(array(story.get("scenes"), "scenes")):
        fields(scene, "title phase actors steps", f"scene {index + 1}")
        string(scene.get("title"), "scene title")
        if "phase" in scene:
            string(scene["phase"], "phase")
        actors = actors_for(story, scene)
        cast(actors)
        for j, step in enumerate(array(scene.get("steps"), "steps")):
            where = f"scene {index + 1}, step {j + 1}"
            fields(step, "from to at label caption spoken tone meter", where)
            for name in ("label", "caption"):
                string(step.get(name), where + " " + name)
            if "spoken" in step:
                string(step["spoken"], where + " spoken")
            if string(step.get("tone", "neutral"), where + " tone") not in COLORS:
                raise ValueError(f"{where}: choose a tone from {', '.join(COLORS)}.")
            if "at" in step:
                if step["at"] not in actors or "from" in step or "to" in step:
                    raise ValueError(f"{where}: at requires one actor in this scene.")
            elif step.get("from") not in actors or step.get("to") not in actors or step["from"] == step["to"]:
                raise ValueError(f"{where}: name two distinct scene actors in from/to, or use at.")
            if "meter" in step:
                meter = step["meter"]
                fields(meter, "from to max unit", where + " meter")
                if not all(numeric(meter.get(key)) for key in ("from", "to", "max")):
                    raise ValueError(f"{where}: meter needs numeric from, to, and max.")
                if meter["max"] <= 0 or not all(0 <= meter[k] <= meter["max"] for k in ("from", "to")):
                    raise ValueError(f"{where}: meter values must fit between zero and max.")
                if "unit" in meter:
                    string(meter["unit"], where + " meter unit")
            t = len(cues)
            cues.append(dict(scene=index, step=j, text=step["caption"], caption_start=t, caption_end=t+1))
    # Exercise actual layout before spending time on narration.
    frames = Frames(story, dict(duration=len(cues), cues=cues))
    for i in range(len(cues)):
        frames.frame(i)
        frames.frame(i + .9)


def encode(story, timeline, wav, movie, ffmpeg):
    from video_frames import FPS, HEIGHT, WIDTH, Frames
    frames = Frames(story, timeline)
    cmd = [ffmpeg, "-hide_banner", "-loglevel", "error", "-nostdin", "-f", "rawvideo",
           "-pix_fmt", "rgb24", "-s", f"{WIDTH}x{HEIGHT}", "-r", str(FPS), "-i", "pipe:0",
           "-i", str(wav), "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "20",
           "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
           "-movflags", "+faststart", str(movie)]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as encoder:
        try:
            for n in range(math.ceil(timeline["duration"] * FPS)):
                encoder.stdin.write(frames.frame(n / FPS).tobytes())
        finally:
            encoder.stdin.close()
        if encoder.wait():
            raise ValueError("FFmpeg failed to encode the video.")


def publish(folder, stem, files):
    # Reserve a revision while all finished files are published, primary artifact last.
    revision = 0
    while True:
        revision += 1
        name = stem if revision == 1 else f"{stem}-{revision}"
        lock = folder / ("." + name + ".publishing")
        try:
            lock.mkdir()
        except FileExistsError:
            continue
        written = []
        try:
            pairs = [(source, folder / (name + ext)) for source, ext in files]
            if any(target.exists() for _, target in pairs):
                continue
            for source, target in pairs:
                source.rename(target)
                written.append(target)
            return written
        except BaseException:
            for target in written:
                target.unlink(missing_ok=True)
            raise
        finally:
            lock.rmdir()


def run(args):
    from video_audio import Narrator, model_files, narrate, subtitles
    import imageio_ffmpeg
    import numpy as np
    models = Path(os.getenv("WALK_THE_FLOW_VIDEO_MODELS", str(RUNTIME / "models"))).expanduser()
    if args.command in ("doctor", "voices"):
        paths = model_files(models)
        with np.load(paths[1], allow_pickle=False) as data:
            available = sorted(data.files)
        if args.command == "voices":
            print(" ".join(available))
            return
        from kokoro_onnx import Kokoro
        from video_frames import font
        engine = Kokoro(*(str(path) for path in paths))
        font(24)
        subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-version"], stdout=subprocess.DEVNULL, check=True)
        if "af_heart" not in available:
            raise ValueError("The voice pack is missing af_heart.")
        print(f"Ready: Heart, {len(available)} voices, Pillow, FFmpeg. Models: {models}")
        print("Timing API:", "native when the model supplies timings" if hasattr(engine, "create_timed") else "measured phrases")
        return
    story = json.loads(args.story.read_text(encoding="utf-8"))
    if getattr(args, "voice", None):
        if not isinstance(story, dict):
            raise ValueError("story must be an object.")
        story["voice"] = args.voice
    validate(story)
    if args.command == "check":
        print("Storyboard and text layout OK.")
        return
    out = args.out.expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)
    voice = story.get("voice", "af_heart")
    narrator = Narrator(models, out / ".video-cache", voice, story.get("language", "en-us"),
                        story.get("speed", 1.0), story.get("phonemes", {}))
    sample = args.command == "sample"
    with TemporaryDirectory(dir=out, prefix=".video-build-") as directory:
        build = Path(directory)
        wav = build / "narration.wav"
        timeline = narrate(story, narrator, wav, take_limit=getattr(args, "takes", None))
        if sample:
            safe_voice = re.sub(r"[^a-zA-Z0-9_-]", "-", voice)
            paths = publish(out, "sample-" + safe_voice, [(wav, ".wav")])
        else:
            srt, meta, source, movie = (build / item for item in ("captions.srt", "timeline.json", "story.json", "video.mp4"))
            srt.write_text(subtitles(timeline["cues"]), encoding="utf-8")
            for path, data in ((meta, timeline), (source, story)):
                path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            encode(story, timeline, wav, movie, imageio_ffmpeg.get_ffmpeg_exe())
            paths = publish(out, "walkthrough", [(source, ".story.json"), (meta, ".timeline.json"),
                                                 (srt, ".srt"), (movie, ".mp4")])
        print(f"{timeline['duration']:.2f}s, {len(timeline['cues'])} phrases, {narrator.hits} audio cache hits")
        for path in reversed(paths):
            print(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("doctor", help="Check installed models, narrator, fonts and encoder")
    commands.add_parser("voices", help="List installed Kokoro voice IDs")
    for command in ("check", "sample", "render"):
        sub = commands.add_parser(command)
        sub.add_argument("story", type=Path, help="Storyboard JSON")
        if command != "check":
            sub.add_argument("--out", required=True, type=Path, help="Project folder from artifact_dir.py")
            sub.add_argument("--voice", help="Override the storyboard voice")
        if command == "sample":
            sub.add_argument("--takes", type=int, default=2, help="Number of complete opening thoughts to audition")
    args = parser.parse_args()
    if args.command == "sample" and args.takes < 1:
        parser.error("--takes must be positive.")
    try:
        use_runtime()
        run(args)
    except ImportError as error:
        parser.exit(1, f"Missing video dependency: {error}. See references/video-renderer.md for one-time setup.\n")
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")


if __name__ == "__main__":
    main()
