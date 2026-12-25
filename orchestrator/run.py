from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from llm.config import load_dotenv
from llm.errors import LLMConfigError
from orchestrator.human import CliHumanGateway, ScriptedHumanGateway
from orchestrator.human_queue import HumanQueueStore, QueueHumanGateway
from orchestrator.paths import EXAMPLES_DIR, LOGS_DIR
from orchestrator.runtime import Runtime
from orchestrator.state_machine import Orchestrator


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="运行产品文档审查与测试用例生成多智能体协作系统")
    parser.add_argument("--doc", default=str(EXAMPLES_DIR / "sample_doc.md"), help="产品文档路径")
    parser.add_argument("--mock", action="store_true", help="使用 Mock Agent（默认）")
    parser.add_argument("--real-llm", action="store_true", help="使用真实 LLM，缺少环境变量时直接失败")
    parser.add_argument("--auto-human", action="store_true", help="使用脚本化人类决策，便于无人值守跑通")
    parser.add_argument("--human-queue", action="store_true", help="使用文件队列人类门禁，配合 Web/IM 适配层")
    parser.add_argument("--workflow-id", default=None, help="可选工作流 ID")
    return parser.parse_args()


def main() -> None:
    load_dotenv()
    args = parse_args()
    if args.mock and args.real_llm:
        print("不能同时指定 --mock 和 --real-llm", file=sys.stderr)
        sys.exit(2)
    if args.auto_human and args.human_queue:
        print("不能同时指定 --auto-human 和 --human-queue", file=sys.stderr)
        sys.exit(2)
    if args.human_queue:
        human = QueueHumanGateway(HumanQueueStore(LOGS_DIR / "human_queue"))
    elif args.auto_human:
        human = ScriptedHumanGateway()
    else:
        human = CliHumanGateway()
    try:
        runtime = Runtime(mock=not args.real_llm, human=human)
        orchestrator = Orchestrator(runtime)
        result = orchestrator.run(str(Path(args.doc)), workflow_id=args.workflow_id)
    except LLMConfigError as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(2)
    print(json.dumps({"workflow_id": result["workflow_id"], "state": result["state"]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
