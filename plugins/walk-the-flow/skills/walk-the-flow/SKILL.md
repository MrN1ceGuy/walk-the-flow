---
name: walk-the-flow
description: Explain a PR, component, code change, funnel, design, ticket, epic, or investigation for a specific audience. Code simplification traces real class and function calls before and after a PR or through a component as it exists today. For a bare or repeated “simplify this PR,” collect the missing focus, format, depth, and audience choices before opening the source. Resume from submitted answers or explicit delegation. Then explain the work with a concrete example in text, a diagram, slides, or a narrated video. Explaining code does not authorize refactoring it.
---

# Walk the Flow

When the user gives feedback on Walk the Flow, use the linked chat or artifact to improve the skill. Create a replacement artifact only when requested.

## Start a new explanation

At every request, including a retry, check which choices the user actually submitted or explicitly delegated for this explanation. “Simplify this PR” and a URL identify the source. A bare link leaves focus, format, depth, and audience open. The deliverable is an explanation for the user. Rewriting the PR description or changing the code requires a request for that work.

**Ask through the host’s interactive choice picker when one is available in the current mode.** In Codex, call `request_user_input_async` when exposed, or `request_user_input` in a mode that supports it. In Claude Code use `AskUserQuestion` when available. Supply actual selectable options for every choice that has known answers. A printed list makes the user type. Use a short numbered chat menu only if the host lacks a usable picker or the call fails.

For a bare PR link or a named component, collect missing choices using the picker’s supported limits. Batch questions across picker calls when needed.

- **Focus** — Offer **Business impact**, **Technical overview**, and **Code simplification** (“trace the actual classes, functions, and calls”). Focus can be combined with any format or depth. A request for code simplification, callers/callees, or a walkthrough of a component’s implementation selects the code focus directly. Carry it through follow-ups. When the user delegates focus, apply the audience default.
- **Format:** offer **Text**, **Text + animation**, **Diagram**, **Presentation**, and **Narrated video**. **Text + animation** means a written explanation with an embedded silent stick-figure animation. Allow combinations through multi-select where available. On single-select surfaces, include **Text + diagram** and offer the combination **Text + animation + diagram** among the additional formats so common choices can be made without typing. For a four-option picker, use **Text**, **Text + animation**, **Diagram**, **More formats**. Describe the last option as “Narrated video, presentation, or combinations.” If selected, open the remaining choices with video and slides individually selectable. Preserve earlier selections. On smaller pickers, reserve one slot for the next page until all formats are reachable.
- **Depth:** **Bottom line** (quick takeaway and example) or **Keep it simple** (background and worked example).
- **Audience and familiarity:** offer common roles such as reviewer, author/designer, or product manager, and familiarity choices such as new to this area, familiar with the system, or familiar with the change. Split these fields across picker calls when the host limits the number of questions. Reuse any answer already given and keep optional background links free-form.

Use answers from a submitted picker or the user's own words. An asynchronous “accepted” receipt means the picker was sent. Wait for the user's answers. A preselected option, permission to use tools, or elapsed time supplies no choice.

**Dismissed or interrupted picker.** If the host reports “Declined to answer,” a rejection, cancellation, interruption, or an empty result, retain only previously submitted answers. Stop that turn and wait. If the user later repeats the request or URL with choices still open, reopen the picker for the missing choices before reading the source or drafting, even after a command such as `/model`. On retry, start with a single format question if format is missing, then ask for remaining choices. If the user reports that the picker is invisible or unavailable, offer the choices as a compact chat menu. Respect a request to stop. “You choose” or “use defaults” explicitly delegates the choices in scope.

Adapt the questions to what the user already said. When focus is clear, ask only for remaining material choices. For an otherwise fully specified general explanation, use the audience default. A stated runtime sets the duration. Ask about depth if it remains open. If the user provides only some answers, keep them and ask just for what is still missing. If they explicitly delegate a choice, use judgment for that choice. Carry agreed choices through follow-ups to the same explanation.

While waiting, leave the PR link unopened and the diff unread. Defer searches, Git commands, background retrieval, delegating research, and all drafting or rendering. If a higher-priority workspace instruction explicitly requires a preliminary context pull at this point, perform only that pull, disclose it briefly, then ask and wait. The pull cannot supply the user's choices.

If the source itself is missing, ask for the PR, component, ticket, design, or other material in the opening exchange. A repository path or symbol is enough for a component walkthrough when it identifies the operation. If the supplied material leaves an important gap, explain what is missing and offer to search documentation first and code as a last resort. Mention that a broad scan may consume substantial tokens. Wait for the user's choice unless they already authorized that search.

## After the user answers

Once the material choices are answered or explicitly delegated, read [the explanation workflow](references/explanation.md) and proceed directly. It covers audience, depth, source verification, matched PR examples, funnel branches, and delivery checks. For example, “Give me the bottom line in text for a reviewer familiar with this code, using the attached diff” is ready to explain.

**End with what happens.** In every format, follow the example to its result and stop there. For a PR, show how the same input turns out before and after. For an issue, end on its effect. Leave out open questions, next steps, review checklists, and test, rollout, or production verification status unless the user asks about them. If a condition changes the outcome, explain it at that step.

For **Code simplification**, follow [the code-flow walkthrough](references/code-flow.md). A PR traces the same input through both revisions. A standalone component traces its current paths. Include the [clickable source inspector](references/source-inspector.md) on the walkthrough page so readers can open a step’s actual code, jump to a callee, and return to its callers. Honor explicit text-only or no-HTML requests with source links where available.

Use the requested medium. Follow [background gathering](references/background.md) when more context is needed, [output formats](references/formats.md) for the selected medium, and [video quality](references/video-quality.md) for narration, voice options, animation, and synchronized captions. For **Text + animation**, follow the [short text guidance](references/formats.md#short-text) and deliver the written example with its playable silent animation. Selecting **Text** or **Text + diagram** alone leaves animation off. An explicit request for a stick animation in free text also selects it. The core workflow is portable and requires no proprietary service.

For narrated MP4s, write a storyboard and use the [bundled video renderer](references/video-renderer.md) as the default in both hosts. Reuse it for revisions. The agent supplies the verified example and narration. The renderer handles the media pipeline.

**Deliver a browser page with every visual explanation.** On the first response that delivers an animation, diagram, video, presentation, or other browser-viewable content, save an actual local HTML page in the project folder and lead with a link or full path to it. This applies to Claude Code, Codex, and follow-up visuals, even when inline previews work. Put all visuals requested together and their worked example on one page. An existing HTML artifact that already displays the full request satisfies this step. For other outputs, run the [browser page command](references/formats.md#browser-page-for-visuals) after rendering. Preserve the original requested files. Plain text alone needs no page. Honor an explicit request to skip HTML.

**When the HTML page is ready**, share its link and immediately ask “Open this page in your default browser now?” Use the host’s interactive picker with **Open in browser** and **Just the link**, or ask in chat if the picker is unavailable. Open the exact delivered page only on an explicit yes. A dismissal or unanswered picker leaves the link available. Honor an opening preference already stated for this delivery.

In narration, say acronyms the way the audience uses them. When a term is spoken letter by letter, voice the letters together at conversational pace within the sentence. For a term spoken as a word, use its usual word pronunciation.

## Save artifacts together

After intake, use [the directory helper](scripts/artifact_dir.py) from the installed skill for every format. It prints and creates one folder per subject under `~/Documents/wtf-artifacts` by default. Resolve the folder again for follow-ups, even in another chat or checkout.

- For a PR, run `python3 scripts/artifact_dir.py --pr "<PR URL>"`. The host, repository, and PR number identify the folder across formats and title changes. For a local PR comparison supplied as two revisions without a PR URL, use `--project` with a stable repository and branch or topic key. Reuse that key when the reviewed head changes.
- For a ticket, design, funnel, or investigation, use `--project <stable-key>`, for example `acme-orders-142`. Use a source identifier when available. For a topic without one, reuse its existing folder key or choose a short descriptive key.
- When the user says “always save Walk the Flow artifacts in …”, run `--set-root "<absolute path>"` on its own. Both hosts read this preference. For “use this folder for this explanation”, pass `--root "<absolute path>"` with the subject. Keep that override for its follow-ups. Use the default without adding an intake question.

Save each deliverable in the returned folder, including written explanations as Markdown, diagrams, slides, videos, voice samples, and any accompanying captions or transcripts. Keep HTML and the assets it references together using relative links. Give different formats distinct filenames and preserve earlier versions when producing revisions. Disposable render files can stay in temporary storage. Verify and link the saved files from their final locations, alongside any inline presentation. Apply the host's normal write permissions to the selected destination.
