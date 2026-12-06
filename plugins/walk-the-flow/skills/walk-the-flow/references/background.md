# Background gathering

Read this when the supplied material lacks context needed by the audience, or sources disagree. Search to answer a specific missing question; do not collect documentation for its own sake.

## Agree sources before searching

Follow the opening exchange in SKILL.md before retrieval. Ask for user-supplied resources first unless they are already provided or the user delegated discovery. If none exist, state that accurate explanation needs context and that searching code may consume substantial tokens; get the user's choice before fallback discovery.

Use this order within the agreed scope: conversation and supplied resources → linked ticket/epic and documentation → available curated context/search providers → narrow code inspection as the last resort for missing background. A workspace may independently require a context-provider pull; follow its instructions and explain that requirement, but do not treat it as permission for a broad code scan.

For code verification, inspect the actual agreed diff and targeted definitions/callers. Start with filenames and focused searches instead of dumping whole modules. If finding missing context requires expanding from a named area to a broader repository search, state what is missing and ask before expanding. Reuse inspected sources across follow-ups. Report which areas were inspected and material gaps briefly; do not claim exhaustive coverage.

## Select sources by the claim

| Missing information | Useful sources, when accessible |
|---|---|
| Problem, users, intended outcome, acceptance criteria | Ticket, parent epic, product brief, linked requirements, relevant conversation |
| Earlier decisions and constraints | Design document, ADR, runbook, related PR, curated context store |
| Implemented behavior | Actual diff at the relevant revision, surrounding code, direct callers, relevant tests |
| Runtime behavior or measured impact | Existing runtime evidence, experiment report, metric definition and underlying query |

No source proves every kind of claim. A test definition shows intended coverage; a recorded test run shows that it passed in that run. A source change does not prove deployment. A proposal or curated summary does not prove the current implementation. Use the system of record appropriate to the claim and follow repository-specific source-of-truth instructions.

Read the ticket and linked parent context when accessible and relevant. Then use focused searches for the remaining gap, such as a requirement, decision identifier, or component name. Inspect the matching source itself, including its date, status, scope, and revision; a search snippet is not sufficient evidence. Follow additional links only when needed to answer the question.

For a reviewer, gather enough purpose and acceptance criteria to assess the change. For a familiar author, avoid repeating known history. For a PM, prioritize user outcomes and translate constraints into product consequences.

## Optional context stores

Discover the current repository's instructions and available integrations. If a context-gathering skill exists, read and follow its current workflow instead of copying its endpoints, credentials, transport, retrieval rules, or reporting requirements into Walk the Flow. Reuse context already loaded for the same task when still applicable. Repository instructions may require a pull even when the supplied context seems sufficient.

Use a connected knowledge base, repository docs, ADRs, issue trackers, or document search when available. If no integration is installed, work from the material the user shared.

For a curated store, keep material that answers a concrete missing question. Check whether it is a current contract, historical rationale, draft, or deprecated guidance. Cite the actual document or atom locator. Context may explain why code exists; it does not replace checking what the code does.

If a source is unavailable, report the relevant limitation briefly and continue with accessible evidence. Do not claim that an inaccessible store has no documentation, repeatedly retry unavailable services, or imply that background was verified. Follow applicable provider instructions for any required retry or discrepancy handling.

## Reconcile and stop

When simplifying an investigation, match each central causal statement to the specific source passage and its certainty before writing narration or drawing a flow. Preserve who acts, what event starts or ends a limit, which phases it covers, and whether it resets. For timing problems, a read-idle timeout, a whole-operation deadline, and a combined-response cutoff are different mechanisms. Use a small event timeline when useful; do not move a timer boundary or turn a possible delay into an established cause to shorten the explanation.

Treat a source's ranked fixes, mitigations, and experiments as distinct proposals unless it explicitly combines or adopts them. If solutions are outside the request, omit them. If asked about the intended change, use the user's clarified scope and identify the matching proposal; a longer option list does not override that scope. State a material mismatch rather than silently blending the user's correction and the document. Keep mechanism evidence separate from evidence that a proposal fixes the observed incident.

When a material discrepancy exists, distinguish the two statements and their sources: for example, “The design proposes an immediate update; this revision updates it on the next scheduled run.” Check whether differing dates, scope, or revisions resolve it. If they do not, preserve the uncertainty and identify the decision it affects. Do not silently pick the more convenient source or assume an unrecorded design change.

Stop once the explanation's central claims are supported and unresolved gaps are stated. Ask for missing input only if it prevents a useful, accurate explanation. Do not invent supporting context to make the story feel complete.
