# Render a narrated video

After intake and source verification, author one storyboard and run the bundled renderer. Start with [the runnable expense example](../assets/expense-story.json). Write the project's own example, actor labels, narration, and before/after or investigation sequence. Use the same command for speech synthesis, layout, animation, encoding, and caption timing.

Run from the installed skill directory. Use the output directory returned by [artifact_dir.py](../scripts/artifact_dir.py) for this PR or topic.

```sh
python3 scripts/render_video.py render story.json --out "$project_dir"
```

The command checks layout, renders a 1280 × 720 MP4 at 24 fps with burned-in captions, and saves the matching SRT, timeline, and storyboard beside it. Subsequent runs create numbered revisions. During visual edits, keep the same project directory to reuse unchanged speech from its local `.video-cache`. Reordering steps reuses their recordings and rebuilds all timings. A voice, pronunciation, or wording change regenerates affected speech. Embed the finished MP4 on the [browser page](formats.md#browser-page-for-visuals) with any other requested visuals. Keep evidence alongside the video and follow the [final checks](video-quality.md#check-the-final-artifact) on the exported media.

## Storyboard

- Give the story a short `title`, a persistent `example` identifying the concrete input, and one to four named `actors`. Each scene has a `title`, optional short `phase` such as Before or After, and a nonempty list of `steps`. A scene can supply its own actor list for another part of a complex flow. Preserve actor order across matched paths.
- Each step has a canonical `caption` and a short on-screen `label`. For a handoff, set `from` and `to` to two actor names. For a decision or outcome, set `at` to the actor making it. A step can animate a numeric `meter` with `from`, `to`, a shared positive `max`, and optional `unit`. An optional `tone` selects neutral, positive, warning, or adverse colors.
- Use short, connected thoughts that fit two caption lines. Keep natural sentence rhythm. For separate outcomes, replay the same input and name the condition. For an issue, show the observed mechanism and consequence.
- Make the last step show the result. Check its `label`, `caption`, and optional `spoken` together. Omit unrequested status cards, verification disclaimers, and follow-up tasks.
- English defaults to `af_heart`, `en-us`, and speed `1.0`. Optional top-level `voice`, `language`, and `speed` carry an explicit preference. For alternate audible wording set the step's `spoken` while keeping canonical captions. Use top-level `phonemes` to map exact terms to approved Kokoro phonemes, spoken within the sentence. When applicable, transfer relevant entries from the user's pronunciation preferences for the selected voice and language. Check a flagged term in the exported soundtrack.
- The renderer uses native first/last spoken phoneme times when the model provides them. Otherwise it measures the active region of each separately recorded phrase. The timeline identifies the method per cue and records the voice and audio hash. Listen across joins, especially when a cue used measured phrase timing.

## Audition or check

```sh
python3 scripts/render_video.py check story.json
python3 scripts/render_video.py voices
python3 scripts/render_video.py sample story.json --out "$project_dir" --voice af_heart
```

For a voice comparison, pick installed voices and use the same passage for each. The sample command records the first two complete thoughts by default. Use `--takes N` to select a different excerpt length. Choose a passage of roughly 10–15 seconds containing any flagged words. Present the WAVs and wait for the user's choice, then render with the selected `--voice`.

## One-time setup

On an already configured machine, go straight to rendering. To diagnose a missing dependency, run `python3 scripts/render_video.py doctor`. Both hosts use the same local runtime and model files. An existing compatible interpreter can be selected with `WALK_THE_FLOW_VIDEO_PYTHON`, and a separate model directory with `WALK_THE_FLOW_VIDEO_MODELS`. When upgrading, point these variables at your existing interpreter and models to reuse them. To adopt the new default layout, create the virtual environment at the path below and copy your existing model files into its sibling `models` directory.

On macOS or Linux, one local installation is:

```sh
runtime="$HOME/.local/share/walk-the-flow/video"
python3 -m venv "$runtime/venv"
"$runtime/venv/bin/python" -m pip install kokoro-onnx "Pillow>=10.1" imageio-ffmpeg numpy
mkdir -p "$runtime/models"
```

Place `kokoro-v1.0.onnx` and `voices-v1.0.bin` in that models directory. Existing copies work. The model and voice pack are available from the [Kokoro ONNX release](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0). On Windows, use the same directory under your home folder and the venv's `Scripts/python.exe`. Run `doctor` after setup. Local renders work offline.
