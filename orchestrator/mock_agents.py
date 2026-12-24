from __future__ import annotations

from typing import Any


class MockAgents:
    def __init__(self, reviewer_always_fail: bool = False) -> None:
        self.reviewer_always_fail = reviewer_always_fail
        self.review_calls = 0

    def requirement_reviewer(self, doc_ref: str, doc_text: str, workflow_id: str = "") -> dict[str, Any]:
        blocked = "尚未写明" in doc_text or "未定义" in doc_text or "策略" in doc_text
        if blocked:
            return {
                "schema_version": "1.0",
                "agent_role": "requirement_reviewer",
                "review_id": "rr-001",
                "doc_ref": doc_ref,
                "overall_status": "blocked",
                "issues": [
                    {
                        "issue_id": "iss-001",
                        "severity": "blocker",
                        "location": "验收标准",
                        "description": "连续失败后的锁定策略未定义",
                        "impact": "无法编写边界与锁定相关测试用例",
                        "suggested_clarification": "连续失败多少次后锁定账户？锁定多久？",
                    }
                ],
                "blocking_count": 1,
                "major_count": 0,
                "minor_count": 0,
                "clarification_questions": ["连续失败多少次后锁定账户？锁定多久？"],
                "unverified_assumptions": [],
            }
        return {
            "schema_version": "1.0",
            "agent_role": "requirement_reviewer",
            "review_id": "rr-001",
            "doc_ref": doc_ref,
            "overall_status": "clear",
            "issues": [],
            "blocking_count": 0,
            "major_count": 0,
            "minor_count": 0,
            "clarification_questions": [],
            "unverified_assumptions": [],
        }

    def test_case_writer(
        self,
        doc_ref: str,
        case_set_ref: str,
        clarification_notes: str,
        assumptions: list[str],
        return_items: list[dict[str, Any]] | None = None,
        workflow_id: str = "",
        req_review: dict[str, Any] | None = None,
        clarification_resolved: bool = False,
    ) -> dict[str, Any]:
        expected_lock = "连续失败 5 次后锁定 15 分钟"
        if clarification_notes:
            expected_lock = clarification_notes.split("=>")[-1].strip() or expected_lock
        steps = [
            "打开登录页",
            "输入正确邮箱和错误密码并提交，重复至阈值",
        ]
        expected = [
            "停留在登录页并提示密码错误",
            f"达到阈值后账户锁定：{expected_lock}",
        ]
        if return_items:
            steps.append("等待锁定时间结束后再次使用正确密码登录")
            expected.append("锁定解除后可成功进入首页")
        return {
            "schema_version": "1.0",
            "agent_role": "test_case_writer",
            "generation_status": "draft_ready",
            "doc_ref": doc_ref,
            "case_set_ref": case_set_ref,
            "assumptions_used": assumptions,
            "cases": [
                {
                    "case_id": "TC-REQ-001-001",
                    "title": "正确账号密码登录成功",
                    "requirement_refs": ["REQ-001"],
                    "priority": "P0",
                    "coverage_type": "normal",
                    "preconditions": ["用户已注册且账户未锁定"],
                    "steps": ["打开登录页", "输入正确邮箱和密码并提交"],
                    "expected_results": ["进入首页"],
                    "test_data": ["邮箱=user@example.com", "密码=Passw0rd!"],
                    "assumption_flags": [],
                },
                {
                    "case_id": "TC-REQ-001-002",
                    "title": "连续失败后锁定账户",
                    "requirement_refs": ["REQ-001"],
                    "priority": "P0",
                    "coverage_type": "boundary",
                    "preconditions": ["用户已注册且账户未锁定"],
                    "steps": steps,
                    "expected_results": expected,
                    "test_data": ["邮箱=user@example.com", "错误密码=bad-password"],
                    "assumption_flags": assumptions,
                },
            ],
            "traceability_matrix": [
                {"requirement_id": "REQ-001", "case_ids": ["TC-REQ-001-001", "TC-REQ-001-002"]}
            ],
            "coverage_summary": {
                "normal": 1,
                "boundary": 1,
                "negative": 0,
                "permission": 0,
                "other": 0,
            },
        }

    def test_case_reviewer(
        self,
        doc_ref: str,
        case_set_ref: str,
        case_set: dict[str, Any],
        revision_attempt: int,
        workflow_id: str = "",
        clarification_notes: str = "",
        clarification_ref: str = "",
        assumptions_ref: str = "",
    ) -> dict[str, Any]:
        self.review_calls += 1
        coverage_matrix = [
            {
                "requirement_ref": "REQ-001",
                "coverage_type": "normal",
                "case_ids": ["TC-REQ-001-001"],
                "status": "covered",
            },
            {
                "requirement_ref": "REQ-001",
                "coverage_type": "boundary",
                "case_ids": ["TC-REQ-001-002"],
                "status": "covered" if revision_attempt > 0 else "partial",
            },
        ]
        should_fail = self.reviewer_always_fail or revision_attempt == 0
        if should_fail:
            return {
                "schema_version": "1.0",
                "agent_role": "test_case_reviewer",
                "review_id": f"crv-{self.review_calls:03d}",
                "reviewed_case_set_ref": case_set_ref,
                "doc_ref": doc_ref,
                "verdict": "fail",
                "coverage_matrix": coverage_matrix,
                "gaps": [
                    {
                        "requirement_ref": "REQ-001",
                        "gap_type": "weak_case",
                        "detail": "锁定用例未覆盖解锁后重新登录",
                        "suggested_fix": "补充锁定到期后使用正确密码登录的步骤和预期",
                    }
                ],
                "defects": [],
                "redundancies": [],
                "return_items": [
                    {
                        "target_type": "case",
                        "target_id": "TC-REQ-001-002",
                        "reason": "边界用例缺少解锁后的可执行步骤",
                        "suggested_fix": "增加等待锁定时间结束并再次登录的步骤与预期",
                    }
                ],
                "human_escalation_reason": None,
            }
        return {
            "schema_version": "1.0",
            "agent_role": "test_case_reviewer",
            "review_id": f"crv-{self.review_calls:03d}",
            "reviewed_case_set_ref": case_set_ref,
            "doc_ref": doc_ref,
            "verdict": "pass",
            "coverage_matrix": coverage_matrix,
            "gaps": [],
            "defects": [],
            "redundancies": [],
            "return_items": [],
            "human_escalation_reason": None,
        }
