#!/usr/bin/env python3
"""Compile a bilingual candidate list or an issue with the selected stories."""

import argparse
import json
import shutil
import subprocess
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parent


def render_issue(issue, stories, language, preview):
    english = language == "en"
    frontmatter = {
        "title": issue["titles"][language],
        "date": issue["date"],
        "slug": issue["date"],
        "draft": preview,
        "noindex": preview,
        "description": (
            ("Weekly shortlist." if english else "Lista de candidatas de la semana.")
            if preview
            else ("The week's tech news and why it matters." if english
                  else "Las noticias de tecnología de la semana y por qué importan.")
        ),
    }
    if english:
        frontmatter["aliases"] = [f"/ediciones/{issue['date']}/"]
    sections = [json.dumps(frontmatter, ensure_ascii=False, indent=2)]
    shortlist = []
    if preview:
        sections.append("Choose the stories you want to publish by number." if english
                        else "Elige por número las noticias que quieras publicar.")
    else:
        sections.append("Written with AI assistance and selected by a human editor." if english
                        else "Redacción con asistencia de IA y selección editorial humana.")
    for story in stories:
        text = story["en"] if english else story
        links = story["sources"]
        if english:
            links = zip(text["source_names"], (url for _, url in links), strict=True)
        sources = " · ".join(f"[{label}]({url})" for label, url in links)
        if preview:
            shortlist.append(f"{story['id']}. **{text['title']}** · {text['topic']} · {sources}")
            continue
        why_label = "Why it matters." if english else "Por qué importa."
        sections.extend([
            f"## {text['title']}",
            f"**{text['topic']}**",
            text["what"],
            f"**{why_label}** {text['why']}",
            sources,
        ])
    if preview:
        sections.append("\n".join(shortlist))
    return "\n\n".join(sections) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("preview", "edicion"))
    parser.add_argument("date", type=date.fromisoformat)
    parser.add_argument("selection", nargs="*", type=int)
    parser.add_argument("--hugo", default="hugo")
    parser.add_argument("--base-url", default="/")
    parser.add_argument("--dest", type=Path)
    parser.add_argument("--guardar", action="store_true", help="añade la selección al archivo semanal")
    args = parser.parse_args()

    issue = json.loads((ROOT / "editorial" / f"{args.date}.json").read_text(encoding="utf-8"))
    stories = {story["id"]: story for story in issue["stories"]}
    if not stories or len(stories) != len(issue["stories"]) or set(stories) != set(range(1, len(stories) + 1)):
        parser.error("Numera las candidatas consecutivamente a partir de 1.")

    preview = args.mode == "preview"
    if preview and (args.selection or args.guardar):
        parser.error("La vista editorial muestra la lista completa y no la incorpora al archivo.")
    if not preview and (not args.selection or len(set(args.selection)) != len(args.selection)
                        or any(number not in stories for number in args.selection)):
        parser.error("Indica al menos una candidata y usa cada número como máximo una vez.")

    numbers = sorted(stories) if preview else args.selection
    selected = [stories[number] for number in numbers]
    editions = {
        f"{args.date}.{language}.md": render_issue(issue, selected, language, preview)
        for language in ("en", "es")
    }
    destination = (args.dest or ROOT / "build" / args.mode).resolve()
    with TemporaryDirectory(prefix="blog-terminal-") as workdir:
        content = Path(workdir) / "content"
        shutil.copytree(ROOT / "content", content)
        issues = content / "editions"
        issues.mkdir(exist_ok=True)
        for filename, markdown in editions.items():
            (issues / filename).write_text(markdown, encoding="utf-8")
        command = [
            args.hugo, "--source", str(ROOT), "--contentDir", str(content),
            "--destination", str(destination), "--baseURL", args.base_url,
            "--noBuildLock",
        ]
        if preview:
            command.append("--buildDrafts")
        subprocess.run(command, check=True)
    if args.guardar:
        for filename, markdown in editions.items():
            (ROOT / "content" / "editions" / filename).write_text(markdown, encoding="utf-8")
    print(destination)


if __name__ == "__main__":
    main()
