# Clickable code walkthroughs

For a code-focused explanation, make every verified method or block in the displayed call flow selectable. Deliver the source inspector in the same browser page as the worked example and any selected media. In a custom HTML diagram or its prose, link the actual symbol labels to `#impl:VIEW:SYMBOL`. For a GIF, slide deck, or video, keep the corresponding clickable steps on the companion page. With explicit text-only or no-HTML requests, use revision-specific source links where available.

After tracing the source as described in [code-flow.md](code-flow.md), describe only the inspected paths in a small JSON file. Run the bundled page builder from the installed skill directory:

```sh
python3 scripts/render_page.py --out "$project_dir" --title "Dispatch routing" \
  --code-flow flow.json --repo "$source_root"
```

Use the existing `--section`, `--body-html`, `--media`, and `--download` options to preserve the selected explanation and visuals. The inspector is rendered into the page. Its excerpts and links work offline after moving the file. A media file linked alongside it must travel with the page.

The example below describes a current component. Replace the symbols, paths, and line numbers with ones you inspected. Define a view for each side of a PR with distinct IDs such as `base` and `head` and the actual Git revisions. For a component use one view with `WORKTREE` or its inspected commit. Paths are relative to the given source root. Source text is extracted from those exact ranges during the build. Use bounded, inclusive ranges. For large methods include the signature and the decisive body or call sites. Visible line gaps mark omissions.

```json
{"views":[{"id":"current","label":"Current flow","revision":"WORKTREE",
  "symbols":[
    {"id":"submit","name":"Dispatch.submit","file":"dispatch.py","lines":[[3,4]]},
    {"id":"route","name":"route","file":"policy.py","lines":[[1,2]]}
  ],
  "calls":[{"from":"submit","to":"route","line":4,"token":"route"}]
}]}
```

Order the symbols in walkthrough order. Use optional `note` on a symbol to explain a guard, side effect, framework entry, or unknown downstream boundary. Each verified call specifies the caller's line and the exact token as it appears there. Use one-based `occurrence` for repeated identical tokens on one line. Put an optional `when` condition on an edge for branch-specific or polymorphic dispatch. Multiple verified targets of the same token appear as choices. Verify the implementation binding before adding an edge. Represent queued messages, unknown callbacks, and cross-service data handoffs as labeled boundaries unless a concrete invocation is evidenced.

Click a trace step to see its implementation with file, revision, and numbered source. Click a call in that source to jump to its target. **Called by** goes to the precise invocation in the caller. **Calls** lists the verified targets of the selected code. Both lists cover the inspected walkthrough. Switch between PR revisions to compare the same symbol ID when it exists in both. Browser Back and Forward retrace the navigation.

Before delivery, exercise a step → implementation → callee → caller-site round trip. For a PR, check a method that appears on both sides opens the right revision each time. If a source revision is inaccessible, label the specific gap and keep the successfully verified links. Never populate an unavailable revision with source from a different checkout.
