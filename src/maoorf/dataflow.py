"""Trace and visualise the flow of File Manifest data objects through the OORF reporting modules.

Data inputs, metadata inputs and outputs of the DAPRMs and DARMs are lists of ``DataObjectUsage`` items that refer to
File Manifest entries by ``file_name``. This module checks those references and renders the resulting graph as a
Mermaid flowchart::

    uv run python -m maoorf.dataflow tests/data/valid/OORF-RH010.json --mentions -o docs/dataflow-rh010.md
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

#: Slots holding DataObjectUsage lists, with the direction of the edge they create.
USAGE_SLOTS = {
    ("inputs", "data_input"): "data",
    ("inputs", "metadata_input"): "metadata",
    ("outputs", "output_and_supporting_files"): "output",
}

FILE_MENTION = re.compile(r"File Manifest\s*:\s*(\S+)", re.IGNORECASE)


@dataclass(frozen=True)
class Module:
    """A reporting module, identified by its position in the instance."""

    key: str  # e.g. "darm[1]"
    title: str  # e.g. "DAMDARM #1"


@dataclass(frozen=True)
class Usage:
    """One DataObjectUsage item of a module."""

    module: Module
    kind: str  # "data", "metadata" or "output"
    file: str | None
    label: str | None


def load_instance(path: Path) -> dict[str, Any]:
    """Load an OORF instance from JSON or YAML."""
    text = path.read_text(encoding="utf-8")
    return yaml.safe_load(text) if path.suffix in (".yaml", ".yml") else json.loads(text)


def modules(instance: dict[str, Any]) -> Iterator[tuple[Module, dict[str, Any]]]:
    """Yield every DAPRM and DARM with a stable key and a readable title."""
    for group in ("daprm", "darm"):
        counts: dict[str, int] = {}
        for idx, module in enumerate(instance.get(group) or []):
            mtype = module.get("type", group.upper())
            counts[mtype] = counts.get(mtype, 0) + 1
            yield Module(f"{group}[{idx}]", f"{mtype} #{counts[mtype]}"), module


def usages(instance: dict[str, Any]) -> list[Usage]:
    """List all data object usages of all modules."""
    found: list[Usage] = []
    for module, data in modules(instance):
        for (section, slot), kind in USAGE_SLOTS.items():
            for item in (data.get(section) or {}).get(slot) or []:
                found.append(Usage(module, kind, item.get("file"), item.get("label")))
    return found


def manifest_names(instance: dict[str, Any]) -> list[str]:
    """File names in the File Manifest, in order."""
    return [entry["file_name"] for entry in instance.get("file_manifest") or [] if "file_name" in entry]


def check_references(instance: dict[str, Any]) -> list[str]:
    """Return a message for every data object usage whose file is not in the File Manifest."""
    names = set(manifest_names(instance))
    return [
        f"{u.module.title} {u.kind}: {u.file!r} is not in the File Manifest"
        for u in usages(instance)
        if u.file is not None and u.file not in names
    ]


def mentions(instance: dict[str, Any]) -> set[tuple[str, str]]:
    """Find free-text "File Manifest: <name>" mentions, as (section title, file name) pairs.

    Only names that are in the File Manifest are returned.
    """
    names = set(manifest_names(instance))
    found: set[tuple[str, str]] = set()

    def walk(obj: Any, owner: str) -> None:
        if isinstance(obj, dict):
            for value in obj.values():
                walk(value, owner)
        elif isinstance(obj, list):
            for value in obj:
                walk(value, owner)
        elif isinstance(obj, str):
            for match in FILE_MENTION.finditer(obj):
                name = match.group(1).rstrip(".,;:)")
                if name in names:
                    found.add((owner, name))

    for section in ("ssrm", "term"):
        if section in instance:
            walk(instance[section], section.upper())
    for module, data in modules(instance):
        walk(data, module.title)
    return found


def _quote(text: str) -> str:
    """Quote a label for Mermaid."""
    return '"' + text.replace('"', "#quot;") + '"'


def _file_node(node_id: str, name: str) -> str:
    """Mermaid node for a File Manifest entry, drawn as a document (needs Mermaid >= 11.3)."""
    return f"{node_id}@{{ shape: doc, label: {_quote(name)} }}"


def to_mermaid(instance: dict[str, Any], *, with_mentions: bool = False) -> str:
    """Render the data flow of an OORF instance as a Mermaid flowchart."""
    names = manifest_names(instance)
    file_ids = {name: f"f{i}" for i, name in enumerate(names)}
    lines = ["flowchart LR"]
    module_ids: dict[str, str] = {}

    for group, title in (("daprm", "Data acquisition and processing (DAPRM)"), ("darm", "Data analysis (DARM)")):
        lines.append(f"  subgraph {group}[{_quote(title)}]")
        for module, _ in modules(instance):
            if module.key.startswith(group):
                module_ids[module.title] = f"m{len(module_ids)}"
                lines.append(f"    {module_ids[module.title]}[{_quote(module.title)}]:::module")
        lines.append("  end")

    found = usages(instance)
    referenced = {u.file for u in found if u.file}
    mentioned = mentions(instance) if with_mentions else set()
    mentioned -= {(u.module.title, u.file) for u in found}  # already drawn as input/output
    referenced |= {name for _, name in mentioned}

    for name in names:
        if name in referenced:
            lines.append(f"  {_file_node(file_ids[name], name)}")
    unused = [name for name in names if name not in referenced]
    if unused:
        lines.append(f"  subgraph unused[{_quote('Not referenced by any module')}]")
        lines.extend(f"    {_file_node(file_ids[name], name)}" for name in unused)
        lines.append("  end")

    for i, u in enumerate(found):
        mid = module_ids[u.module.title]
        if u.file is None or u.file not in file_ids:
            # free text without a (valid) File Manifest entry
            node = f"u{i}"
            lines.append(f"  {node}[/{_quote(u.label or u.file or '?')}/]:::unresolved")
        else:
            node = file_ids[u.file]
        label = f"{u.kind}: {u.label}" if u.label and u.file else u.kind
        if u.kind == "output":
            lines.append(f"  {mid} -->|{_quote(label)}| {node}")
        else:
            lines.append(f"  {node} -->|{_quote(label)}| {mid}")

    if mentioned:
        for owner in sorted({owner for owner, _ in mentioned} - set(module_ids)):
            module_ids[owner] = f"m{len(module_ids)}"
            lines.append(f"  {module_ids[owner]}[{_quote(owner)}]:::module")
        for owner, name in sorted(mentioned):
            lines.append(f"  {module_ids[owner]} -.-|mentions| {file_ids[name]}")

    if file_ids:
        # the @{ } shape syntax does not take the :::class shorthand
        lines.append(f"  class {','.join(file_ids.values())} file")
    lines += [
        "  classDef module fill:#dbeafe,stroke:#1d4ed8,color:#1e3a8a",
        "  classDef file fill:#fef3c7,stroke:#b45309,color:#78350f",
        "  classDef unresolved fill:#fee2e2,stroke:#b91c1c,color:#7f1d1d,stroke-dasharray:4 3",
    ]
    return "\n".join(lines) + "\n"


def to_markdown(instance: dict[str, Any], source: Path, *, with_mentions: bool = False) -> str:
    """Wrap the Mermaid flowchart in a Markdown page."""
    study = (instance.get("ssrm") or {}).get("study_identifiers", {}).get("study_identifier") or source.stem
    legend = [
        f"# Data flow: {study}",
        "",
        f"Generated from `{source.as_posix()}` by `python -m maoorf.dataflow`.",
        "Rectangles are reporting modules, document shapes are File Manifest entries, "
        "and red parallelograms are inputs or outputs that do not refer to a File Manifest entry.",
    ]
    if with_mentions:
        legend.append('Dotted lines are free-text "File Manifest: …" mentions elsewhere in the report.')
    return "\n".join(legend) + "\n\n```mermaid\n" + to_mermaid(instance, with_mentions=with_mentions) + "```\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("instance", type=Path, help="OORF instance (.json, .yaml or .yml)")
    parser.add_argument("-o", "--output", type=Path, help="output file (.md for a Markdown page, otherwise Mermaid)")
    parser.add_argument("--mentions", action="store_true", help='also draw free-text "File Manifest: X" mentions')
    args = parser.parse_args(argv)

    instance = load_instance(args.instance)
    problems = check_references(instance)
    for problem in problems:
        print(f"ERROR: {problem}", file=sys.stderr)

    if args.output and args.output.suffix == ".md":
        text = to_markdown(instance, args.instance, with_mentions=args.mentions)
    else:
        text = to_mermaid(instance, with_mentions=args.mentions)
    if args.output:
        args.output.write_text(text, encoding="utf-8")
        print(f"Wrote {args.output}", file=sys.stderr)
    else:
        sys.stdout.write(text)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
