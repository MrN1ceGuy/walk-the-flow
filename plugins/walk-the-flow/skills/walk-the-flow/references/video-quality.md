# Voice and caption quality

Use this for narrated demonstrations, HTML playback, and exported video. A working media pipeline is not evidence that its voice sounds natural or its captions are synchronized.

## Preferred voice and visual style

For English narration, default to **Kokoro Heart (`af_heart`), American English, speed `1.0`**. This voice and the animated style below were accepted through a rendered-video trial. Reuse this established voice without another audition unless the user requests one, complains about delivery, or the language/voice changes. Explicit user preferences take precedence. For another language, select a supported voice rather than assuming Heart fits it. If Heart is unavailable, explain the dependency or audition an alternative; do not silently substitute system speech.

Use an animated explanation in which the viewer sees the process happen. Keep actors and objects visually consistent while requests travel, alternatives replace each other, gates accept or reject, and quantities build. For a calculation, animate the inputs into the formula and then its decision or outcome. For a comparison, preserve the same scale and population across both paths. Make examples domain-neutral unless the task supplies domain specifics.

For a handoff, queue, or visible change to an object, consider the [optional stick-figure scene workflow](formats.md#optional-stick-figure-scenes). Keep the same actor and object through a before/after replay.

Use a dark navy background, high-contrast text, restrained blue/teal/gold accents, rounded vector shapes, readable labels, and a clear caption band as the starting visual treatment. Reserve red for adverse outcomes. Target 1280 × 720 at 24 fps or better unless a different size or format is requested. Adapt the palette for accessibility or user preferences.

Each scene should contain a meaningful visual event tied to its narration: a travelling request, a replacement/recovery, a value accumulating, or a decision changing state. Smooth transitions and easing should help the reader follow that event. Persistent objects are useful; unrelated motion, decorative particles, or changing captions alone do not make a static slide into a demonstration. Hold labels and results long enough to read. Animation is an illustration of behavior, not a claim about actual latency or traffic volume.

## Optional voice selection

When discussing a video's format or narration, make the choice discoverable: “Voice: Heart (default), compare a few samples, or request a specific voice.” Include this in an existing opening exchange rather than adding another mandatory question. If the user has already accepted a voice or says to use the default, proceed without offering the same choice again. If they have not requested comparison or a different voice, Heart remains the English default and the option alone does not block progress.

If the user chooses comparison or asks to hear alternatives:

1. Discover voices actually available in the selected engine and suitable for the narration language. For Kokoro ONNX, inspect the installed API and enumerate voices (for example, `get_voices()` where supported). Offer three samples by default: Heart plus two contrasting available voices. Honor a requested count or voice characteristics when available. If fewer voices are available, say so and offer those; do not label invented or unsupported voices as playable options. For languages unsupported by Heart, compare suitable supported voices instead.
2. Generate the same 10–15-second passage for every voice, including a sentence from the explanation, a relevant term, and a pause. Keep wording, nominal speed, and output loudness comparable. Actual durations may differ naturally; do not time-stretch samples merely to make them equal. Use the current sample if it already matches that comparison passage and configuration.
3. Present separately playable audio samples with short labels such as “A — Heart (default)”, “B — [voice name]”, and “C — [voice name]”. Show the shared sample text once. Identify accent or delivery characteristics only when verified; engine identifiers may go in the sample metadata. A text-only menu does not satisfy a request to hear samples. If audio generation is unavailable, state that limitation rather than implying the menu contains recordings.
4. Ask which sample to use and wait before generating the full narration. Accept a label, voice name, or a request for more samples. Do not treat silence as a choice. If the user delegates the choice or explicitly asks to skip sampling, use the requested/default voice without another confirmation.
5. Reuse the selected voice for the rest of the task and related follow-ups. Keep Heart as the general default unless the user explicitly asks to change that default. Record engine, voice ID, language, speed, and the chosen sample in build metadata. A voice change invalidates old audio alignment: regenerate full narration, captions, and the dependent animation timeline.

## Audition before rendering the full video

Use a conversational neural TTS voice in the requested language. Prefer an available local/open-source option for the free core workflow. Inspect actual installed capabilities and current provider documentation rather than assuming a particular model or interface exists. Do not silently use basic operating-system speech or browser speech synthesis as the finished narrator when a natural voice is expected. If those are the only options, disclose the limitation and offer a script or clearly labeled draft.

For a new voice, or after a complaint about voice quality, generate a 10–15-second sample containing a normal sentence, one domain term, and a pause. Let the user hear it and choose to continue or try another available voice before producing the full track. For mispronounced words, use the pronunciation workflow below with the accepted voice. Reuse an accepted voice in subsequent videos unless the language or preference changes. If an audition was explicitly delegated or waived, choose and inspect a sample yourself; report if listening inspection is unavailable. Do not claim that a voice is natural based only on its model name or a transcript.

Write a spoken take before splitting it into captions. Picture explaining the example to one colleague. Name the actor, use contractions where they fit, and connect each action to what the listener sees or wonders next. For example, “Why is the old price still on screen? The app keeps showing it while the new one loads.” Vary sentence length where the thought changes. Use a question only if the listener has a reason to ask it. Read two adjacent sentences together and rewrite repeated introductions, awkward names used as sentence subjects, and strings of technical nouns. Keep familiar initialisms in the form the audience uses. Put citations, code identifiers, and performance notes outside the spoken text.

Record a connected thought as one take, often two or three related sentences. Let the voice carry emphasis across the setup and payoff. Keep the natural space within a sentence and leave a longer beat when the example changes direction. Listen across joins before adding silence, since the engine may already have supplied a pause. Start with the chosen voice at its accepted speed. Adjust wording and phrasing first. Random pitch or speed changes, or an equal gap after every caption, can introduce a new mechanical rhythm.

Candidate starting points, not quality guarantees:

- [Kokoro](https://github.com/hexgrad/kokoro) documents neural TTS and voice selection; its usage examples include `af_heart`. Audition available voices and match the voice to the script language. Heart is the preferred English default above; other voices remain available when requested or better suited to the language.
- [Narrated Explainer](https://github.com/ohade/narrated-explainer) documents configurable Kokoro voices and a local HTTP speech-engine integration. Read its current schema before configuring it. An alternate model requires a compatible server/adapter; naming a model does not install an integration.
- Other local engines or an already authorized hosted neural TTS provider are valid if their language, output, and usage terms fit. Keep hosted services optional; account, cost, and data-sharing requirements must be explicit. Do not introduce a mandatory paid dependency into the free workflow.

## Pronounce names and acronyms deliberately

Use the pronunciation customary for the audience and language. In English, **API** and **GPU** are normally spoken as letters, and **NASA** as a word. Follow the user's preference for terms with multiple conventions.

- For every letter-spoken term, synthesize the whole sentence in one take. For example, “The API sends the image to the GPU, which sharpens it.” Let the letters flow together with the words on either side. Keep each letter audible and let the emphasis land where it belongs in the sentence. Periods, commas, or separate clips between letters often make the narrator pause on each one.
- If the first take sounds like a spelling exercise, try lighter stress on the earlier letters and one clear accent on the last letter as an English starting point. With phoneme support, change just the initialism within the phonemized sentence. With text-only input, try the letter names together in the same clause. If a letter blurs into its neighbor, restore a little separation at that boundary and replay the sentence. Check both intelligibility and rhythm at the chosen speaking speed.
- For names, prefer a user-provided pronunciation or an authoritative spoken example. If uncertain, offer a short sample for correction rather than asserting a guessed pronunciation. Use supported phonemes or a pronunciation dictionary when the installed engine provides them; otherwise use a tested phonetic spelling in TTS input. Never pass unverified SSML/phoneme markup to an engine that may read it aloud.
- Keep **display text and TTS input separate**, linked by stable phrase IDs. Apply substitutions only to matching terms. Captions and labels retain canonical spelling, while audio uses the tested pronunciation. Preserve meaning; do not expose phonetic spellings in captions or invent an acronym expansion.
- Generate a short in-context pronunciation sample covering the flagged terms before a full render. Listen if possible. After a pronunciation complaint, let the user hear the revised sample before rerendering the full video; keep the accepted voice unless they request a change. If listening is unavailable, mark pronunciation unverified and provide the sample for review. ASR spelling differences can flag a term for review but cannot certify pronunciation.

Keep a small pronunciation map with the artifact for terms that needed adjustment. Record the canonical spelling, spoken form, language, voice, engine, and verification status. Optional entries in `~/.config/walk-the-flow/pronunciations.md` can supply previously approved pronunciations for individual terms. The general delivery above applies on a fresh installation and to unfamiliar terms. A correction in the current request takes precedence.

When the user reports a few wrong words without naming them, ask once for a word or timestamp and their preferred pronunciation if known. Compare the canonical caption, the exact input sent to the engine, and the matching audio interval. Treat a visible typo as a text correction and wrong stress or letter sounds as a speech correction. If no word is identified, audition likely names in context and keep their status unconfirmed. A transcript that spells a name correctly leaves its stress and rhythm unchecked.

Align the final spoken audio, then map timings back to the canonical caption phrases. A pronunciation correction changes audio duration: regenerate affected audio, caption alignment, and dependent scene timings. Do not evenly distribute letter sounds across an acronym or reuse its old timestamps.

## Derive captions from the final audio

1. Finalize the narration text, generate the audio, and measure each actual clip duration. Keep one stable scene/clip ID for narration, alignment, captions, and visuals. Store the selected engine, voice, speed, and script/audio identity with the build inputs.
2. Obtain word or phrase timestamps from the generated speech, using engine-provided timing or forced alignment of the final script to the final audio. Inspect alignment confidence and correct mispronunciations or missing words. If reliable word alignment is unavailable, use phrase captions aligned to measured clips and reviewed by listening; do not fake word highlighting with evenly spaced timings.
3. Build one timeline from those timestamps. Convert clip-local timings to global times using actual clip durations plus explicit pauses. Drive both caption display and scene transitions from the audio playback clock, not independent timers, estimated words per minute, or preassigned equal scene lengths. Playback-speed changes must affect audio and captions together.
4. Keep captions in readable phrases, generally at most two lines. Preserve the spoken meaning. A scene title or visual annotation may summarize, but subtitles must follow what is actually spoken. Export captions and video from the same timeline; account for leading silence, audio padding, and any export offset.
5. Any change to the script, voice, speed, audio trimming, or clip order invalidates dependent alignment and timelines. Regenerate them before export. Do not reuse old captions with newly synthesized audio.

If Narrated Explainer is used, use its actual recording, transcription/alignment, and validation facilities after inspecting the installed version. Verify its exported output as well; passing a script/transcript comparison does not establish caption timing.

## Reusable local rendering approach

Use the [bundled renderer](video-renderer.md) for standard MP4s. It uses one timeline derived from Kokoro speech for captions, narration-driven movement, and the SRT. Supply the approved pronunciations in the storyboard and reuse the same project directory when revising it. For a custom renderer, maintain the same timing contract and audio verification.

Use the generated phrase's elapsed time to drive scene events and smooth motion between states. Show a visual outcome as it is explained, and maintain it until the next relevant event. Avoid independent wall-clock animation timers. Keep the spoken wording, visible values, and hypothetical/verified labels consistent.

## Check the final artifact

Before synthesis, check the last line of the script. Does it say what happens in the example? A PR can end with “With this change, the expense system approves the same $75 claim automatically.” Remove any unrequested discussion of open questions, next steps, or whether the change has been verified in production. Never add a closing scene to fill the target runtime.

Check that the final spoken line, caption, and visible action all convey the result. Hold that result on screen through the end. For a PR, verify that the exported frames distinguish Before and After for the same scenario.

Inspect the actual exported video or final HTML, not only isolated audio clips or storyboard screenshots. Check audible delivery and captions at the beginning, middle, end, and every clip join. Include a pause, long sentence, and technical term where present. Verify that captions enter with their spoken phrase, do not expose the next phrase early, and do not drift later in the video. As a practical target, investigate offsets greater than about 200 ms at phrase starts; this is an authoring target, not a guarantee of correctness from timestamps alone.

For HTML also test seek, restart, and a different playback speed. For MP4 verify the actual muxed soundtrack and caption overlay. Include each flagged name or acronym in the final listening checks; an approved sample does not prove the full render used the same pronunciation. Check for truncated speech, awkward joins, clipping, unreadable subtitles, or a final scene ending before the narration.

Where local transcription is available, independently transcribe the exported soundtrack and compare it with the script, including numerical values and critical caveats. A surprising omission in a continuous ASR pass should be checked on the relevant audio interval; ASR can skip content or hallucinate additions. Do not blindly replace authored captions with its output. Use detected word onsets as a secondary timing check, and inspect the cause of material offsets. Decode frames from the actual MP4 at every key scene/phrase, rather than relying solely on pre-encoding screenshots. Check visible motion at multiple times within scenes as well as text layout.

Keep a short internal build QA note with the voice/sample choice, alignment method, checked playback positions, and remaining limitations. If playback/listening cannot be checked, explicitly mark voice quality and synchronization unverified. If desynchronization is found, repair the timeline and export again; do not deliver it as finished. These checks require media generation and playback capabilities; instructions alone cannot certify an unrendered artifact.
