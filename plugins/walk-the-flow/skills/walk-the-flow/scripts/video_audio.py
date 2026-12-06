"""Generate audio and phrase timings for the shared Walk the Flow renderer."""

import hashlib
import inspect
import json
import re
import wave
from importlib.metadata import version
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import BadZipFile

import numpy as np
from kokoro_onnx import Kokoro


def digest(path):
    checksum = hashlib.sha256()
    with path.open("rb") as file:
        for block in iter(lambda: file.read(1024 * 1024), b""):
            checksum.update(block)
    return checksum.hexdigest()


def model_files(directory):
    paths = [directory / name for name in ("kokoro-v1.0.onnx", "voices-v1.0.bin")]
    for path in paths:
        if not path.is_file():
            raise ValueError(f"Missing {path}. See references/video-renderer.md for one-time setup.")
    return paths


def term_pattern(terms):
    alternatives = "|".join(re.escape(term) for term in sorted(terms, key=len, reverse=True))
    return re.compile(r"(?<!\w)(" + alternatives + r")(?!\w)")


def phrase_bounds(audio, rate, timings):
    sounds = [p for p in timings if any(letter.isalpha() for letter in p.phoneme)]
    duration = len(audio) / rate
    if sounds and 0 <= sounds[0].start < sounds[-1].end <= duration + .05:
        return sounds[0].start, min(duration, sounds[-1].end + .04), "native phonemes"
    # One complete spoken phrase per clip. Measure its active audio, including soft consonants.
    width = max(1, round(rate * .01))
    windows = np.pad(audio, (0, (-len(audio)) % width)).reshape(-1, width)
    rms = np.sqrt(np.mean(windows ** 2, axis=1))
    active = np.flatnonzero(rms > max(.001, float(rms.max()) * .012))
    if not len(active):
        raise ValueError("The narrator produced an inaudible phrase.")
    return max(0, (active[0] - 2) * width / rate), min(duration, (active[-1] + 3) * width / rate), "measured phrase"


class Narrator:
    def __init__(self, models, cache, voice, language, speed, phonemes):
        self.paths = model_files(models)
        with np.load(self.paths[1], allow_pickle=False) as voices:
            if voice not in voices.files:
                raise ValueError(f"Unknown voice {voice!r}. Run the voices command for available IDs.")
        self.settings = dict(engine="kokoro-onnx", version=version("kokoro-onnx"),
                             voice=voice, language=language, speed=float(speed))
        self.identity = [digest(path) for path in self.paths]
        self.phonemes = phonemes
        self.cache = cache
        self.cache.mkdir(parents=True, exist_ok=True)
        self.engine = None
        self.hits = 0

    def take(self, text):
        terms = {k: v for k, v in self.phonemes.items() if term_pattern([k]).search(text)}
        identity = [1, self.settings, self.identity, text, terms]
        key = hashlib.sha256(json.dumps(identity, sort_keys=True).encode()).hexdigest()
        path = self.cache / (key + ".npz")
        if path.is_file():
            try:
                with np.load(path, allow_pickle=False) as entry:
                    result = (entry["audio"], int(entry["rate"]), float(entry["start"]),
                              float(entry["end"]), str(entry["method"]))
                audio, rate, onset, end, _ = result
                if (audio.ndim == 1 and np.isfinite(audio).all() and rate == 24000
                        and 0 <= onset < end <= len(audio) / rate):
                    self.hits += 1
                    return result
            except (OSError, ValueError, KeyError, EOFError, BadZipFile):
                pass
        if self.engine is None:
            self.engine = Kokoro(*(str(path) for path in self.paths))
        settings = dict(voice=self.settings["voice"], speed=self.settings["speed"], lang=self.settings["language"])
        if terms:
            parts = term_pattern(terms).split(text)
            text = " ".join(terms[p] if i % 2 else self.engine.tokenizer.phonemize(p, settings["lang"])
                            for i, p in enumerate(parts) if p.strip())
            settings["is_phonemes"] = True
        timed = getattr(self.engine, "create_timed", None)
        if timed:
            if "continuous" in inspect.signature(timed).parameters:
                settings["continuous"] = not bool(terms)
            audio, rate, timings = timed(text, **settings)
        else:
            audio, rate = self.engine.create(text, **settings)
            timings = []
        audio = np.asarray(audio, dtype=np.float32)
        if rate != 24000 or audio.ndim != 1 or not len(audio) or not np.isfinite(audio).all():
            raise ValueError("Unexpected Kokoro output. Expected finite, mono, 24 kHz audio.")
        start, end, method = phrase_bounds(audio, rate, timings)
        with NamedTemporaryFile(dir=self.cache, suffix=".npz", delete=False) as temp:
            scratch = Path(temp.name)
        try:
            np.savez_compressed(scratch, audio=audio, rate=rate, start=start, end=end, method=method)
            scratch.replace(path)
        finally:
            scratch.unlink(missing_ok=True)
        return audio, rate, start, end, method


def narrate(story, narrator, wav, take_limit=None):
    rate = 24000
    offset = 0
    pieces, cues = [], []
    for scene_id, scene in enumerate(story["scenes"]):
        for step_id, step in enumerate(scene["steps"]):
            text = step["caption"]
            audio, _, onset, end, method = narrator.take(step.get("spoken", text))
            start = offset / rate
            cues.append(dict(scene=scene_id, step=step_id, text=text, start=start,
                             caption_start=start + onset, caption_end=start + end, alignment=method))
            pause = .32 if step_id == len(scene["steps"]) - 1 else .14
            silence = np.zeros(round(rate * pause), np.float32)
            pieces.extend((audio, silence))
            offset += len(audio) + len(silence)
            if len(cues) == take_limit:
                break
        if len(cues) == take_limit:
            break
    full = np.concatenate(pieces)
    gain = min(1.0, .95 / max(float(np.max(np.abs(full))), .0001))
    with wave.open(str(wav), "wb") as handle:
        handle.setparams((1, 2, rate, 0, "NONE", "not compressed"))
        handle.writeframes(np.rint(full * (32767 * gain)).astype("<i2").tobytes())
    return dict(**narrator.settings, duration=offset / rate, sample_rate=rate, cues=cues,
                audio_sha256=digest(wav), model_sha256=narrator.identity[0], voices_sha256=narrator.identity[1])


def srt_time(seconds):
    hours, rest = divmod(round(seconds * 1000), 3600000)
    minutes, rest = divmod(rest, 60000)
    whole, millis = divmod(rest, 1000)
    return f"{hours:02}:{minutes:02}:{whole:02},{millis:03}"


def subtitles(cues):
    return "".join(f"{i}\n{srt_time(c['caption_start'])} --> {srt_time(c['caption_end'])}\n{c['text']}\n\n"
                   for i, c in enumerate(cues, 1))
