"""Render selected, revision-scoped source excerpts and their verified call sites."""

from collections import defaultdict
from dataclasses import dataclass, field
from html import escape
import json
from pathlib import Path, PurePosixPath
import re
from string import Template
import subprocess


def require_text(data, key):
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Expected nonempty text for {key!r}.")
    return value


def identifier(data):
    value = require_text(data, "id")
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", value):
        raise ValueError(f"Invalid inspector ID {value!r}. Use letters, digits, hyphens or underscores.")
    return value


def objects(data, key, required=True):
    items = data.get(key, [])
    if not isinstance(items, list) or not all(isinstance(i, dict) for i in items) or (required and not items):
        raise ValueError(f"Expected {'a nonempty list' if required else 'a list'} of objects for {key!r}.")
    return items


def git(root, *args):
    result = subprocess.run(["git", "-C", str(root), *args], capture_output=True)
    if result.returncode:
        raise ValueError(result.stderr.decode(errors="replace").strip() or "Git source unavailable.")
    return result.stdout


def source_file(root, revision, filename):
    path = PurePosixPath(filename)
    if path.is_absolute() or ".." in path.parts or "\\" in filename:
        raise ValueError(f"Use a repo-relative source path: {filename}")
    if revision == "WORKTREE":
        resolved = (root / path).resolve(strict=True)
        if not resolved.is_relative_to(root) or not resolved.is_file():
            raise ValueError(f"Source outside the selected root or not a file: {filename}")
        data = resolved.read_bytes()
    else:
        data = git(root, "cat-file", "blob", f"{revision}:{path.as_posix()}")
    return data.decode("utf-8-sig").splitlines()


def select_lines(source, ranges, name):
    selected = {}
    previous = 0
    if not isinstance(ranges, list) or not ranges:
        raise ValueError(f"{name}: supply at least one inclusive line range.")
    for pair in ranges:
        if (not isinstance(pair, list) or len(pair) != 2 or any(type(n) is not int for n in pair)
                or not previous < pair[0] <= pair[1] <= len(source)):
            raise ValueError(f"{name}: invalid or overlapping line range {pair!r} (file has {len(source)} lines).")
        start, previous = pair
        selected.update((n, source[n - 1]) for n in range(start, previous + 1))
    return selected


def link(anchor, label, title=None):
    hint = f' title="{escape(title, quote=True)}"' if title else ""
    return f'<a href="#{anchor}"{hint}>{escape(label)}</a>'


@dataclass
class Symbol:
    anchor: str
    name: str
    file: str
    lines: dict
    note: str
    calls: dict = field(default_factory=lambda: defaultdict(list))
    callers: list = field(default_factory=list)


@dataclass
class Call:
    caller: Symbol
    target: Symbol
    line: int
    condition: str


def map_call(symbols, spec):
    caller = symbols[require_text(spec, "from")]
    target = symbols[require_text(spec, "to")]
    token = require_text(spec, "token")
    line = spec.get("line")
    occurrence = spec.get("occurrence", 1)
    if type(line) is not int or line not in caller.lines:
        raise ValueError(f"{caller.name}: call site {line!r} is outside the excerpt.")
    pattern = re.escape(token)
    if re.match(r"\w", token[0]):
        pattern = r"(?<!\w)" + pattern
    if re.match(r"\w", token[-1]):
        pattern += r"(?!\w)"
    matches = list(re.finditer(pattern, caller.lines[line]))
    if len(matches) > 1 and "occurrence" not in spec:
        raise ValueError(f"{caller.file}:{line}: specify which occurrence of {token!r} to link.")
    if type(occurrence) is not int or not 1 <= occurrence <= len(matches):
        raise ValueError(f"{caller.file}:{line}: cannot find occurrence {occurrence} of {token!r}.")
    start, end = matches[occurrence - 1].span()
    span = (line, start, end)
    if any(n == line and (s, e) != (start, end) and s < end and start < e for n, s, e in caller.calls):
        raise ValueError(f"{caller.file}:{line}: overlapping clickable tokens.")
    edge = Call(caller, target, line, spec.get("when", ""))
    if not isinstance(edge.condition, str):
        raise ValueError("The call condition must be text.")
    caller.calls[span].append(edge)
    target.callers.append(edge)


def relation(edge, incoming=False):
    if incoming:
        label = f"{edge.caller.name} · line {edge.line}"
        anchor = f"{edge.caller.anchor}:L{edge.line}"
    else:
        label = edge.target.name
        anchor = edge.target.anchor
    condition = f" <small>{escape(edge.condition)}</small>" if edge.condition else ""
    return f"<li>{link(anchor, label)}{condition}</li>"


def relations(title, edges, incoming=False):
    items = "".join(relation(e, incoming) for e in edges)
    content = f"<ul>{items}</ul>" if items else "<p>None traced here.</p>"
    return f"<section><h4>{title}</h4>{content}</section>"


def panel(symbol, view_label, revision):
    rows, choices = [], []
    sites = defaultdict(list)
    for (line, start, end), targets in sorted(symbol.calls.items()):
        sites[line].append((start, end, targets))
    previous = None
    for n, text in symbol.lines.items():
        if previous is not None and n != previous + 1:
            rows.append('<span class="src-line" aria-label="Omitted lines"><span class="ln">…</span></span>')
        previous = n
        parts = [f'<span class="src-line" id="{symbol.anchor}:L{n}" tabindex="-1"><span class="ln">{n}</span>']
        cursor = 0
        for start, end, targets in sites[n]:
            parts.append(escape(text[cursor:start]))
            dest = targets[0].target.anchor
            if len(targets) > 1:
                dest = f"{symbol.anchor}:targets:{n}:{start}"
                choices.append(f'<section class="targets" id="{dest}" tabindex="-1"><h4>Implementations at line {n}</h4>'
                               + "<ul>" + "".join(relation(e) for e in targets) + "</ul></section>")
            parts.append(link(dest, text[start:end], "Go to implementation"))
            cursor = end
        parts.append(escape(text[cursor:]) + "</span>")
        rows.append("".join(parts))
    outgoing = [edge for targets in symbol.calls.values() for edge in targets]
    loc = f"{view_label} · {revision} · {symbol.file}"
    note = f"<p>{escape(symbol.note)}</p>" if symbol.note else ""
    return (f'<article id="{symbol.anchor}" tabindex="-1"><h3>{escape(symbol.name)}</h3>'
            f'<p class="location">{escape(loc)}</p>{note}<pre><code>{"".join(rows)}</code></pre>'
            + "".join(choices) + '<div class="rel">' + relations("Called by", symbol.callers, incoming=True)
            + relations("Calls", outgoing) + "</div></article>")


def render_inspector(manifest, repo):
    data = json.loads(manifest.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("The code flow must be a JSON object with views.")
    root = repo.expanduser().resolve(strict=True)
    menu, panels, switches, seen = [], [], [], set()
    for view in objects(data, "views"):
        key = identifier(view)
        label = require_text(view, "label")
        if key in seen:
            raise ValueError(f"Duplicate view ID: {key}")
        seen.add(key)
        revision = require_text(view, "revision")
        if revision != "WORKTREE":
            revision = git(root, "rev-parse", "--verify", "--end-of-options", revision + "^{commit}").decode().strip()
        symbols, files = {}, {}
        for spec in objects(view, "symbols"):
            sid = identifier(spec)
            if sid in symbols:
                raise ValueError(f"Duplicate symbol ID in {key}: {sid}")
            filename = require_text(spec, "file")
            if filename not in files:
                files[filename] = source_file(root, revision, filename)
            name = require_text(spec, "name")
            lines = select_lines(files[filename], spec.get("lines"), name)
            note = spec.get("note", "")
            if not isinstance(note, str):
                raise ValueError(f"{name}: note must be text.")
            symbols[sid] = Symbol(f"impl:{key}:{sid}", name, filename, lines, note)
        for edge in objects(view, "calls", required=False):
            try:
                map_call(symbols, edge)
            except KeyError as error:
                raise ValueError(f"{key}: unknown call endpoint {error}.") from error
        first = next(iter(symbols.values()))
        switches.append(f'<a data-view="{key}" data-label="{escape(label, quote=True)}" data-entry="{first.anchor}" '
                        f'href="#{first.anchor}">{escape(label)}</a>')
        menu.append(f'<div class="view-group" data-view="{key}"><h3>{escape(label)}</h3><ul>')
        for sym in symbols.values():
            menu.append(f"<li>{link(sym.anchor, sym.name)}</li>")
            panels.append(panel(sym, label, revision))
        menu.append("</ul></div>")
    template = Path(__file__).resolve().parents[1] / "assets" / "source-inspector.html"
    return Template(template.read_text(encoding="utf-8")).substitute(
        revisions='<div class="switches" aria-label="Source revisions">' + "".join(switches) + "</div>" if len(switches) > 1 else "",
        navigation="".join(menu), implementations="\n".join(panels))
