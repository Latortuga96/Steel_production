"""Commands: validate-data, run, report, package, all. Use --help for options."""

import argparse
import json
import sys
from pathlib import Path

from .common import json_safe, load_config, write_json


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="QAIrbon steelworks activity and conditional production study"
    )
    subs = parser.add_subparsers(dest="command", required=True)
    for name, help_text in [
        ("validate-data", "Inventory and validate every raster"),
        ("run", "Extract activity, detect changes and compute production scenarios"),
        ("report", "Build the two-page English PDF from existing results"),
        ("package", "Verify results and write outputs/submission.zip"),
        ("all", "Complete audit, analysis, tests, PDF, verification and submission.zip"),
    ]:
        sub = subs.add_parser(name, help=help_text)
        sub.add_argument("--config", type=Path, default=Path("config.example.yaml"))
        sub.add_argument(
            "--data", type=Path, help="Override separately supplied satellite data directory"
        )
        sub.add_argument("--output", type=Path, help="Override output directory")
    args = parser.parse_args(argv)
    config = None
    try:
        config = load_config(args.config, args.data, args.output)
        out = config["output_dir"]
        out.mkdir(parents=True, exist_ok=True)
        if args.command == "validate-data":
            from .inventory import validate_data

            _, result = validate_data(config)
        if args.command in ["run", "all"]:
            from .pipeline import execute

            result = execute(config)
        if args.command == "all":
            from .delivery import run_tests

            run_tests(config)
        if args.command in ["report", "all"]:
            from .reporting import build_report

            result = build_report(config)
            print("Report:", result["path"], f"({result['pages']} pages)", flush=True)
        if args.command in ["package", "all"]:
            from .delivery import package

            if args.command == "all":
                from .delivery import verify

                verification = verify(config)
                status = json.loads((out / "run_status.json").read_text(encoding="utf-8"))
                status["status"] = "complete"
                status["stages_completed"].append(
                    {
                        "stage": 5,
                        "evidence": f"{verification['tests_passed']} tests passed; {verification['report_pages']}-page report and output consistency verified",
                    }
                )
                write_json(out / "run_status.json", status)
            if args.command == "all":
                (out / "run_failure.json").unlink(missing_ok=True)
            result = package(config)
            print("Completed:", json.dumps(json_safe(result), indent=2), flush=True)
        elif args.command == "validate-data":
            print(json.dumps(result, indent=2), flush=True)
        return 0
    except (FileNotFoundError, ValueError, RuntimeError, AssertionError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        if config is not None:
            write_json(
                config["output_dir"] / "run_failure.json",
                {
                    "status": "failed",
                    "command": args.command,
                    "reason": str(exc),
                    "note": "Do not claim completed results from this failed invocation; prior artifacts may be stale.",
                },
            )
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
