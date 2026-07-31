#!/usr/bin/env python3
"""Durable user-setting and evidence contract for paper reproductions."""

from __future__ import annotations

import argparse
import datetime as dt
import json
from pathlib import Path
from typing import Any


STAGES = [
    "paper_acquired",
    "repo_inventoried",
    "harness_validated",
    "gaps_resolved",
    "environment_ready",
    "data_ready",
    "smoke_passed",
    "full_run_authorized",
    "full_run_completed",
    "evaluated",
    "reported",
]

PREREQUISITES = {stage: STAGES[:index] for index, stage in enumerate(STAGES)}


def now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat()


def load(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise SystemExit("contract root must be a JSON object")
    return value


def save(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def initial_contract(paper: str, repo: str, baseline: str | None) -> dict[str, Any]:
    return {
        "schema_version": "1.0",
        "created": now(),
        "updated": now(),
        "sources": {
            "paper": paper,
            "repository": repo,
            "repository_commit": None,
        },
        "objective": {
            "baseline": baseline,
            "target_claims": [],
            "mode": "adapted_baseline",
        },
        "paper_reference": {
            "dataset": None,
            "model": None,
            "training": {},
            "compute": {},
            "seeds": [],
            "checkpoint": None,
            "evaluation": {},
        },
        "user_overrides": {
            "dataset": None,
            "model": None,
            "training": {},
            "compute": {},
            "seeds": [],
            "checkpoint": None,
            "evaluation": {},
            "reasons": {},
        },
        "invariants": [],
        "acceptance": {
            "metric": None,
            "direction": None,
            "tolerance": None,
            "compare_at": None,
            "aggregation": None,
        },
        "authority": {
            "setup": True,
            "smoke": True,
            "full_training": False,
        },
        "gates": {
            stage: {
                "status": "pending",
                "evidence": [],
                "notes": [],
                "updated": None,
            }
            for stage in STAGES
        },
        "overrides_used": [],
    }


def init_command(args: argparse.Namespace) -> None:
    path = Path(args.out)
    if path.exists():
        raise SystemExit(f"refusing to overwrite existing contract: {path}")
    save(path, initial_contract(args.paper, args.repo, args.baseline))
    print(path)


def validate_contract(contract: dict[str, Any]) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    if contract.get("schema_version") != "1.0":
        errors.append("schema_version must be 1.0")
    sources = contract.get("sources")
    if not isinstance(sources, dict):
        errors.append("sources object missing")
    else:
        if not sources.get("paper"):
            errors.append("paper source missing")
        if not sources.get("repository"):
            errors.append("repository source missing")
    gates = contract.get("gates")
    if not isinstance(gates, dict):
        errors.append("gates object missing")
        return errors, warnings
    for stage in STAGES:
        gate = gates.get(stage)
        if not isinstance(gate, dict):
            errors.append(f"gate missing: {stage}")
            continue
        status = gate.get("status")
        if status not in {"pending", "passed", "blocked", "failed", "skipped"}:
            errors.append(f"invalid status for {stage}: {status}")
        evidence = gate.get("evidence")
        if status == "passed" and not evidence:
            errors.append(f"passed gate has no evidence: {stage}")
        if status == "passed":
            for prerequisite in PREREQUISITES[stage]:
                prior = gates.get(prerequisite, {})
                if prior.get("status") != "passed":
                    errors.append(
                        f"{stage} passed before prerequisite {prerequisite}"
                    )
    authority = contract.get("authority", {})
    if (
        gates.get("full_run_authorized", {}).get("status") == "passed"
        and not authority.get("full_training")
    ):
        errors.append("full_run_authorized passed without full_training authority")
    acceptance = contract.get("acceptance", {})
    if gates.get("full_run_authorized", {}).get("status") == "passed":
        for key in ("metric", "direction", "compare_at", "aggregation"):
            if not acceptance.get(key):
                errors.append(f"acceptance.{key} required before full run")
    if not contract.get("invariants"):
        warnings.append("no invariants recorded")
    paper_ref = contract.get("paper_reference", {})
    user = contract.get("user_overrides", {})
    if not paper_ref.get("seeds") and not user.get("seeds"):
        warnings.append("no seed list recorded")
    return errors, warnings


def validate_command(args: argparse.Namespace) -> None:
    errors, warnings = validate_contract(load(Path(args.contract)))
    for warning in warnings:
        print(f"WARN {warning}")
    for error in errors:
        print(f"ERROR {error}")
    print(f"Summary: {len(errors)} error(s), {len(warnings)} warning(s)")
    if errors:
        raise SystemExit(1)


def record_command(args: argparse.Namespace) -> None:
    path = Path(args.contract)
    contract = load(path)
    evidence_path = Path(args.evidence).resolve()
    if not evidence_path.exists():
        raise SystemExit(f"evidence path does not exist: {evidence_path}")
    gates = contract["gates"]
    unmet = [
        stage
        for stage in PREREQUISITES[args.stage]
        if gates[stage]["status"] != "passed"
    ]
    if unmet:
        raise SystemExit("unmet prerequisite gates: " + ", ".join(unmet))
    if args.stage == "full_run_authorized":
        if not contract.get("authority", {}).get("full_training"):
            raise SystemExit("full_training authority is false")
    gate = gates[args.stage]
    gate["evidence"].append(
        {
            "path": str(evidence_path),
            "recorded": now(),
            "note": args.note,
        }
    )
    gate["status"] = args.status
    gate["updated"] = now()
    if args.note:
        gate["notes"].append(args.note)
    contract["updated"] = now()
    save(path, contract)
    print(f"{args.stage}: {args.status}")


def authorize_command(args: argparse.Namespace) -> None:
    path = Path(args.contract)
    contract = load(path)
    contract.setdefault("authority", {})["full_training"] = True
    contract["updated"] = now()
    contract.setdefault("overrides_used", []).append(
        {
            "kind": "full_training_authority",
            "reason": args.reason,
            "recorded": now(),
        }
    )
    save(path, contract)
    print(
        "full_training authority recorded; "
        "the full_run_authorized gate still needs evidence"
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)

    init_parser = commands.add_parser("init")
    init_parser.add_argument("--paper", required=True)
    init_parser.add_argument("--repo", required=True)
    init_parser.add_argument("--out", required=True)
    init_parser.add_argument("--baseline")
    init_parser.set_defaults(func=init_command)

    validate_parser = commands.add_parser("validate")
    validate_parser.add_argument("contract")
    validate_parser.set_defaults(func=validate_command)

    record_parser = commands.add_parser("record")
    record_parser.add_argument("contract")
    record_parser.add_argument("stage", choices=STAGES)
    record_parser.add_argument("--evidence", required=True)
    record_parser.add_argument(
        "--status",
        choices=("passed", "blocked", "failed", "skipped"),
        default="passed",
    )
    record_parser.add_argument("--note")
    record_parser.set_defaults(func=record_command)

    authorize_parser = commands.add_parser("authorize-full-run")
    authorize_parser.add_argument("contract")
    authorize_parser.add_argument("--reason", required=True)
    authorize_parser.set_defaults(func=authorize_command)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
