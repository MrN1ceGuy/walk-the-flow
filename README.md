# Walk the Flow [WTF]

**Walk the Flow** is a skill for Claude Code and Codex. Give it a funnel, a PR, or a design and it follows one example from start to finish. See where a user drops out, which function makes the decision, or how the same input behaves before and after a change.

For example, suppose a PR raises the automatic expense approval limit from $50 to $100. What happens to a $75 receipt? Before the change, a manager reviews it. After the change, the expense system approves the same receipt automatically. That example can become a short written explanation for a PM, an interactive call flow for a reviewer, or a narrated video. The [example storyboard](plugins/walk-the-flow/skills/walk-the-flow/assets/expense-story.json) ships with the plugin.

## Install

Run the commands for your host. If you already cloned this repository, you can also pass its absolute path to the marketplace command.

### Claude Code

```sh
claude plugin marketplace add MrN1ceGuy/walk-the-flow
claude plugin install walk-the-flow@walk-the-flow-tools
```

Start a fresh session and type `/walk-the-flow:walk-the-flow` followed by your request.

### Codex

```sh
codex plugin marketplace add MrN1ceGuy/walk-the-flow
codex plugin add walk-the-flow@walk-the-flow-tools
```

Start a fresh session and ask to use Walk the Flow. In the skill picker, choose the Walk the Flow skill from the installed plugin.

## Try it

> Walk me through the checkout funnel. Take one shopper from cart to confirmation, and show where they can drop out.

Start with a link, a diff, or the name of a component in your checkout. It asks for missing choices before inspecting the source. You can also give it the choices up front.

- **For a PM** — “Give me the bottom line in text. Use the attached diff and explain what changes for the person submitting a receipt.”
- **For a reviewer** — “Trace this PR for someone new to expense approvals. Make an interactive before-and-after diagram. Let me click a step to inspect the implementation and see its callers.”
- **For a developer** — “Make a narrated video of the current expense approval flow. Follow one receipt through the automatic and manual paths. Let me hear two voice samples first.”

Choose text, text with a silent animation, a diagram, slides, or narrated video. Choose **Bottom line** for a short takeaway and example, or **Keep it simple** for background and a worked example. Provide any docs or tickets you want it to use. If more context is needed, Walk the Flow asks before expanding the search.

## Artifacts and optional video setup

The file helpers require Python 3.9 or newer. Visual explanations include an HTML page you can open in your browser.

Walk the Flow saves each subject in its own folder under `wtf-artifacts`, inside the `Documents` folder in your home directory. Typical locations for a user named `MrN1ceGuy` are shown below.

- **Windows** — `C:\Users\MrN1ceGuy\Documents\wtf-artifacts`
- **macOS** — `/Users/MrN1ceGuy/Documents/wtf-artifacts`
- **Linux** — `/home/MrN1ceGuy/Documents/wtf-artifacts`

To use a different location, tell Walk the Flow “Always save my artifacts in …” and give the full path to your preferred folder. You can use this setting to keep saving to an existing artifact folder after an upgrade. To carry over a saved root or voice pronunciations, copy any existing `artifact-root.txt` and `pronunciations.md` files into `.config/walk-the-flow` under your home directory.

The bundled video renderer uses Kokoro locally and defaults to the Heart voice. Its Python dependencies and model files are installed separately. The [video setup and voice guide](plugins/walk-the-flow/skills/walk-the-flow/references/video-renderer.md#one-time-setup) includes the setup commands and a diagnostic check. Silent stick-figure animations use Pillow 10.1 or newer.

## Credits

- [Narrated Explainer](https://github.com/ohade/narrated-explainer)
- [Stick Scene](https://github.com/nilbuild/stick-scene)

## License

Walk the Flow is released under the [MIT License](LICENSE). Optional software and separately downloaded voice models retain their upstream licenses.
