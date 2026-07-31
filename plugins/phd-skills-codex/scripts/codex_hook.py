#!/usr/bin/env python3
"""Codex lifecycle-hook adapter for the upstream phd-skills guardrails.

The research rules and regular expressions mirror phd-skills v1.3.0. This
adapter only translates Codex's hook payload/output schema and Windows process
launching. The unmodified upstream shell hooks live in scripts/upstream/.
"""

from __future__ import annotations

import datetime as dt
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import urllib.request
from typing import Any, Iterable


def read_payload() -> dict[str, Any]:
    try:
        value = json.load(sys.stdin)
        return value if isinstance(value, dict) else {}
    except Exception:
        return {}


def emit(value: dict[str, Any]) -> None:
    print(json.dumps(value, ensure_ascii=False))


def context(event: str, message: str) -> None:
    emit(
        {
            "hookSpecificOutput": {
                "hookEventName": event,
                "additionalContext": message,
            }
        }
    )


def block(message: str) -> None:
    print(message, file=sys.stderr)
    raise SystemExit(2)


def tool_input(payload: dict[str, Any]) -> dict[str, Any]:
    value = payload.get("tool_input")
    return value if isinstance(value, dict) else {}


def command_from(payload: dict[str, Any]) -> str:
    value = tool_input(payload).get("command", "")
    return value if isinstance(value, str) else ""


def flatten_text(value: Any) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        return "\n".join(flatten_text(v) for v in value.values())
    if isinstance(value, list):
        return "\n".join(flatten_text(v) for v in value)
    return "" if value is None else str(value)


PATCH_PATH = re.compile(
    r"^\*\*\* (?:Add|Update|Delete) File: (.+)$|^\*\*\* Move to: (.+)$",
    re.MULTILINE,
)


def edit_paths(payload: dict[str, Any]) -> list[str]:
    inp = tool_input(payload)
    values: list[str] = []
    for key in ("file_path", "file"):
        value = inp.get(key)
        if isinstance(value, str) and value:
            values.append(value)
    patch = inp.get("command")
    if isinstance(patch, str):
        for match in PATCH_PATH.finditer(patch):
            values.append((match.group(1) or match.group(2)).strip())
    return list(dict.fromkeys(values))


def edited_text(payload: dict[str, Any]) -> str:
    inp = tool_input(payload)
    for key in ("new_string", "content"):
        value = inp.get(key)
        if isinstance(value, str):
            return value
    patch = inp.get("command")
    return patch if isinstance(patch, str) else ""


def citation_guard(payload: dict[str, Any]) -> None:
    if not any(path.lower().endswith((".tex", ".bib")) for path in edit_paths(payload)):
        return
    context(
        "PreToolUse",
        "CITATION GUARD: You are editing a LaTeX/BibTeX file. Before adding "
        "or modifying any citation: (1) Verify author names against DBLP, "
        "(2) Confirm venue and year match the published version, (3) Check "
        "that any cited numerical claims exist in the source paper. If "
        "uncertain about any citation detail, flag it for manual verification "
        "rather than guessing.",
    )


EXTENSIONS = r"py|yaml|yml|toml|json|md|sh|rs|go|ts|tsx|js|jsx|c|cpp|h|hpp|java|rb|R"
EXT_MATCH = rf"\.({EXTENSIONS})([^A-Za-z0-9]|$)"
TEMP_PATH = re.compile(
    r"(^|/)(tmp|var/tmp|dev/shm)/|\$\{?TMPDIR|scratch(pad)?/",
    re.IGNORECASE,
)


def remote_inplace_edit_guard(payload: dict[str, Any]) -> None:
    command = command_from(payload)
    if not command or not re.search(r"ssh\s+[A-Za-z0-9_.-]+", command):
        return
    reason = (
        "REMOTE EDIT GUARD: this command edits a tracked source file in-place "
        "over SSH.\nThat bypasses git and creates remote-vs-origin divergence. "
        "Instead:\n  1. Edit the file locally\n  2. git add / commit / push\n  "
        "3. ssh <host> 'cd <repo> && git pull'\nWriting to a temp/scratch path "
        "(/tmp, /var/tmp, /dev/shm, $TMPDIR, scratch/) is exempt.\nIf you "
        "really need an emergency in-place edit, do it without going through "
        "this assistant."
    )
    if re.search(rf"sed\s+-i[a-zA-Z]*\s+[^|&;]*{EXT_MATCH}", command):
        block(reason)
    targets = re.findall(
        rf"(?:>>?\s*|tee\s+(?:-a\s+)?)([^ |&;<>]*{EXT_MATCH})", command
    )
    for target in targets:
        target_text = target[0] if isinstance(target, tuple) else target
        if target_text and not TEMP_PATH.search(target_text.replace("\\", "/")):
            block(reason)


def outbound_artifact_reminder(payload: dict[str, Any]) -> None:
    command = command_from(payload)
    pattern = re.compile(
        r"(slack|gh\s+(issue|pr|release)|hooks\.slack\.com|"
        r"teams\.microsoft\.com|discord(app)?\.com|sendgrid|mailgun|"
        r"\bmail\s|/notify|/draft)",
        re.IGNORECASE,
    )
    if command and pattern.search(command):
        context(
            "PreToolUse",
            "OUTBOUND ARTIFACT: this command sends content to a teammate-facing "
            "channel. Before submitting, scan the body for any commands, file "
            "paths, version strings, or numeric claims. For each, confirm it "
            "was produced by a tool output earlier in this session (ls, find, "
            "git, file reads, etc.). Anything recalled from memory should be "
            "labeled 'unverified template' or probed first. Teammates act on "
            "what you send.",
        )


def long_job_launch_inject(payload: dict[str, Any]) -> None:
    command = command_from(payload)
    pattern = re.compile(
        r"python\s+[^|&;]*\b(train|run|main|fit)\b[^|&;]*\.py|"
        r"accelerate\s+launch|torchrun\b|deepspeed\b|sbatch\b|"
        r"tmux\s+new-session\s+[^|&;]*python\s+[^|&;]*"
        r"\b(train|run|main|fit)\b|wandb\s+sweep|"
        r"nohup\s+python\b[^|&;]*\b(train|run|main|fit)\b",
        re.IGNORECASE,
    )
    if command and pattern.search(command):
        context(
            "PreToolUse",
            "LONG JOB LAUNCH: a training job is about to start. Quick check "
            "before it goes:\n  1. Did you diff the intended config against a "
            "reference / baseline run?\n  2. Does the run name describe the "
            "experiment in plain English (no internal codes like wave-1, "
            "phase-internal, etc.)?\n  3. Are dataset and checkpoint paths "
            "confirmed to exist (list them)?\n  4. Is monitoring set up "
            "(wandb / tensorboard / neptune)?\n  5. If this is a restart, are "
            "stale artifacts purged (local + remote + tracker)?\nThe `$launch` "
            "skill walks all five with auto-detection. Run it if you want a "
            "structured pass.",
        )


def destructive_path_guard(payload: dict[str, Any]) -> None:
    command = command_from(payload)
    pattern = re.compile(
        r"(\brm\s+(-[rRfF]+\s+)?/|\bmv\s+[^|&;]+\s+/|"
        r"\bdd\s+[^|&;]*of=/|\btruncate\s+[^|&;]*\s+/|"
        r"\bgit\s+push\s+--force|\bgit\s+push\s+-f\b|"
        r"\bgit\s+reset\s+--hard|\bgit\s+clean\s+-[a-z]*f|"
        r"\bshred\s+/|>\s*/[A-Za-z])"
    )
    if command and pattern.search(command):
        context(
            "PreToolUse",
            "DESTRUCTIVE PATH GUARD: this command is destructive "
            "(rm/mv/dd/truncate/force-push/reset-hard/clean) and references an "
            "absolute path. Before running, verify each path actually exists "
            "and is what you think it is; list the path or run `git status` "
            "first. The most common failure mode is acting on a path recalled "
            "from memory that doesn't exist or contains different content "
            "than expected.",
        )


def find_main_tex(path: pathlib.Path) -> pathlib.Path:
    if path.parent.exists():
        for candidate in path.parent.glob("*.tex"):
            try:
                if "\\documentclass" in candidate.read_text(
                    encoding="utf-8", errors="ignore"
                ):
                    return candidate
            except OSError:
                continue
    return path


def latex_check(payload: dict[str, Any]) -> None:
    tex_paths = [
        pathlib.Path(path) for path in edit_paths(payload) if path.lower().endswith(".tex")
    ]
    if not tex_paths or shutil.which("pdflatex") is None:
        return
    path = tex_paths[0]
    if not path.is_absolute():
        path = pathlib.Path(payload.get("cwd") or os.getcwd()) / path
    main = find_main_tex(path)
    try:
        result = subprocess.run(
            [
                "pdflatex",
                "-interaction=nonstopmode",
                "-halt-on-error",
                main.name,
            ],
            cwd=main.parent,
            capture_output=True,
            text=True,
            errors="replace",
            timeout=30,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return
    output = f"{result.stdout}\n{result.stderr}"
    errors = re.findall(r"(?m)^!.*(?:\n.*){0,2}", output)
    if errors:
        context(
            "PostToolUse",
            "LATEX COMPILATION ERROR after editing "
            f"{path.name}:\n{''.join(errors[:7])[:4000]}\n\n"
            "Fix the LaTeX error before it compounds with further edits.",
        )


JARGON_PATTERN = re.compile(
    r"\bwave-[0-9]+\b|\bphase-internal\b|\bstage-internal\b|"
    r"\binternal-only\b|\b(M|stage)[0-9]+-(only|gated)\b"
)


def jargon_scrub(payload: dict[str, Any]) -> None:
    paths = edit_paths(payload)
    if not any(
        path.lower().endswith((".md", ".txt", ".tex", ".rst"))
        or "COMMIT_EDITMSG" in path
        for path in paths
    ):
        return
    text = edited_text(payload)
    hits = [
        f"{number}:{line}"
        for number, line in enumerate(text.splitlines(), 1)
        if JARGON_PATTERN.search(line)
    ]
    if hits:
        block(
            "JARGON SCRUB: project-internal jargon shapes detected in "
            f"{', '.join(paths)}\nThese shapes (sprint/phase/stage codes, "
            "internal flags) leak session-local labels into shared artifacts. "
            "Rewrite using descriptive prose.\n\nOffending lines:\n"
            + "\n".join(hits[:40])
        )


TZ_PATTERN = re.compile(
    r"\b(EST|EDT|CST|CDT|MST|MDT|PST|PDT|UTC|GMT|BST|CET|CEST|"
    r"JST|IST|AEST|AEDT|NZST|NZDT)\b"
)


def local_timezone() -> str:
    name = dt.datetime.now().astimezone().tzname() or ""
    return name


def strip_code(text: str) -> str:
    lines: list[str] = []
    in_fence = False
    for line in text.splitlines():
        if line.startswith("```"):
            in_fence = not in_fence
            continue
        if not in_fence:
            lines.append(line)
    return re.sub(r"`[^`]+`", "", "\n".join(lines))


def timezone_scrub(payload: dict[str, Any]) -> None:
    paths = edit_paths(payload)
    if not any(path.lower().endswith((".md", ".txt", ".tex", ".rst")) for path in paths):
        return
    system_tz = local_timezone()
    if not system_tz:
        return
    hits = sorted(set(TZ_PATTERN.findall(strip_code(edited_text(payload)))))
    mismatched = [tz for tz in hits if tz != system_tz]
    if mismatched:
        context(
            "PostToolUse",
            "TIMEZONE SCRUB: "
            f"{', '.join(paths)} contains TZ tokens ({', '.join(mismatched)}) "
            f"that don't match your system timezone ({system_tz}). Status "
            "updates and ETAs in personal docs should normally use one "
            "canonical TZ. If the TZ token is correct (e.g. quoting a remote "
            "log), wrap the timestamp in backticks or a fenced code block to "
            "mark it as verbatim.",
        )


def visual_check(payload: dict[str, Any]) -> None:
    command = command_from(payload)
    response = flatten_text(
        payload.get("tool_response", payload.get("tool_result", ""))
    )
    image = r"\.(png|jpg|jpeg|svg|pdf|eps|tiff)\b"
    generated = re.search(
        rf"(savefig|save_fig|imwrite|imsave|\.save\(|convert|>.*{image})",
        command,
        re.IGNORECASE,
    )
    reported = re.search(
        rf"(saved|written|created|generated).*{image}", response, re.IGNORECASE
    )
    if generated or reported:
        context(
            "PostToolUse",
            "VISUAL CHECK: An image/plot was likely generated. Inspect the "
            "output file visually and verify it looks correct. Do not trust "
            "metrics alone; check that labels, legends, colors, axis ranges, "
            "and the overall visual message match expectations.",
        )


def run_text(command: list[str], cwd: str, timeout: int = 5) -> str:
    try:
        result = subprocess.run(
            command,
            cwd=cwd,
            capture_output=True,
            text=True,
            errors="replace",
            timeout=timeout,
            check=False,
        )
        return result.stdout.strip() or result.stderr.strip()
    except Exception:
        return ""


def save_state(payload: dict[str, Any]) -> None:
    cwd = str(payload.get("cwd") or os.getcwd())
    state_dir = pathlib.Path.home() / ".codex"
    state_dir.mkdir(parents=True, exist_ok=True)
    state_file = state_dir / "research-state.md"
    transcript = payload.get("transcript_path")
    transcript_text = ""
    if isinstance(transcript, str):
        try:
            transcript_text = pathlib.Path(transcript).read_text(
                encoding="utf-8", errors="ignore"
            )
        except OSError:
            pass
    hosts = sorted(set(re.findall(r"ssh\s+[A-Za-z0-9_.@-]+", transcript_text)))[-10:]
    tmux = sorted(
        set(
            re.findall(
                r"tmux\s+(?:new-session|attach-session|attach|kill-session)"
                r'[^\\"\n]*\s-s\s(\S+)',
                transcript_text,
            )
        )
    )[-10:]
    runs = sorted(
        set(
            re.findall(
                r"/(?:home|data|runs|tmp|workspace)/[A-Za-z0-9_/.+-]+",
                transcript_text,
            )
        )
    )[-15:]
    branch = run_text(["git", "branch", "--show-current"], cwd) or "unknown"
    status = run_text(["git", "status", "--short"], cwd)
    if not status:
        status = "clean or not a git repo"
    content = (
        "# Research State (saved at context compaction)\n\n"
        f"**Saved**: {dt.datetime.now().astimezone().isoformat()}\n"
        f"**Directory**: {cwd}\n"
        f"**Branch**: {branch}\n\n"
        "## Recent Git Changes\n\n"
        f"```\n{status[:6000]}\n```\n\n"
        "## Recent transcript signals\n\n"
        f"**Hosts touched**: {' '.join(hosts) or 'none'}\n"
        f"**tmux sessions**: {' '.join(tmux) or 'none'}\n"
        f"**Recent paths**: {' '.join(runs) or 'none'}\n\n"
        "## Note\n\n"
        "Context was approaching its limit. This state was auto-saved.\n"
        "Consider starting a fresh session for complex tasks to avoid\n"
        "rushed conclusions from compressed context.\n"
    )
    state_file.write_text(content, encoding="utf-8")


def load_env_file(path: pathlib.Path) -> None:
    try:
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip("\"'"))
    except OSError:
        pass


def notify(payload: dict[str, Any]) -> None:
    cwd = pathlib.Path(payload.get("cwd") or os.getcwd())
    for path in (
        cwd / ".env",
        pathlib.Path.home() / ".env",
        pathlib.Path.home() / "dev" / "phd-data-engine" / ".env",
    ):
        if path.is_file():
            load_env_file(path)
            break
    title = str(payload.get("title") or "Codex Notification")
    message = str(
        payload.get("message")
        or payload.get("body")
        or "Codex session completed"
    )
    topic = os.environ.get("NTFY_TOPIC")
    if topic:
        try:
            request = urllib.request.Request(
                f"https://ntfy.sh/{topic}",
                data=message.encode("utf-8"),
                headers={"Title": title},
                method="POST",
            )
            urllib.request.urlopen(request, timeout=2).close()
        except Exception:
            pass
    webhook = os.environ.get("SLACK_WEBHOOK_URL")
    if webhook:
        try:
            request = urllib.request.Request(
                webhook,
                data=json.dumps({"text": f"*{title}*\n{message}"}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            urllib.request.urlopen(request, timeout=2).close()
        except Exception:
            pass
    email = os.environ.get("NOTIFICATION_EMAIL")
    if email:
        mailer = shutil.which("msmtp") or shutil.which("sendmail")
        if mailer:
            try:
                subprocess.run(
                    [mailer, email],
                    input=f"Subject: {title}\n\n{message}\n",
                    text=True,
                    timeout=2,
                    check=False,
                )
            except Exception:
                pass


def review_prompt(payload: dict[str, Any]) -> str:
    root = pathlib.Path(os.environ.get("PLUGIN_ROOT") or pathlib.Path(__file__).parents[1])
    prompt_path = root / "hooks" / "prompts" / "stop_research_peer.md"
    try:
        prompt = prompt_path.read_text(encoding="utf-8")
    except OSError:
        return ""
    return (
        prompt
        + "\n\nHere is the Codex Stop event payload:\n```json\n"
        + json.dumps(payload, ensure_ascii=False)
        + "\n```\n"
    )


def extract_verdict(text: str) -> dict[str, Any] | None:
    matches = re.findall(r'\{\s*"ok"\s*:\s*(?:true|false).*?\}', text, re.DOTALL)
    for candidate in reversed(matches):
        try:
            value = json.loads(candidate)
            if isinstance(value, dict) and isinstance(value.get("ok"), bool):
                return value
        except json.JSONDecodeError:
            continue
    return None


def stop_review(payload: dict[str, Any]) -> None:
    if payload.get("stop_hook_active") or os.environ.get(
        "PHD_SKILLS_STOP_REVIEW_ACTIVE"
    ):
        emit({"continue": True})
        return
    prompt = review_prompt(payload)
    codex = shutil.which("codex")
    if codex and prompt:
        cwd = str(payload.get("cwd") or os.getcwd())
        env = os.environ.copy()
        env["PHD_SKILLS_STOP_REVIEW_ACTIVE"] = "1"
        try:
            result = subprocess.run(
                [
                    codex,
                    "exec",
                    "--sandbox",
                    "read-only",
                    "-C",
                    cwd,
                    "-c",
                    "features.hooks=false",
                    "-",
                ],
                input=prompt,
                capture_output=True,
                text=True,
                errors="replace",
                timeout=300,
                env=env,
                check=False,
            )
            verdict = extract_verdict(f"{result.stdout}\n{result.stderr}")
            if verdict and verdict.get("ok") is True:
                emit({"continue": True})
                return
            if verdict and verdict.get("ok") is False:
                emit(
                    {
                        "decision": "block",
                        "reason": str(
                            verdict.get("reason")
                            or "Independent research review found an actionable issue."
                        ),
                    }
                )
                return
        except Exception:
            pass
    emit(
        {
            "decision": "block",
            "reason": (
                "PHD-SKILLS STOP REVIEW (fallback): the independent `codex exec` "
                "reviewer was unavailable. Before finishing, perform one focused "
                "self-review against the actual artifacts: identify the finding "
                "and action being recommended; check pipeline stage, convergence, "
                "seed count, same-epoch/compute/data/eval alignment, confounders, "
                "action reversibility, and whether every requested verification "
                "was completed. If evidence is insufficient, revise the conclusion "
                "and route through `$debug`, `$compare`, `$launch`, `$reproduce`, "
                "or `$paper-verification` as applicable. Do not block again merely "
                "to acknowledge this review."
            ),
        }
    )


HANDLERS = {
    "citation": citation_guard,
    "remote-edit": remote_inplace_edit_guard,
    "outbound": outbound_artifact_reminder,
    "long-job": long_job_launch_inject,
    "destructive": destructive_path_guard,
    "latex": latex_check,
    "jargon": jargon_scrub,
    "timezone": timezone_scrub,
    "visual": visual_check,
    "save-state": save_state,
    "notify": notify,
    "stop-review": stop_review,
}


def main(argv: Iterable[str]) -> int:
    args = list(argv)
    if len(args) != 1 or args[0] not in HANDLERS:
        print("usage: codex_hook.py <hook-name>", file=sys.stderr)
        return 64
    HANDLERS[args[0]](read_payload())
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
