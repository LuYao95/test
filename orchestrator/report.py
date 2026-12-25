from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from orchestrator.paths import ARTIFACTS_DIR, LOGS_DIR
from orchestrator.reporting import build_summary_report, build_workflow_report


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="按 workflow_id 只读输出审计统计与治理报表")
    parser.add_argument("--workflow-id", default=None, help="只汇总指定 workflow_id")
    parser.add_argument("--all", action="store_true", help="汇总当前能发现的全部 workflow")
    parser.add_argument("--audit", default=str(LOGS_DIR / "audit.jsonl"), help="审计日志路径")
    parser.add_argument("--artifacts", default=str(ARTIFACTS_DIR), help="artifacts 根目录")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if bool(args.workflow_id) == bool(args.all):
        print("请指定 --workflow-id 或 --all 之一", file=sys.stderr)
        sys.exit(2)
    audit_path = Path(args.audit)
    artifacts_root = Path(args.artifacts)
    if args.workflow_id:
        report = build_workflow_report(args.workflow_id, audit_path=audit_path, artifacts_root=artifacts_root)
    else:
        report = build_summary_report(audit_path=audit_path, artifacts_root=artifacts_root)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
