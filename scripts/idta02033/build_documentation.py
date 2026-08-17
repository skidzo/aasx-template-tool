#!/usr/bin/env python3
"""Build the local IDTA-02033 documentation review set without Package Explorer."""

from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
from typing import Any


REPOSITORY = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPOSITORY / "src"))

from aasx_template_tool.document_aasx import build_document_aasx  # noqa: E402
from aasx_template_tool.inventory import read_inventory  # noqa: E402
from aasx_template_tool.package_explorer_adoc import export_package_explorer_adoc  # noqa: E402


DOMAIN = REPOSITORY / "domains" / "idta02033-1.0"


def _arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate six IDTA-02033 documentation AASX packages and seven AsciiDoc pages."
    )
    parser.add_argument("--review-root", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--template", type=Path)
    parser.add_argument("--diagram-format", choices=("none", "puml", "svg"), default="svg")
    parser.add_argument("--plantuml-command", default="plantuml")
    parser.add_argument("--overwrite", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = _arguments()
    config = json.loads((DOMAIN / "documentation.json").read_text(encoding="utf-8"))
    review_root = args.review_root.resolve(strict=True)
    output = args.output_dir.resolve(strict=False)
    template = (args.template or review_root / config["templateRelative"]).resolve(strict=True)
    _prepare_output(output, args.overwrite)
    directories = {name: output / name for name in ("specs", "aasx", "pages", "diagrams")}
    for directory in directories.values():
        directory.mkdir(parents=True, exist_ok=True)

    inputs_before = _input_evidence(review_root, template, config)
    artifacts: list[dict[str, Any]] = []
    part_results: list[dict[str, Any]] = []
    for part in config["parts"]:
        target = (review_root / part["inputRelative"]).resolve(strict=True)
        _verify_target(target, part)
        stem = f"IDTA-02033-{part['number']}_{part['name']}"
        spec_path = directories["specs"] / f"{stem}.document.json"
        spec_path.write_text(
            json.dumps(_document_spec(config, part), indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
            newline="\n",
        )
        package_path = directories["aasx"] / f"{stem}_documentation.aasx"
        package = build_document_aasx(
            target, template, spec_path, package_path, overwrite=args.overwrite
        )
        page_path = directories["pages"] / f"{stem}.adoc"
        page = export_package_explorer_adoc(
            package.output,
            page_path,
            directories["diagrams"],
            diagram_format=args.diagram_format,
            plantuml_command=args.plantuml_command,
            overwrite=args.overwrite,
        )
        inventory = read_inventory(package.output)
        if not inventory.is_readable:
            raise RuntimeError(f"native inventory failed for {package.output}: {inventory.findings}")
        rendered = page.page.read_text(encoding="utf-8")
        if "[cols=" not in rendered or "|Path |Type |Cardinality" not in rendered:
            raise RuntimeError(f"generated table missing in {page.page}")
        if args.diagram_format == "svg" and "image::" not in rendered:
            raise RuntimeError(f"generated UML image missing in {page.page}")
        part_result = {
            "part": part["number"],
            "name": part["name"],
            "targetSubmodelId": part["targetSubmodelId"],
            "targetSemanticId": part["targetSemanticId"],
            "documentSubmodelId": page.document_submodel_id,
            "verification": {
                "basyxReadBack": "passed",
                "nativeInventory": "passed",
                "documentationReferences": "passed",
                "asciiDocTable": "passed",
                "uml": "passed" if args.diagram_format != "none" else "not-generated",
            },
        }
        part_results.append(part_result)
        for kind, path in (
            ("document-spec", spec_path),
            ("documentation-aasx", package.output),
            ("documentation-aasx-manifest", package.manifest),
            ("asciidoc", page.page),
            ("plantuml", page.puml),
            ("uml-svg", page.svg),
        ):
            if path is not None:
                artifacts.append(_artifact(output, kind, path, part["number"]))

    general_source = DOMAIN / "general-use-cases.adoc"
    general_output = directories["pages"] / "IDTA-02033_General_and_Use_Cases.adoc"
    general_output.write_text(
        general_source.read_text(encoding="utf-8"), encoding="utf-8", newline="\n"
    )
    general_text = general_output.read_text(encoding="utf-8")
    for number in range(1, 5):
        if f"=== Use Case {number}:" not in general_text:
            raise RuntimeError(f"Use Case {number} missing in {general_output}")
    artifacts.append(_artifact(output, "asciidoc-general", general_output, None))

    inputs_after = _input_evidence(review_root, template, config)
    if inputs_before != inputs_after:
        raise RuntimeError("source input changed during batch generation")
    manifest = {
        "schemaVersion": "1.0",
        "operation": "build-idta02033-documentation",
        "domainPack": config["domainPack"],
        "reviewRoot": str(review_root),
        "inputs": inputs_before,
        "sourceDivergences": config["sourceDivergences"],
        "parts": part_results,
        "artifacts": sorted(artifacts, key=lambda item: item["path"]),
        "summary": {
            "documentationAasx": 6,
            "partAsciiDocPages": 6,
            "generalAsciiDocPages": 1,
            "useCases": 4,
        },
        "acceptanceGates": {
            "automatedGeneration": "passed",
            "basyxReadBack": "passed",
            "nativeInventory": "passed",
            "packageExplorer": "not-run",
            "pdfRendering": "not-run",
            "publication": "not-performed",
        },
    }
    manifest_path = output / "manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(manifest_path)
    return 0


def _prepare_output(output: Path, overwrite: bool) -> None:
    if output.exists() and not output.is_dir():
        raise RuntimeError(f"output is not a directory: {output}")
    if output.exists() and any(output.iterdir()) and not overwrite:
        raise RuntimeError(f"output directory is not empty: {output}; use --overwrite")
    output.mkdir(parents=True, exist_ok=True)


def _document_spec(config: dict[str, Any], part: dict[str, Any]) -> dict[str, Any]:
    number = part["number"]
    name = part["name"]
    scope = config["scopeCommon"] + f"\n\nThis specification is Part {number}: {name} (IDTA-02033-{number})."
    return {
        "schemaVersion": "1.0",
        "targetSubmodelId": part["targetSubmodelId"],
        "documentSubmodel": {
            "id": f"https://admin-shell.io/idta/asciidoc/IDTA02033/{name}/1/0",
            "idShort": f"AsciiDoc_IDTA_02033_{number}_{name}_1_0",
        },
        "coverPage": (
            "ifdef::env-pdf[]\n:doctype: book\n"
            f"= IDTA-02033-{number}: Additive Manufacturing with PBF-LB/M - Part {number}: {name} 1.0\n"
            ":title-page:\nendif::[]\n"
        ),
        "nodes": [
            {
                "type": "section",
                "idShort": "Section_1_General",
                "children": [
                    {"type": "heading", "level": 1, "idShort": "Header", "text": "General"},
                    {
                        "type": "section",
                        "idShort": "Section_1_1_About_this_document",
                        "children": [
                            {"type": "heading", "level": 2, "idShort": "Header", "text": "About this document"},
                            {"type": "paragraph", "idShort": "Paragraph", "text": config["about"]},
                        ],
                    },
                    {
                        "type": "section",
                        "idShort": "Section_1_2_Scope_of_the_Submodel",
                        "children": [
                            {"type": "heading", "level": 2, "idShort": "Header", "text": "Scope of the Submodel"},
                            {"type": "paragraph", "idShort": "Paragraph", "text": scope},
                        ],
                    },
                ],
            },
            {
                "type": "section",
                "idShort": f"Section_2_Information_set_for_Submodel_{name}",
                "children": [
                    {"type": "heading", "level": 1, "idShort": "Header", "text": f"Information set for Submodel {name}"},
                    {
                        "type": "section",
                        "idShort": "Section_2_1_UML_diagram",
                        "children": [
                            {"type": "heading", "level": 2, "idShort": "Header", "text": "UML diagram"},
                            {"type": "paragraph", "idShort": "Paragraph", "text": f"The UML diagram is generated from the referenced {name} Submodel Template (IDTA-02033-{number})."},
                            {"type": "uml", "idShort": f"UML_Diagram_{name}", "args": {"maxDepth": 99}},
                        ],
                    },
                    {
                        "type": "section",
                        "idShort": f"Section_2_2_Submodel_{name}",
                        "children": [
                            {"type": "heading", "level": 2, "idShort": "Header", "text": f"Submodel {name}"},
                            {"type": "paragraph", "idShort": "Paragraph", "text": part["sectionParagraph"]},
                            {"type": "table", "idShort": f"Table_{name}"},
                        ],
                    },
                ],
            },
            {
                "type": "section",
                "idShort": "Back_matter",
                "children": [
                    {"type": "text", "idShort": "Annex_A_Explanations", "text": config["annex"]},
                    {"type": "text", "idShort": "Bibliography", "text": config["bibliography"]},
                ],
            },
        ],
    }


def _verify_target(path: Path, part: dict[str, Any]) -> None:
    inventory = read_inventory(path)
    if not inventory.is_readable or inventory.inventory is None:
        raise RuntimeError(f"target AASX is not readable: {path}: {inventory.findings}")
    matches = [item for item in inventory.inventory.submodels if item.id == part["targetSubmodelId"]]
    if len(matches) != 1:
        raise RuntimeError(f"target Submodel ID mismatch: {path}")
    target = matches[0]
    if target.id_short != part["targetIdShort"] or target.semantic_id != part["targetSemanticId"]:
        raise RuntimeError(
            f"target identity mismatch: {path}: idShort={target.id_short}, semanticId={target.semantic_id}"
        )


def _input_evidence(review_root: Path, template: Path, config: dict[str, Any]) -> dict[str, Any]:
    entries = [{"role": "package-explorer-template", "path": str(template), "sha256": _hash(template)}]
    general = (review_root / config["generalSource"]).resolve(strict=True)
    entries.append({"role": "general-word-source", "path": str(general), "sha256": _hash(general)})
    for part in config["parts"]:
        target = (review_root / part["inputRelative"]).resolve(strict=True)
        source = (review_root / part["sourceDocument"]).resolve(strict=True)
        entries.extend(
            (
                {"role": f"part-{part['number']}-target-aasx", "path": str(target), "sha256": _hash(target)},
                {"role": f"part-{part['number']}-word-source", "path": str(source), "sha256": _hash(source)},
            )
        )
    return {"files": entries}


def _artifact(root: Path, kind: str, path: Path, part: int | None) -> dict[str, Any]:
    return {
        "kind": kind,
        "part": part,
        "path": str(path.relative_to(root)),
        "sha256": _hash(path),
        "bytes": path.stat().st_size,
    }


def _hash(path: Path) -> str:
    digest = sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


if __name__ == "__main__":
    raise SystemExit(main())
