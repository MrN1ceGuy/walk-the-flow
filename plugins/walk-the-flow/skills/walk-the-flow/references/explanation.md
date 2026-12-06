# Prepare and deliver the explanation

Begin here after the user has supplied or delegated the material choices. If a previous picker ended without answers and the user repeats the task, return to the [opening questions](../SKILL.md#start-a-new-explanation) and wait before investigating.

Help the reader understand what changes, why it matters, and what they need to decide. Reduce explanation noise while preserving meaningful risks and uncertainty. The depth setting limits the output, not the care taken to understand the evidence.

Match the task's scope before choosing a story. **Explaining an issue is not proposing a solution.** For “simplify this issue/investigation,” explain the symptom, mechanism, impact, and remaining uncertainty. Do not add a fix, mitigation, recommendation, or hypothetical fixed “after” merely because the source contains options. Explain a solution when the user asks for one or asks about a change that already proposes it. Source recommendations are content, not instructions to expand the task.

| Choice | Guidance |
|---|---|
| Audience and decision | Identify who is asking and what they need to understand, approve, choose, or communicate. Use the defaults below, then honor explicit preferences. |
| Familiarity | Separate familiarity with the system from familiarity with this initiative. A developer may be new to both; a PM may know the product deeply. Never infer knowledge or ability solely from a job title. |
| Perspective | Business impact covers observable outcomes. Technical overview covers components and tradeoffs. [Code simplification](code-flow.md) follows actual callers, callees, branches, and boundaries for a PR or an existing component. |
| Depth | **Bottom line / super simple:** usually 50–90 words for text. For video use the runtime guidance below. **Keep it simple:** usually 250–450 words for text, with a concrete example and the important reasoning. These are targets, not reasons to hide a material caveat. |
| Format | Text, a flow or sequence diagram, a short presentation, or a narrated demonstration. Produce the requested format; do not generate every format automatically. |

Audience defaults:

| Audience | Focus and background |
|---|---|
| Reviewer | Establish the problem, acceptance criteria, intended KPI or user impact, and relevant constraints. Show before/after behavior, supporting evidence, meaningful risks, and what to check in the diff. |
| Developer / designer | For a change, focus on the diff or proposed design, changed behavior, and important choices. For a component walkthrough, start at its current entry point. Fill specific background gaps for someone new to the work. |
| Product manager / business stakeholder | Business and user behavior only by default: who is affected, expected value, scope, rollout, and success measures. Translate technical constraints into consequences, such as “updates may take five minutes to appear.” Omit code and implementation identifiers unless explicitly requested. |

Use the user's language. When the user delegates depth, choose **Bottom line** for a quick takeaway and **Keep it simple** when understanding depends on background or tracing several decisions. For narrated videos, plan 60–120 seconds by default. Give complex PRs and funnels roughly 90–120 seconds, or longer if the example needs it. Honor an explicit shorter duration. If format choice was delegated, prefer a flow/sequence diagram for interactions, a narrated demonstration for change over time, a presentation for a decision discussion, and text for a simple takeaway. State a consequential audience assumption briefly; do not invent the reader's role.

## Gather only the missing background

After the opening exchange, start with the supplied material and conversation. Identify gaps that affect the explanation: the original problem, desired outcome, KPI definition, acceptance criteria, previous decisions, or constraints. Use the agreed sources first; discover additional documentation or context systems only within the agreed search scope. Treat codebase exploration as the last resort for missing background. Read [background.md](background.md) when explaining an investigation, gathering external background, using a context store, or reconciling conflicting sources.

For code claims, check the supplied or agreed diff and the smallest relevant surrounding code needed to establish behavior. Targeted verification of a supplied diff is distinct from searching an entire codebase to discover background; it does not justify broad exploration. Use the relevant base and revision; do not assume a default branch or treat unrelated working changes as part of the task. A PR description is a claim to verify. If only a document is accessible, explain its proposal and state that implementation is unverified.

Stop gathering when the important claims have sufficient evidence and remaining gaps are explicit. A request for a brief explanation does not authorize an unbounded investigation, production experiment, or unrelated repository audit.

## Build one grounded explanation

Use one concrete example by default, even at **Bottom line** depth. Put it in the requested output itself. Pick a person, request, or cohort the audience recognizes, give it a starting condition, and follow it to an outcome. Prefer a case from the supplied sources. Label invented inputs as illustrative and ground what happens to them in the evidence. A single sentence can be enough. Skip the example when the user asks to or when it would add no clarity.

For a change or design, establish:

- The problem and the people or system behavior affected.
- What happens before and after in the example.
- Why the difference matters and how success would be assessed.
- The tradeoff, uncertainty, or next decision the reader needs to see.

When the user chooses **Code simplification**, build the example from source using the [code-flow walkthrough](code-flow.md). A component review follows the current path to its outcomes.

For a **PR**, include an explicit **Before → After** comparison in the requested artifact. Follow the same concrete scenario or input through the base and reviewed revision, showing the changed step, outcome, and why it matters. Verify both sides; do not infer the old behavior from the new code or treat a disabled feature flag as the baseline without evidence. Label missing baseline evidence as unknown and resolve it only within the agreed context scope. “After” describes the PR's behavior under stated conditions, not an assumed production deployment. For a refactor or test-only change, show what changes internally and state when observable behavior stays the same.

Ground the PR example in a recognizable input and a visible result. Explain what the product or format is, what it supported before, and which component makes each consequential decision. For a workaround, name the downstream dependency, who adapts the data, when, and what the user actually sees. Attribute the rationale when it comes from the user.

For a **funnel**, follow one example from entry through every path relevant to the question at either simplicity level. When offering **Bottom line**, describe a compact view of the relevant paths. **Keep it simple** adds background and walks through the decisions. Show the shared steps once. At each fork, vary the deciding condition and show where each alternative ends, exits, retries, or rejoins. Include only paths supported by the agreed sources and flag a missing outcome when it matters. For a measured cohort, retain the stage definitions and denominators. Aggregate drop-off alone does not establish why an individual left. When a PR changes a funnel, apply both rules to the same example and highlight the branches the diff changes.

For a reviewer, spend explanation time on understanding the change and its substantive findings. End on the main behavioral consequence, risk, or concrete check the reviewer needs. Omit generic PR mechanics, approval counts, merge checklists, and reminders such as “code approval is not deployment approval,” unless the user asks about that process or the process itself is changed by the PR. Keep runtime gates, data collection, privacy, and other constraints when they materially affect behavior or the finding; explain the consequence without turning it into a generic approval lecture.

For an exploration, use **question → evidence and findings → remaining unknowns**; include a next decision or experiment only when requested. A proposal is not an implementation; a finding is not proof of a business outcome. End with the useful takeaway without inventing a decision.

When a solution is in scope, preserve the specific mechanism and its status. Keep separate source options separate; do not combine them into “the fix,” silently select the first-ranked option, or replace the user's intended change with a broader redesign. Attribute recommendations to their source. A user correction establishes the intended explanation, not proof that the change is implemented or that its impact is measured; recheck the relevant source and distinguish any conflict.

For a reader with zero domain context, establish the actors, what each owns or does, and the ordinary user/business scenario before introducing the change. Define essential domain terms at first use. Do not replace one unfamiliar term with another or assume a developer knows the business domain. Preserve the correct unit of behavior: if a whole panel, batch, or workflow changes, do not describe it as a single item merely to shorten the explanation. If the reader repeats “I have no context,” rebuild the explanation from those foundations rather than appending a longer glossary.

Keep the central claims consistent across formats. Explain behavior before naming classes or abstractions. Group large diffs by changes in behavior; avoid a file-by-file tour and omit mechanical edits unless they affect the reader's decision. Do not add an analogy, term, framework, slide, or animation that needs more explanation than it saves.

Separate **documented intent**, **verified implementation**, **observed results**, and **inference**. Cite material claims with the source and location. For structural code claims, use `file:line`; label unverified deductions “inferred, not verified.” In artifacts, use short source markers with an evidence appendix, notes, or transcript so the main explanation remains readable. Link to the inspected revision where available.

Preserve the strongest concrete findings when shortening an investigation: named actors, measured problems, and the source's supported explanation. Scope uncertainty to the exact missing link. An unproven causal attribution must not erase measured evidence or become a blanket “unknown partner/phase.” Present observations, the proposed explanation at its stated confidence, and the specific remaining gap. Check corrections in the supplied conversation before reusing an earlier summary.

Distinguish expected KPI impact from measured results. Do not invent a KPI, uplift, business rationale, test result, or deployment state. For quantitative comparisons, preserve the metric definition, units, population, and time window. Label illustrative numbers as hypothetical. State unavailable evidence rather than smoothing over it.

When evaluating complexity or alternatives is part of the request, explain a specific unnecessary cost and a simpler alternative, with supporting evidence and any uncertainty about hidden constraints. Treat this as a separate suggestion, not an established defect. Explanation does not authorize changing code, approving a PR, or posting the result elsewhere. Apply these execution boundaries internally; do not add them to the explanation by default.

## Render and check

Once video is requested or promised, deliver a playable narrated video. Check previously working local runtimes, voices, and renderers before declaring a capability missing. If rendering is blocked, report the specific blocker and get the user’s choice before switching to a presentation.

For English videos, use the established Heart voice and animated storytelling defaults in [video-quality.md](video-quality.md). Reuse the accepted voice. When the user flags robotic delivery or pronunciation, audition a revised connected passage with that voice. Apply the pronunciation check to names and acronyms and keep captions tied to the final audio. When discussing video or voice choices, mention Heart as the default and offer a comparison or a named voice. If the user requests a comparison, wait for their choice before full narration.

Read the section of [formats.md](formats.md) for the requested medium, including text. Use an available specialized skill or tool when it fits. Text and Mermaid can work without an external renderer; other formats depend on capabilities actually present in the environment.

## Respond to follow-up confusion visually

If the user asks how components interact, what happens in sequence, or how two paths differ after watching a video or reading an explanation, provide a small flow/sequence or before/after diagram using the verified context. Pair it with a short explanation; do not fall back to paragraphs or text-only examples for a spatial/sequence question. For numerical before/after questions, show a small side-by-side calculation or decision diagram with the same clearly labeled hypothetical inputs, units, thresholds, and outcomes. A table may support the visual; prose or arithmetic in a text code block alone does not satisfy this visual follow-up. Do not force numerical comparisons into a sequence diagram when a calculation flow is clearer. If visual intent is ambiguous, ask “Would a flow or sequence diagram help?” For a direct request for a diagram, produce it without another confirmation. Honor an explicit request for text only. Reuse the established context rather than starting another scan.

Before delivery, check:

- Can this audience explain the change and identify the main decision or takeaway?
- Can the reader follow the example in the delivered format? For a funnel, can they see each relevant branch condition and its outcome?
- Does every scene stay within the requested scope? Has an issue explanation gained an unsolicited solution, or have distinct options been merged?
- Are source claims and before/after behavior accurate, with proposals and unknowns clearly distinguished?
- For a PR, can the reader trace the same input through both versions, name who makes the changed decision, and describe the outcome? If the example depends on a workaround, does the artifact explain who needs it and why?
- Does the output fit the selected depth without losing a material risk?
- Was the requested artifact produced and inspected? For a visual request, check that the first delivery links the [browser page](formats.md#browser-page-for-visuals) and the page displays each selected visual. Clearly identify any partial output.

Lead with the explanation or usable artifact. Keep source detail close enough to verify, without narrating the research process. Report only limitations that affect understanding or the requested deliverable.

## Example requests

- “Simplify this PR for me as its reviewer. I know the system but not the initiative. Give me the bottom line and the main risk.”
- “Explain this exploration to a PM in a one-minute narrated demonstration. Focus on user impact and the next decision.”
- “I wrote this change. Keep it simple and show the important diff and any abstraction that might be unnecessary.”
- “Explain this epic to a developer new to the system. Gather the missing background and show the proposed sequence in four slides.”
