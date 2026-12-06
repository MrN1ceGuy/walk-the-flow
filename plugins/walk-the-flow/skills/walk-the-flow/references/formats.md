# Output formats

Read only the section for the requested format. Start from the same grounded explanation; the format changes its presentation, not its claims. The requested duration, slide count, language, or file type takes precedence over defaults.

For an issue-only explanation, use symptom → mechanism → consequence → remaining uncertainty. Do not add a solution slide, repaired-flow diagram, or fix scene. The PR before/after requirement applies to explaining an actual PR change, not to inventing a future state for an investigation.

Carry the example into the medium. In text, use a short walkthrough or a condition/outcome table. In a diagram, label the example input, arrows at each decision, and outcomes. In slides, keep the case visible as the paths unfold. In video, animate the shared steps once, then replay from each relevant fork with the changed condition visible.

For example, suppose a fictional expense PR raises the automatic approval limit from $50 to $100. Follow the **same $75 claim with a receipt** through both versions. Before, it goes to a manager. After, it is approved automatically. In this fictional funnel, a missing receipt returns the claim for completion and resubmission. An amount over the applicable limit goes to a manager who can approve or decline it. Label the branch conditions so viewers can trace each alternative from the same starting point.

## Browser page for visuals

For a code walkthrough, include the [source inspector](source-inspector.md) in the same page using the page builder’s `--code-flow` and `--repo` options. The inspector itself can be the only visual.

After rendering the selected formats, assemble the page in the folder returned by `artifact_dir.py`. Run this once per delivery, including single diagrams and visual follow-ups. A standalone HTML diagram, interactive explanation, or HTML deck already satisfies a single-format request. For a combined request, give the reader one page containing the written explanation and all selected media.

```sh
python3 scripts/render_page.py --out "$project_dir" --title "Expense approval" \
  --section "Before" 'The same $75 claim goes to a manager.' \
  --section "After" "The system approves the claim automatically." \
  --media "The claim moving between reviewers" animation.gif \
  --media "Before and after approval paths" diagram.svg \
  --media "Narrated walkthrough" walkthrough.mp4
```

Use only the requested media, in reading order. For longer text, pass an authored HTML fragment with `--body-html` so background, examples, and citations are readable on the page. Use `--download "PowerPoint" slides.pptx` or similar for companion originals. The helper embeds local images, GIFs, MP4s, audio, PDFs, and interactive HTML using relative paths. For Mermaid, render SVG or PNG, or draw the verified flow directly in local SVG or HTML/CSS. For a native slide deck, embed exported slides or a PDF preview and link the original. Keep the page usable offline.

Use headless or background inspection where available to check the saved page, including its media after a reload. Then share the actual page link (full local path in a terminal) and offer the [browser choice](../SKILL.md#after-the-user-answers) immediately. Ask once for the assembled page, including when the deliverable is already standalone HTML. With an asynchronous picker, wait for a submitted answer before launching. **Just the link** completes delivery with the saved link.

When the user chooses **Open in browser** or has already asked to open this page, launch its exact saved revision through the system default browser. Use the absolute path you delivered as `page_path` in this example.

```sh
python3 - "$page_path" <<'PY'
from pathlib import Path
import sys
import webbrowser

page = Path(sys.argv[1]).resolve(strict=True)
if not webbrowser.open_new_tab(page.as_uri()):
    sys.exit("The default browser could not be launched.")
PY
```

Use the host’s normal desktop launch permissions. If launching fails or the host has no desktop session, give the user the saved page link and explain the limitation.

## Short text

Lead with the change or finding and why it matters. Work the example into the explanation. For a PR, make Before and After explicit. Finish with the material risk, unknown, or takeaway. Put compact citations beside claims or in a short evidence section. Do not repeat the explanation in a trailing summary.

**Text** delivers prose. **Text + diagram** adds the requested diagram. Include a silent stick-figure animation only when the user chooses **Text + animation** or explicitly requests motion, including alongside a diagram. Keep the explanation readable independently.

For **Text + animation**, put the playable animation directly after the worked example with descriptive alt text. Animate the same input, actors, and outcome. For a PR, replay it through Before and After. A still frame, Mermaid diagram, or description of the intended scene leaves the animation undelivered. If the user also requested a diagram, deliver both.

Use [Stick Scene](#optional-stick-figure-scenes) when available. For a simple handoff or before/after replay, the skill also ships [a silent GIF renderer](../scripts/render_text_scene.py) that works with Python and Pillow 10.1 or newer. With an installed Python that has Pillow, run `python3 scripts/render_text_scene.py scene.json "<project folder>/animation.gif"` from the skill directory. Use the [same project folder](../SKILL.md#save-artifacts-together) as the written example. Here is a complete illustrative input:

```json
{
  "item": "$75 expense claim",
  "actors": ["Employee", "Expense system", "Manager"],
  "paths": [
    {"label": "Before", "route": ["Employee", "Expense system", "Manager"], "outcome": "The manager reviews the claim."},
    {"label": "After", "route": ["Employee", "Expense system"], "outcome": "The system approves the same claim."}
  ]
}
```

Check that distinct frames show the handoff and its outcome. Embed the actual GIF on the browser page with the written example. Also use an inline preview when the host supports it. If the scene cannot be rendered with the available tools, deliver the written portion and state the specific blocker.

## Flow and sequence diagrams

- Use a **flow diagram** for decisions, branching, and data movement; use a **sequence diagram** when order and interactions between participants are the point.
- Prefer Mermaid for a small static engineering diagram unless the user requests another format. Give nodes stable IDs and plain-language labels. Aim for 4–7 visible concepts; split only when it improves understanding.
- For a PR, show labeled Before and After paths with the same scenario and comparable outcomes. Otherwise show before/after when the difference is the message, or annotate the changed step. Label proposed flows explicitly and distinguish unverified paths from implemented ones.
- Use business actors and observable actions for a PM. Introduce component or class names for technical audiences only when useful.
- Associate structural relationships with evidence in a caption or nearby numbered source list. Do not invent services or synchronous/asynchronous behavior to make a diagram convenient.
- Inspect the diagram in the local browser page. Verify labels, arrows, ordering, and readability. If the preferred renderer is unavailable, use local SVG or HTML/CSS to show the flow. Label any remaining rendering blocker when delivering partial output.

## Short presentation

For **Bottom line**, aim for 1–2 slides. For **Keep it simple**, aim for 3–5 slides. Use fewer if sufficient; the user may request a different length. A useful shape is problem and impact, before/after, evidence and tradeoff, then the decision or next step. Omit slides with no material content.

Use one message per slide, assertion-style titles, readable text, and a concrete scenario or diagram. For a PR, include a visible Before/After comparison on one slide or matched consecutive slides. Use business behavior and consequences for PM slides by default. An explicitly selected code focus uses the actual symbols. Put source locators and technical supporting detail in notes or an evidence appendix. Label expected outcomes and proposed behavior visibly, not only in notes.

Discover and use the environment's available presentation skill or authoring tools. Read their instructions and honor the requested file type and destination. If none exist, a small local HTML slide deck is a valid alternative when no incompatible format was requested; otherwise deliver a clearly labeled outline and explain the missing renderer. Never relabel an outline as a generated presentation file.

Render or preview every slide before delivery. Check overflow, contrast, source readability, and consistency with the verified explanation. Supply the actual artifact and distinguish any inspection that could not be completed.

## Narrated demonstration / short video

For a narrated MP4, use the [bundled storyboard renderer](video-renderer.md). Use a different renderer when the user requests another medium or an essential visual cannot be expressed by its handoffs, decisions, or animated quantities.

Plan 60–120 seconds for a narrated video by default. For a complex PR or funnel, start near 90–120 seconds and extend if needed to tell the story clearly. A specifically requested short runtime takes precedence. Use time for background, a worked example, and meaningful branches. Remove padding on simple topics.

Before synthesis, read the script as a viewer new to the domain. For a PR, it should answer what already worked, which actor made the old decision, what the same concrete input does in the revised flow, and why a surprising step exists. Show **Before** and **After** with the same recognizable request, item, or person on screen. Follow it to an observable outcome in each version. Show where the relevant alternatives end or rejoin. A pair of labels over generic process boxes is insufficient. End on the impact or substantive finding. For an exploration, follow the observed mechanism, its consequence, and any remaining uncertainty.

For all narrated output, read and apply [video-quality.md](video-quality.md) before generating the full narration. It defines the preferred Heart voice, animated storytelling style, voice audition rules, audio-derived caption alignment, and final export checks. Use that established style for new videos unless the user asks for a different one. Write concise narration and synchronize each visual change to its explanation. Use captions or a transcript, large labels, and meaningful movement. Avoid reading code aloud for a business audience. Keep source references in the transcript, accompanying evidence, or an end frame. Put qualifications that change the conclusion in the narration itself.

### Optional Narrated Explainer integration

[Narrated Explainer by ohade](https://github.com/ohade/narrated-explainer) is a candidate renderer, not a core dependency. Its repository documents an agent skill, narrated HTML, and MP4 export. Check the installed version and current upstream documentation before using its commands; do not assume it is installed or compatible merely because it is named here.

If its `narrated-explainer` skill is available, read its `SKILL.md` and follow its authoring and verification workflow, supplying the grounded explanation as content. If only its CLI is installed, inspect its help and current authoring documentation; `explainer doctor` is the documented readiness check. The documented workflow uses a story and scene, then `explainer narrate`, `build`, `check`, `snapshots`, and `video` for MP4 output. Exact schemas and command details belong to that project's documentation, not this skill.

When the renderer is missing, use another available renderer that meets the request or identify the missing capability. A request for a finished video should lead to an actual video whenever available capabilities permit it. If setup is needed, inspect the current setup instructions and explain the concrete dependency requirements; proceed within existing authorization and environment rules. Do not introduce an unconditional approval gate or silently install a toolchain during unrelated text or diagram work.

Until rendering is possible, a script and storyboard are useful partial deliverables, clearly labeled as such. Do not claim that a narrated video was produced, checked, or playable. HTML playback is not an MP4; a silent animation is not a narrated video. Honor the requested deliverable.

### Verify the media

Inspect representative frames and every key scene, verify labels and transitions, and perform the audio and caption checks in video-quality.md against the final exported artifact. A matching transcript alone does not prove synchronization or natural delivery. Check duration, clipping, playback, and readability. Report any unverified audio or playback aspect. Return the actual local media or supported preview, with concise supporting evidence.

## Optional stick-figure scenes

Use a stick-figure scene when someone handing over, waiting for, or changing something makes the example easier to follow, or when the user asks for this style. For the expense PR above, keep the same employee and $75 receipt on screen. Before, the receipt reaches a manager. After, the same receipt receives automatic approval. Show who or what makes that decision. Use a labeled flow for branches the scene cannot make clear.

The optional [Stick Scene skill](https://github.com/nilbuild/stick-scene) supplies the drawing runtime, scene templates, and visual checks. When available as a skill or checkout, use its scene-authoring guidance with Walk the Flow’s verified example. Keep the agreed source scope and produce the user’s requested artifact. No extra style question is needed when the user has delegated visual choices. If the runtime is unavailable, an ordinary Walk the Flow video can use its existing renderer.

For narrated output, time the action to the finished voice track. Choose the cue where the handoff starts and the cue where the result appears. Use an idle scene and seek it for each playback or export timestamp. At the tested revision, `STICK.at(element, {u, t, n: 0})` draws a specified action fraction (`u`, 0–1) with scene-local elapsed seconds (`t`). Map the cue times to the corresponding action poses, then hold the visible outcome through the takeaway. In HTML, use the audio clock and respect reduced motion. For MP4, composite the frames and captions and mux the same aligned audio. Check an intermediate pose, the outcome, and a backward seek before export. [Runtime API](https://github.com/nilbuild/stick-scene/blob/ca84311177a020c2dff7dfd9cb2e7b786288c1ab/runtime/stick.js#L1278-L1311)

When packaging upstream code, include its copyright and license notice. [Upstream MIT license](https://github.com/nilbuild/stick-scene/blob/ca84311177a020c2dff7dfd9cb2e7b786288c1ab/LICENSE)

## Multiple requested formats

Reuse the verified before/after scenario, terminology, uncertainty, and evidence. Adapt density to each medium rather than copying prose onto slides or reading a diff aloud. Assemble the selected formats on the shared browser page and identify any partial output separately.
