#!/usr/bin/env python3
"""The Human Side — command-line entry point.

Examples:
  python main.py doctor                         # check environment and credentials (no secrets printed)
  python main.py qc path/to/script.md           # American English QC (+ safe auto-corrections)
  python main.py review prompt path/to/script.md  # write the editor-review prompt
  python main.py review apply path/to/script.md path/to/editor_review.json
  python main.py voice discover                 # list plan, models, voices (free)
  python main.py voice plan                     # choose 2 candidates + cost estimate (free)
  python main.py voice test --approve-cost      # generate the samples (paid, needs approval)
  python main.py voice approve --voice-id XYZ   # record your decision
  python main.py ideas generate --count 10      # idea prompt (claude_code) or API call
  python main.py ideas import file.json | ideas list
  python main.py project new <idea_id>
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

from modules.common import ROOT, env, get_logger, settings

log = get_logger("main")


def cmd_doctor(_: argparse.Namespace) -> int:
    ok = True
    print("The Human Side — environment check\n")
    print(f"Python        {sys.version.split()[0]}  {'OK' if sys.version_info >= (3, 10) else 'NEED 3.10+'}")
    for tool in ("ffmpeg", "ffprobe"):
        p = shutil.which(tool)
        ver = subprocess.run([tool, "-version"], capture_output=True, text=True).stdout.split("\n")[0] if p else ""
        print(f"{tool:<13} {'OK  ' + ver[:60] if p else 'MISSING'}")
        ok &= bool(p)
    for mod in ("yaml", "requests", "dotenv", "pydantic", "numpy", "PIL"):
        try:
            __import__(mod)
            print(f"{mod:<13} OK")
        except ImportError:
            print(f"{mod:<13} MISSING (pip install -r requirements.txt)")
            ok = False
    for mod, why in (("anthropic", "only for llm.provider=anthropic"), ("language_tool_python", "optional grammar engine")):
        try:
            __import__(mod)
            print(f"{mod:<13} installed ({why})")
        except ImportError:
            print(f"{mod:<13} not installed ({why})")
    print("\nCredentials (values are never shown):")
    for var in ("ELEVENLABS_API_KEY", "ELEVENLABS_VOICE_ID", "ELEVENLABS_MODEL_ID", "ANTHROPIC_API_KEY"):
        print(f"  {var:<22} {'set' if env(var) else 'not set'}")
    print(f"\nLLM provider: {settings()['llm']['provider']}  ·  Publishing enabled: {settings()['publishing']['enabled']}")
    if env("ELEVENLABS_API_KEY"):
        try:
            from modules.elevenlabs_client import ElevenLabsClient
            sub = ElevenLabsClient(max_retries=0).get_subscription()
            used, lim = sub.get("character_count"), sub.get("character_limit")
            print(f"ElevenLabs    reachable · plan {sub.get('tier')} · {used:,}/{lim:,} characters used this period")
        except Exception as exc:  # noqa: BLE001
            print(f"ElevenLabs    NOT reachable: {exc}")
            ok = False
    else:
        print("ElevenLabs    skipped (no API key). See README → 'ElevenLabs setup'.")
    return 0 if ok else 1


def cmd_qc(a: argparse.Namespace) -> int:
    from modules.english_quality_control import run_english_qc
    report, corrected = run_english_qc(a.script, a.out, a.editor_review, autocorrect=not a.no_autocorrect,
                                        editor_revisions_applied=a.editor_revisions_applied)
    out = Path(a.out) if a.out else Path(a.script).parent / "qc"
    print(f"Status: {report.status}")
    for r in report.status_reasons:
        print(f"  - {r}")
    print("Scores: " + ", ".join(f"{k}={v}" for k, v in report.scores.items()))
    print(f"Pronunciation risk: {report.pronunciation_risk}")
    c = report.counts()
    print(f"Issues: {c['critical']} critical, {c['major']} major, {c['minor']} minor, {c['info']} info")
    print(f"Auto-corrections: {len(report.auto_corrections)}" + (f" -> {corrected}" if corrected else ""))
    print(f"Report: {out / 'english_qc_report.md'}")
    return 2 if report.status == "BLOCKED" else 0


def cmd_review(a: argparse.Namespace) -> int:
    from modules.english_quality_control import EnglishQC
    from modules.script_format import load_script
    from modules.script_review import apply_editor_revisions, request_editor_review
    from modules.llm import extract_json

    script = load_script(a.script)
    workdir = Path(a.workdir) if a.workdir else Path(a.script).parent
    if a.action == "prompt":
        report = EnglishQC().check_script(script)
        review = request_editor_review(script, report, workdir, a.provider)
        if review is not None:
            print(json.dumps({k: review.get(k) for k in ("verdict", "scores")}, indent=2))
        return 0
    review = extract_json(Path(a.review_json).read_text(encoding="utf-8"))
    out = apply_editor_revisions(script, review, Path(a.script).parent / "qc", f"{Path(a.script).stem}.edited")
    print(f"Revised script: {out}" if out else "No paragraph revisions in the review.")
    return 0


def cmd_voice(a: argparse.Namespace) -> int:
    from workflow import voice_selection as vs
    from modules.cost_tracker import ApprovalRequired, BudgetExceeded

    if a.action == "discover":
        d = vs.discover()
        s = d["subscription"]
        print(f"Plan: {s.get('tier')} · used {s.get('character_count')}/{s.get('character_limit')} characters")
        print("\nTTS models:")
        for m in d["models"]:
            print(f"  {m['model_id']:<28} {m['name']}  caps={ {k: v for k, v in m['caps'].items() if v} }")
        print("\nTop voices for the narrator profile:")
        for v in d["voices"][:12]:
            lab = v.get("labels") or {}
            print(f"  {v['fit_score']:>5}  {v['name']:<18} {v['voice_id']}  {lab.get('gender', '')} {lab.get('age', '')} "
                  f"{lab.get('accent', '')} {lab.get('use_case', '')}")
        return 0
    if a.action == "plan":
        p = vs.plan(model_id=a.model, voice_ids=a.voice_id or None)
        print(f"Model {p['model_id']} · settings {p['voice_settings']}")
        for n in p["settings_notes"]:
            print(f"  note: {n}")
        for c in p["candidates"]:
            print(f"  candidate: {c['name']} ({c['voice_id']}) fit={c['fit_score']}")
        print(f"Sample: {p['sample_words']} words / {p['sample_characters']} characters per voice")
        print(f"Estimated: {p['total_credits']:.0f} credits ≈ ${p['total_usd']:.2f} total "
              f"(remaining on account: {p['account_credits_remaining']})")
        print("To generate: python main.py voice test --approve-cost")
        return 0
    if a.action == "test":
        try:
            run = vs.run_samples(approve=a.approve_cost)
        except (ApprovalRequired, BudgetExceeded) as exc:
            print(str(exc))
            return 3
        print(f"Samples ready: {run}\nCompare: {run / 'comparison.md'}  ·  Listen: {run / 'listen.html'}")
        return 0
    if a.action == "approve":
        if not a.voice_id:
            print("--voice-id is required")
            return 1
        out = vs.approve_voice(a.voice_id[0], a.notes or "")
        print(f"Recorded: {out}\nNow set ELEVENLABS_VOICE_ID={a.voice_id[0]} in your .env")
        return 0
    return 1


def cmd_ideas(a: argparse.Namespace) -> int:
    from modules.idea_generator import IdeaBank, generate_ideas, import_ideas

    if a.action == "generate":
        res = generate_ideas(a.count, a.provider)
        if res:
            print(f"Added {len(res)} ideas.")
        return 0
    if a.action == "import":
        acc, rej = import_ideas(Path(a.file))
        print(f"Accepted {len(acc)}, rejected {len(rej)}")
        for r in rej:
            print(f"  rejected: {r['idea']} — {r['reason']}")
        return 0
    for i in IdeaBank().ideas:
        print(f"[{i.status:<13}] {i.id:<48} {i.format:<5} {i.working_title}")
    return 0


def cmd_project(a: argparse.Namespace) -> int:
    from modules.idea_generator import IdeaBank
    from modules.script_writer import create_project

    d = create_project(IdeaBank().get(a.idea_id))
    print(f"Project: {d}")
    return 0


def cmd_pipeline(a: argparse.Namespace) -> int:
    from workflow.production_pipeline import GateError, Project
    from workflow.publishing_workflow import PublishingDisabled
    from modules.cost_tracker import ApprovalRequired, BudgetExceeded

    p = Project(a.video_id)
    try:
        if a.action == "status":
            print(json.dumps(p.status(), indent=2))
        elif a.action == "script":
            from modules.script_writer import request_script
            out = request_script(a.video_id, a.provider)
            print(f"Script saved: {out}" if out else "")
        elif a.action == "research":
            probs = p.research_check()
            print(f"{len(probs)} research problem(s)")
            for x in probs:
                print(f"  - {x['severity']}: {x['message']}")
        elif a.action == "qc":
            r, path = p.english_qc(Path(a.editor_review) if a.editor_review else None, a.editor_revisions_applied)
            print(f"{r.status} {r.scores}\nReport: {p.dir / 'scripts' / 'qc' / 'english_qc_report.md'}")
        elif a.action == "approve-script":
            print(p.approve_script(a.by, a.notes or ""))
        elif a.action == "narrate":
            print(f"Narration manifest: {p.narrate(approve_cost=a.approve_cost)}")
        elif a.action == "produce":
            r = p.produce(aspect=a.aspect, final=a.final)
            print(f"Video: {r['video']}\nStoryboard: {r['storyboard']}\nFinal QC: {r['final_qc']['result']} "
                  f"({p.dir / 'reports' / 'final_qc.md'})")
        elif a.action == "approve-final":
            print(p.approve_final(a.by, Path(a.video), a.notes or ""))
        elif a.action == "compliance":
            from modules.compliance_check import check_project
            r = check_project(p.dir)
            print(f"Compliance: {r['result']} ({len(r['issues'])} item(s)) -> {p.dir / 'reports' / 'compliance.md'}")
            for x in r["issues"]:
                print(f"  - {x['severity']} [{x['area']}] {x['message'][:150]}")
        elif a.action == "retention":
            from modules.retention_check import check_project as retention_check
            r = retention_check(p.dir)
            print(f"Retention: {r['result']} -> {p.dir / 'reports' / 'retention.md'}")
            for x in r["issues"]:
                print(f"  - {x['severity']} [{x['rule']}] {x['message'][:160]}")
        elif a.action == "packaging":
            from modules.packaging_check import check_project as packaging_check
            r = packaging_check(p.dir)
            print(f"Packaging: {r['result']} -> {p.dir / 'reports' / 'packaging.md'}")
            for x in r["issues"]:
                print(f"  - {x['severity']} [{x['rule']}] {x['message'][:160]}")
        elif a.action == "package":
            from workflow.publishing_workflow import prepare_package
            print(f"Upload package (manual upload): {prepare_package(p.dir)}")
    except (GateError, ApprovalRequired, BudgetExceeded, PublishingDisabled, ValueError) as exc:
        print(f"Stopped: {exc}")
        return 3
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="main.py", description="The Human Side production pipeline")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("doctor").set_defaults(fn=cmd_doctor)

    q = sub.add_parser("qc", help="American English QC")
    q.add_argument("script")
    q.add_argument("--out")
    q.add_argument("--editor-review", help="editor_review.json to merge")
    q.add_argument("--no-autocorrect", action="store_true")
    q.add_argument("--editor-revisions-applied", action="store_true",
                   help="the script already contains the editor's paragraph rewrites")
    q.set_defaults(fn=cmd_qc)

    r = sub.add_parser("review", help="LLM/human editor review")
    r.add_argument("action", choices=["prompt", "apply"])
    r.add_argument("script")
    r.add_argument("review_json", nargs="?")
    r.add_argument("--workdir")
    r.add_argument("--provider")
    r.set_defaults(fn=cmd_review)

    v = sub.add_parser("voice", help="narrator selection")
    v.add_argument("action", choices=["discover", "plan", "test", "approve"])
    v.add_argument("--model")
    v.add_argument("--voice-id", action="append")
    v.add_argument("--approve-cost", action="store_true", help="explicitly approve the shown cost estimate")
    v.add_argument("--notes")
    v.set_defaults(fn=cmd_voice)

    i = sub.add_parser("ideas")
    i.add_argument("action", choices=["generate", "import", "list"])
    i.add_argument("file", nargs="?")
    i.add_argument("--count", type=int, default=10)
    i.add_argument("--provider")
    i.set_defaults(fn=cmd_ideas)

    pr = sub.add_parser("project")
    pr.add_argument("action", choices=["new"])
    pr.add_argument("idea_id")
    pr.set_defaults(fn=cmd_project)
    pl = sub.add_parser("pipeline", help="run a video project through the production stages")
    pl.add_argument("action", choices=["status", "script", "research", "qc", "compliance", "retention", "packaging", "approve-script", "narrate", "produce",
                                       "approve-final", "package"])
    pl.add_argument("video_id")
    pl.add_argument("--by", help="your name, for approvals")
    pl.add_argument("--notes")
    pl.add_argument("--video", help="final video path (approve-final)")
    pl.add_argument("--aspect", default="16:9", choices=["16:9", "9:16"])
    pl.add_argument("--final", action="store_true", help="full-quality render (default: fast preview)")
    pl.add_argument("--approve-cost", action="store_true")
    pl.add_argument("--editor-review")
    pl.add_argument("--editor-revisions-applied", action="store_true")
    pl.add_argument("--provider")
    pl.set_defaults(fn=cmd_pipeline)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.fn(args)
    except Exception as exc:  # clear message, details in logs/pipeline.log
        log.exception("Command failed")
        print(f"Error: {exc}\n(details in logs/pipeline.log)", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
