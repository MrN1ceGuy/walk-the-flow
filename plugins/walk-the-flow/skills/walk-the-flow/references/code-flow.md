# Code simplification

Help the reader follow one real input through the code. Name the entry point, the classes or modules that own each consequential step, the functions or methods they call, and the resulting return value or side effect. This is an explanation of the implementation. A request to modify it is a separate task.

## Choose the source

- **PR.** Identify the reviewed head and the baseline used by its diff (often the merge base with the target). Read the relevant source at both revisions. Name the revisions in the artifact. Trace the **same example input and conditions** down both paths. Mark exactly where a call, branch, dependency, or ordering was added, removed, moved, or replaced. For a refactor, show how the call chain changed even when the result is identical. If a path was introduced, show what the same input did at the old entry point, including an unsupported outcome when evidenced.
- **Standalone component.** Use the supplied component, file, or symbol at the requested revision, or the current working copy by default. Identify that snapshot. Show **one current flow** from its public entry point through its collaborators to the outcomes. Include each material branch and what triggers it. A before/after comparison needs two requested versions. If several unrelated entry points fit and the choice matters, ask which operation the user wants to follow.
- Start with the named source and targeted callers, callees, and wiring after intake. Follow [the background scope](background.md) for broader discovery. If a missing revision prevents comparison, ask for it before drafting. For an external dependency, end the trace at the last supported call or event.

## Trace the calls

Read each material call site and its target. Represent a step as `Caller.method → Callee.function`, with the branch condition or data passed when it explains the next step. Follow early returns, errors, retries, and fallback or success paths that matter to the operation. End each path at its return, persistence, outbound request, or other observable effect. For several changed entry points, group the paths by operation and share their common steps. Account for each materially changed architectural boundary or contract. Connect a schema, dependency, or configuration change to a path only when the evidence supports that link.

Show architecture where execution crosses a boundary. Name the owning modules, services, stores, or queues and the contract between them. Distinguish a direct call from a published event, a registered handler, and an external dependency. Verify interface dispatch through construction, binding, or registration. If only an interface or an emitted event is evidenced, stop there and mark any suggested downstream target **inferred, not verified**. Describe runtime observations only when supported by runtime evidence.

Attach a `file:line` or revision permalink to each material call edge, branch, and boundary. For an indirect call, include the wiring location as well as the call site. Keep base and head locators distinct. Use short evidence markers in crowded visuals and resolve them in the same artifact or its accompanying notes.

## Show the flow in the chosen format

At **Bottom line**, show the entry, decisive calls or fork, and outcomes. At **Keep it simple**, add the intermediate collaborators, data passed, and relevant alternate paths. Keep exact symbol names visible in both. If a guard, binding, or call site explains the change, show its few relevant source lines beside the trace. Explain what those lines do for the example.

In text, use ordered calls or two compact chains for a PR. In a sequence or flow diagram, label arrows with methods and guards and group participants by component where helpful. For slides, animation, or video, carry the same input through the real symbols on screen. Use the existing renderer and browser-page delivery rules for the chosen medium. A reader should be able to open a cited line and find the call or condition they just saw.

Build the [clickable source inspector](source-inspector.md) into every code walkthrough page. Link each displayed method or code block in the HTML flow to the corresponding revision-specific implementation. Keep the same navigable steps beside static media. Offer callers and outgoing calls backed by exact call sites, and identify the boundary when dispatch or the next implementation is unknown.
