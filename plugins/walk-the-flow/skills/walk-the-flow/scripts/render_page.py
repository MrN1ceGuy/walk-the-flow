"""Package finished Walk the Flow visuals into a browser-readable page."""

import argparse
from html import escape
from pathlib import Path
from urllib.parse import quote


STYLE = """
:root { color-scheme: light dark; font: 110%/1.6 system-ui, sans-serif; }
body { margin: 0 auto; max-width: 62rem; padding: 2rem clamp(1rem, 4vw, 3rem) 4rem;
       background: #faf9f5; color: #172c36; overflow-wrap: anywhere; }
h1, h2 { line-height: 1.2; text-wrap: balance; }
h1 { font-size: clamp(1.9rem, 5vw, 3rem); }
p, li { max-width: 78ch; }
figure { margin: 2rem 0; }
figcaption { margin-bottom: .6rem; font-weight: 650; }
img, video, audio, iframe, object { display: block; max-width: 100%; }
img, video { height: auto; border-radius: .4rem; }
video { width: 100%; background: #102039; }
iframe, object { border: 1px solid #7f9198; width: 100%; height: 75vh; box-sizing: border-box; }
a { color: #075b79; }
@media (prefers-color-scheme: dark) {
  body { background: #102039; color: #f2f5f6; }
  a { color: #9edbff; }
}
"""


def asset_path(folder, name):
    path = (folder / name).resolve(strict=True)
    if not path.is_file() or not path.is_relative_to(folder):
        raise ValueError(f"Put the finished asset inside the project folder: {name}")
    return path


def url(folder, path):
    return quote(path.relative_to(folder).as_posix(), safe="/")


def figure(folder, label, name):
    path = asset_path(folder, name)
    src = url(folder, path)
    suffix = path.suffix.lower()
    label = escape(label, quote=True)
    if suffix in {".png", ".svg", ".gif", ".webp", ".jpg", ".jpeg", ".avif"}:
        media = f'<img src="{src}" alt="{label}">'
    elif suffix in {".mp4", ".webm"}:
        poster = path.with_name(path.stem + "-poster.png")
        attr = f' poster="{url(folder, poster)}"' if poster.is_file() else ""
        media = f'<video controls playsinline preload="metadata" src="{src}" aria-label="{label}"{attr}></video>'
    elif suffix in {".mp3", ".wav", ".m4a", ".ogg"}:
        media = f'<audio controls preload="metadata" src="{src}" aria-label="{label}"></audio>'
    elif suffix in {".html", ".htm"}:
        media = f'<iframe src="{src}" title="{label}"></iframe>'
    elif suffix == ".pdf":
        media = f'<object data="{src}" type="application/pdf" aria-label="{label}"><a href="{src}">{label}</a></object>'
    else:
        raise ValueError(f"{name} needs a browser preview. Export SVG, PNG, PDF, or local HTML and pass that to --media.")
    return f"<figure><figcaption>{label}</figcaption>{media}</figure>"


def save_page(folder, content):
    revision = 1
    while True:
        stem = "explanation" if revision == 1 else f"explanation-{revision}"
        dest = folder / (stem + ".html")
        try:
            handle = dest.open("x", encoding="utf-8")
        except FileExistsError:
            revision += 1
            continue
        try:
            with handle:
                handle.write(content)
            return dest
        except BaseException:
            dest.unlink(missing_ok=True)
            raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path, help="Project artifact folder")
    parser.add_argument("--title", required=True)
    parser.add_argument("--section", nargs=2, action="append", default=[], metavar=("HEADING", "TEXT"),
                        help="Add a short section of the written explanation")
    parser.add_argument("--body-html", type=Path, help="An authored HTML fragment for longer formatted prose")
    parser.add_argument("--media", nargs=2, action="append", default=[], metavar=("LABEL", "FILE"),
                        help="Embed a finished local visual or audio file, in display order")
    parser.add_argument("--code-flow", type=Path, help="JSON manifest of verified symbols and calls")
    parser.add_argument("--repo", type=Path, help="Source root for the code flow")
    parser.add_argument("--download", nargs=2, action="append", default=[], metavar=("LABEL", "FILE"),
                        help="Link an original deck, captions, source diagram, or notes")
    args = parser.parse_args()
    if bool(args.code_flow) != bool(args.repo):
        parser.error("Use --code-flow and --repo together.")
    if not args.media and not args.code_flow:
        parser.error("Provide at least one --media item or a --code-flow.")
    try:
        folder = args.out.expanduser().resolve(strict=True)
        title = escape(args.title)
        blocks = [f"<h1>{title}</h1>"]
        for heading, text in args.section:
            blocks.append(f"<section><h2>{escape(heading)}</h2>")
            blocks.extend(f"<p>{escape(p)}</p>" for p in text.split("\n\n") if p.strip())
            blocks.append("</section>")
        if args.body_html:
            blocks.append(args.body_html.read_text(encoding="utf-8"))
        blocks.extend(figure(folder, label, name) for label, name in args.media)
        if args.code_flow:
            from source_inspector import render_inspector
            blocks.append(render_inspector(args.code_flow, args.repo))
        if args.download:
            links = [f'<li><a href="{url(folder, asset_path(folder, name))}" download>{escape(label)}</a></li>'
                     for label, name in args.download]
            blocks.append("<ul>" + "".join(links) + "</ul>")
        body = "\n".join(blocks)
        page = (f'<!doctype html>\n<html><head><meta charset="utf-8">'
                f'<meta name="viewport" content="width=device-width,initial-scale=1">'
                f'<title>{title}</title><style>{STYLE}</style></head>\n<body><main>{body}</main></body></html>\n')
        print(save_page(folder, page))
    except (OSError, ValueError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")


if __name__ == "__main__":
    main()
