from __future__ import annotations

from pathlib import Path

import pytest

from llm.gateway import FakeLLMClient
from orchestrator.human import ScriptedHumanGateway, answer_clarification_question
from orchestrator.paths import AGENTS_DIR
from orchestrator.runtime import Runtime
from orchestrator.state_machine import Orchestrator
from orchestrator.validator import SchemaValidationError, SchemaValidator
from tests.test_llm_gateway_contract import _config
from tests.test_schema_validation import _valid_case_review, _valid_review


def _major_review() -> dict:
    return {
        "schema_version": "1.0",
        "agent_role": "requirement_reviewer",
        "review_id": "rr-major",
        "doc_ref": "doc",
        "overall_status": "partial",
        "issues": [
            {
                "issue_id": "ISS-001",
                "severity": "major",
                "location": "邮箱格式",
                "description": "邮箱字符集未完全展开",
                "impact": "边界覆盖可能不完整",
                "suggested_clarification": "请明确邮箱字符集",
            }
        ],
        "blocking_count": 0,
        "major_count": 1,
        "minor_count": 0,
        "clarification_questions": ["请明确邮箱字符集"],
        "unverified_assumptions": ["假设邮箱按常规 ASCII 规则校验。"],
    }


def _core_path_case_set() -> dict:
    cases = [
        {
            "case_id": "TC-001",
            "title": "登录成功",
            "requirement_refs": ["REQ-001"],
            "priority": "P0",
            "coverage_type": "normal",
            "preconditions": ["账号存在"],
            "steps": ["输入正确邮箱和密码并提交"],
            "expected_results": ["登录成功，进入 /home"],
            "test_data": ["email=user@example.com"],
            "assumption_flags": [],
        },
        {
            "case_id": "TC-002",
            "title": "失败提示",
            "requirement_refs": ["REQ-001"],
            "priority": "P0",
            "coverage_type": "negative",
            "preconditions": ["账号存在"],
            "steps": ["输入错误密码并提交"],
            "expected_results": ["提示邮箱或密码错误"],
            "test_data": ["password=WrongPass1"],
            "assumption_flags": [],
        },
        {
            "case_id": "TC-003",
            "title": "连续失败后锁定并在到期后解锁",
            "requirement_refs": ["REQ-001"],
            "priority": "P0",
            "coverage_type": "boundary",
            "preconditions": ["账号未锁定"],
            "steps": ["连续失败 5 次后确认锁定", "推进时钟到锁定到期后解锁并登录"],
            "expected_results": ["锁定期间正确密码仍失败", "解锁后可登录成功"],
            "test_data": ["lock=15分钟"],
            "assumption_flags": [],
        },
        {
            "case_id": "TC-004",
            "title": "会话过期后重定向登录页",
            "requirement_refs": ["REQ-001"],
            "priority": "P0",
            "coverage_type": "boundary",
            "preconditions": ["用户已登录"],
            "steps": ["推进时钟到会话过期后访问 /home"],
            "expected_results": ["会话过期后重定向到 /login"],
            "test_data": ["session=2小时"],
            "assumption_flags": [],
        },
    ]
    return {
        "schema_version": "1.0",
        "agent_role": "test_case_writer",
        "generation_status": "draft_ready",
        "doc_ref": "doc",
        "case_set_ref": "cases",
        "assumptions_used": [],
        "cases": cases,
        "traceability_matrix": [{"requirement_id": "REQ-001", "case_ids": [item["case_id"] for item in cases]}],
        "coverage_summary": {"normal": 1, "boundary": 2, "negative": 1, "permission": 0, "other": 0},
    }


def _writer_case_set(password_label: str = "长度 7 密码：Passw0r") -> dict:
    return {
        "schema_version": "1.0",
        "agent_role": "test_case_writer",
        "generation_status": "draft_ready",
        "doc_ref": "doc",
        "case_set_ref": "cases",
        "assumptions_used": [],
        "cases": [
            {
                "case_id": "TC-004",
                "title": "密码长度不符",
                "requirement_refs": ["REQ-001"],
                "priority": "P1",
                "coverage_type": "negative",
                "preconditions": ["账号存在"],
                "steps": ["输入错误长度密码并提交"],
                "expected_results": ["提示邮箱或密码错误"],
                "test_data": [password_label],
                "assumption_flags": [],
            }
        ],
        "traceability_matrix": [{"requirement_id": "REQ-001", "case_ids": ["TC-004"]}],
        "coverage_summary": {"normal": 0, "boundary": 0, "negative": 1, "permission": 0, "other": 0},
    }


def test_requirement_prompt_defines_grading_boundary() -> None:
    prompt = (AGENTS_DIR / "requirement_reviewer" / "prompt.txt").read_text(encoding="utf-8")
    assert "blocker" in prompt
    assert "major" in prompt
    assert "minor" in prompt
    assert "不得单独作为 blocker" in prompt
    assert "不得静默忽略" in prompt


def test_implementation_detail_major_does_not_block(workspace: dict[str, Path]) -> None:
    review = _major_review()
    case_set = _core_path_case_set()
    case_review = _valid_case_review("pass")
    case_review["coverage_matrix"][0]["case_ids"] = ["TC-001", "TC-002", "TC-003", "TC-004"]
    human = ScriptedHumanGateway()
    runtime = Runtime(
        mock=False,
        human=human,
        artifacts_root=workspace["artifacts"],
        audit_path=workspace["audit"],
        idempotency_path=workspace["idempotency"],
        llm_client=FakeLLMClient([review, case_set, case_review]),
        llm_config=_config(),
    )
    result = Orchestrator(runtime).run(str(workspace["doc"]), workflow_id="wf-major-partial")
    assert result["req_review"]["overall_status"] == "partial"
    assert "clarify" not in human.calls
    assert result["state"] == "COMPLETED"


def test_missing_core_policy_still_blocks(workspace: dict[str, Path]) -> None:
    runtime = Runtime(
        mock=True,
        human=ScriptedHumanGateway(),
        artifacts_root=workspace["artifacts"],
        audit_path=workspace["audit"],
        idempotency_path=workspace["idempotency"],
    )
    result = Orchestrator(runtime).run(str(workspace["doc"]), workflow_id="wf-core-blocked")
    assert result["req_review"]["overall_status"] == "blocked"
    assert result["req_review"]["blocking_count"] >= 1


def test_blocked_without_blocker_is_rejected() -> None:
    validator = SchemaValidator()
    review = _valid_review()
    review["issues"][0]["severity"] = "major"
    review["blocking_count"] = 0
    review["major_count"] = 1
    with pytest.raises(SchemaValidationError):
        validator.validate_agent_output("requirement_reviewer", review)


def test_silent_major_is_rejected() -> None:
    validator = SchemaValidator()
    review = _major_review()
    review["clarification_questions"] = []
    review["unverified_assumptions"] = []
    with pytest.raises(SchemaValidationError) as exc:
        validator.validate_agent_output("requirement_reviewer", review)
    assert "major issue" in str(exc.value)


def test_paraphrased_major_question_is_accepted() -> None:
    validator = SchemaValidator()
    review = {
        "schema_version": "1.0",
        "agent_role": "requirement_reviewer",
        "review_id": "rr-paraphrase",
        "doc_ref": "doc",
        "overall_status": "blocked",
        "issues": [
            {
                "issue_id": "ISS-001",
                "severity": "blocker",
                "location": "锁定",
                "description": "连续失败后的处理策略尚未写明",
                "impact": "无法编写锁定用例",
                "suggested_clarification": "请明确锁定策略",
            },
            {
                "issue_id": "ISS-003",
                "severity": "major",
                "location": "账号密码登录",
                "description": "未说明邮箱与密码的输入校验规则（如邮箱格式、大小写敏感性、首尾空格处理、密码长度/字符集）及空值提交行为。",
                "impact": "边界覆盖不完整",
                "suggested_clarification": "请明确邮箱格式校验、大小写与空格处理规则、密码输入约束，以及空值或格式非法时的提示与是否计入失败次数。",
            },
        ],
        "blocking_count": 1,
        "major_count": 1,
        "minor_count": 0,
        "clarification_questions": [
            "连续失败多少次后锁定？",
            "邮箱与密码的输入校验规则是什么（格式、大小写、空格、长度）？空值或格式非法时如何提示，是否计入失败次数？",
        ],
        "unverified_assumptions": ["假设邮箱匹配不区分大小写且忽略首尾空格。"],
    }
    validator.validate_agent_output("requirement_reviewer", review)


def test_unmapped_second_major_is_rejected() -> None:
    validator = SchemaValidator()
    review = _major_review()
    review["issues"].append(
        {
            "issue_id": "ISS-002",
            "severity": "major",
            "location": "会话过期",
            "description": "会话过期起算点未写明",
            "impact": "过期边界可能无法判定",
            "suggested_clarification": "请明确会话过期起算点",
        }
    )
    review["major_count"] = 2
    with pytest.raises(SchemaValidationError) as exc:
        validator.validate_agent_output("requirement_reviewer", review)
    assert "ISS-002" in str(exc.value)


def test_reviewer_prompt_quantifies_core_path_boundary() -> None:
    prompt = (AGENTS_DIR / "test_case_reviewer" / "prompt.txt").read_text(encoding="utf-8")
    assert "核心路径清单固定为" in prompt
    assert "成功登录、失败提示、锁定、解锁、会话过期" in prompt
    assert "次要缺口可写入 gaps，不得单独导致 verdict=fail" in prompt
    assert "完全没有对应可执行用例，不得仅因核心路径已覆盖而 verdict=pass" in prompt
    assert "用例内部事实不一致" in prompt


def test_pass_with_defects_is_rejected() -> None:
    validator = SchemaValidator()
    review = _valid_case_review("pass")
    review["defects"] = [
        {
            "case_id": "TC-004",
            "defect_type": "other",
            "detail": "长度标注错误",
            "suggested_fix": "改正测试数据长度",
        }
    ]
    with pytest.raises(SchemaValidationError):
        validator.validate_agent_output("test_case_reviewer", review)


def test_tc004_length_mismatch_is_rejected() -> None:
    validator = SchemaValidator()
    case_set = _writer_case_set("长度 33 密码：Passw0rd!Passw0rd!Passw0rd!Passw0rd!")
    with pytest.raises(SchemaValidationError) as exc:
        validator.validate_agent_output("test_case_writer", case_set)
    assert "claimed length 33" in str(exc.value)
    assert "actual length 36" in str(exc.value)


def test_pass_review_rejects_length_mismatch_case_set() -> None:
    validator = SchemaValidator()
    review = _valid_case_review("pass")
    review["coverage_matrix"][0]["case_ids"] = ["TC-004"]
    case_set = _writer_case_set("长度 33 密码：Passw0rd!Passw0rd!Passw0rd!Passw0rd!")
    with pytest.raises(SchemaValidationError):
        validator.validate_review_coverage(review, case_set)


def test_matching_length_label_passes() -> None:
    validator = SchemaValidator()
    validator.validate_agent_output("test_case_writer", _writer_case_set())


def test_long_password_before_length_label_is_not_truncated() -> None:
    validator = SchemaValidator()
    case_set = _writer_case_set("32 位密码：Passw0rdPassw0rdPassw0rdPassw0rd")
    case_set["cases"][0]["preconditions"] = [
        "已注册用户密码 Passw0rdPassw0rdPassw0rdPassw0rd（32 位）。"
    ]
    validator.validate_agent_output("test_case_writer", case_set)


def test_unrelated_prior_password_is_not_bound_to_later_length_claim() -> None:
    validator = SchemaValidator()
    case_set = _writer_case_set("正确密码：Passw0rd")
    case_set["cases"][0]["steps"] = [
        "先用正确密码 Passw0rd 登录成功。随后提交错误密码 WrongPass1，长度为 10 个字符。"
    ]
    validator.validate_agent_output("test_case_writer", case_set)


def test_clock_token_is_not_treated_as_password_length() -> None:
    validator = SchemaValidator()
    case_set = _writer_case_set("错误密码：WrongPass1（10 位）")
    case_set["cases"][0]["steps"] = ["密码输入 WrongPass1（10 位），锁定起点 T0+24h"]
    validator.validate_agent_output("test_case_writer", case_set)


def test_path_token_is_not_treated_as_password_length() -> None:
    validator = SchemaValidator()
    case_set = _writer_case_set("8 字符密码：Passw0rd")
    case_set["cases"][0]["expected_results"] = ["8 个字符密码登录成功，页面跳转到 /home"]
    validator.validate_agent_output("test_case_writer", case_set)


def test_character_count_label_mismatch_is_rejected() -> None:
    validator = SchemaValidator()
    case_set = _writer_case_set("33 字符密码：Passw0rd1Passw0rd1Passw0rd1Passw")
    with pytest.raises(SchemaValidationError) as exc:
        validator.validate_agent_output("test_case_writer", case_set)
    assert "claimed length 33" in str(exc.value)
    assert "actual length 32" in str(exc.value)


def test_failure_count_conflict_is_rejected() -> None:
    validator = SchemaValidator()
    case_set = _writer_case_set()
    case_set["cases"][0]["steps"] = ["连续失败 5 次后提交正确密码"]
    case_set["cases"][0]["expected_results"] = ["连续失败 4 次后账户锁定"]
    with pytest.raises(SchemaValidationError) as exc:
        validator.validate_agent_output("test_case_writer", case_set)
    assert "conflicting failure counts" in str(exc.value)


def test_negated_redirect_is_not_treated_as_failed_login() -> None:
    validator = SchemaValidator()
    case_set = _writer_case_set()
    case_set["cases"][0]["expected_results"] = [
        "登录成功，页面跳转到 /home。",
        "访问 /home 进入 /home，未重定向到 /login。",
    ]
    validator.validate_agent_output("test_case_writer", case_set)


def test_mixed_login_state_is_rejected() -> None:
    validator = SchemaValidator()
    case_set = _writer_case_set()
    case_set["cases"][0]["expected_results"] = ["登录成功并进入 /home，同时不进入 /home"]
    with pytest.raises(SchemaValidationError) as exc:
        validator.validate_agent_output("test_case_writer", case_set)
    assert "mixes successful and failed login states" in str(exc.value)


def test_pass_missing_core_lock_path_is_rejected() -> None:
    validator = SchemaValidator()
    review = _valid_case_review("pass")
    review["coverage_matrix"][0]["case_ids"] = ["TC-001"]
    case_set = _core_path_case_set()
    case_set["cases"] = [case_set["cases"][0], case_set["cases"][1]]
    doc = "用户登录。密码错误提示失败。连续失败后锁定并解锁。会话 2 小时过期。"
    with pytest.raises(SchemaValidationError) as exc:
        validator.validate_review_coverage(review, case_set, doc)
    assert "missing core path" in str(exc.value)
    assert "锁定" in str(exc.value)


def test_pass_missing_clarified_session_path_is_rejected() -> None:
    validator = SchemaValidator()
    review = _valid_case_review("pass")
    review["coverage_matrix"][0]["case_ids"] = ["TC-001", "TC-002", "TC-003"]
    case_set = _core_path_case_set()
    case_set["cases"] = [case for case in case_set["cases"] if case["case_id"] != "TC-004"]
    case_set["traceability_matrix"][0]["case_ids"] = ["TC-001", "TC-002", "TC-003"]
    doc = "用户登录。密码错误提示失败。连续失败后的处理策略尚未写明。"
    notes = "登录成功后的会话有效期是什么？ => 登录成功后进入首页并建立会话。测试约定会话有效期 2 小时，过期后访问受保护页面重定向到登录页。"
    with pytest.raises(SchemaValidationError) as exc:
        validator.validate_review_coverage(review, case_set, doc, clarification_notes=notes)
    assert "missing clarified path" in str(exc.value)
    assert "会话过期" in str(exc.value)


def test_pass_with_secondary_gap_is_allowed() -> None:
    validator = SchemaValidator()
    review = _valid_case_review("pass")
    review["coverage_matrix"][0]["case_ids"] = ["TC-001", "TC-002", "TC-003", "TC-004"]
    review["gaps"] = [
        {
            "requirement_ref": "REQ-001",
            "gap_type": "weak_case",
            "detail": "未验证解锁后再次锁定",
            "suggested_fix": "可补充解锁后再次连续失败 5 次的用例",
        }
    ]
    doc = "用户登录。密码错误提示失败。连续失败后锁定并解锁。会话 2 小时过期。"
    validator.validate_review_coverage(review, _core_path_case_set(), doc)


def test_auto_human_prefers_issue_id_mapping() -> None:
    answer = answer_clarification_question("请补充该规则。", 0, None, issue_id="iss-001")
    assert "锁定" in answer
    assert "15 分钟" in answer
    format_answer = answer_clarification_question("请补充该规则。", 0, None, issue_id="ISSUE-002")
    assert "邮箱格式非法" in format_answer
    email_rule = answer_clarification_question(
        "邮箱格式校验规则是什么？是否忽略大小写和首尾空格？邮箱不存在时的提示是否与密码错误一致？",
        0,
        None,
        issue_id="ISSUE-002",
    )
    assert "首尾空格" in email_rule
    assert "大小写" in email_rule
    assert "不计入失败次数" in email_rule


def test_auto_human_answers_compound_format_and_session_question() -> None:
    answer = answer_clarification_question(
        "邮箱格式校验规则、密码为空或格式非法时的处理方式是什么？登录成功后跳转目标是否固定为首页，会话保持要求是什么？",
        0,
        None,
    )
    assert "不计入失败次数" in answer
    assert "2 小时" in answer


def test_auto_human_prefers_validation_answer_over_generic_prompt() -> None:
    answer = answer_clarification_question(
        "邮箱不存在、邮箱格式非法、密码为空等异常输入应如何处理，提示文案是否区分具体原因？",
        0,
        None,
    )
    assert "不计入失败次数" in answer
    session = answer_clarification_question("登录成功后的会话有效期、登出与登录态失效规则是什么？", 0, None)
    assert "2 小时" in session


def test_auto_human_answers_validation_question_even_if_issue_id_is_swapped() -> None:
    question = "邮箱和密码的输入校验规则是什么（邮箱格式、密码长度、空值处理），校验失败时如何提示？"
    answer = answer_clarification_question(question, 2, None, issue_id="ISS-003")
    assert "本地部分@域名" in answer
    assert "不计入失败次数" in answer
    assert answer != "失败时统一提示“邮箱或密码错误”，不区分具体原因。"


def test_auto_human_mapping_covers_common_issue_ids() -> None:
    from orchestrator.human import ISSUE_ID_ANSWERS

    for issue_id in ("iss-001", "ISS-001", "ISSUE-001", "ISS-002", "ISSUE-002", "ISS-003", "ISSUE-003"):
        assert issue_id in ISSUE_ID_ANSWERS
        assert ISSUE_ID_ANSWERS[issue_id].strip()
    lock_answer = answer_clarification_question(
        "连续失败后的处理策略是什么？请明确失败次数阈值、计数周期与重置条件、触发后的状态、计数维度及解锁方式。",
        0,
        None,
        issue_id="ISSUE-001",
    )
    assert "5 次" in lock_answer
    assert "15 分钟" in lock_answer
    empty_answer = answer_clarification_question("空邮箱或空密码提交时的预期行为是什么？", 0, None)
    assert "空密码" in empty_answer
    session_answer = answer_clarification_question("登录成功后的会话保持与跳转行为是什么？", 0, None)
    assert "2 小时" in session_answer


def test_clarified_lock_policy_does_not_fail_review(workspace: dict[str, Path]) -> None:
    review = {
        "schema_version": "1.0",
        "agent_role": "requirement_reviewer",
        "review_id": "rr-clarify-pass",
        "doc_ref": "doc",
        "overall_status": "blocked",
        "issues": [
            {
                "issue_id": "ISSUE-001",
                "severity": "blocker",
                "location": "锁定",
                "description": "连续失败后的处理策略尚未写明",
                "impact": "无法编写锁定用例",
                "suggested_clarification": "请明确锁定策略",
            }
        ],
        "blocking_count": 1,
        "major_count": 0,
        "minor_count": 0,
        "clarification_questions": ["连续失败多少次后锁定？锁定多久？"],
        "unverified_assumptions": [],
    }
    case_set = _core_path_case_set()
    case_review = _valid_case_review("pass")
    case_review["coverage_matrix"][0]["case_ids"] = ["TC-001", "TC-002", "TC-003", "TC-004"]
    client = FakeLLMClient([review, case_set, case_review])
    runtime = Runtime(
        mock=False,
        human=ScriptedHumanGateway(),
        artifacts_root=workspace["artifacts"],
        audit_path=workspace["audit"],
        idempotency_path=workspace["idempotency"],
        llm_client=client,
        llm_config=_config(),
    )
    result = Orchestrator(runtime).run(str(workspace["doc"]), workflow_id="wf-clarified-pass")
    assert result["state"] == "COMPLETED"
    assert result["req_review"]["overall_status"] == "blocked"
    assert result["case_review"]["verdict"] == "pass"
    notes = client.calls[-1]["messages"][1]["content"]
    assert "clarification_notes" in notes
    assert "15 分钟" in notes
    assert "锁定策略未定义" not in (result["case_review"].get("return_items") or [])


def test_clarification_ref_is_visible_to_reviewer(workspace: dict[str, Path]) -> None:
    review = {
        "schema_version": "1.0",
        "agent_role": "requirement_reviewer",
        "review_id": "rr-pass",
        "doc_ref": "doc",
        "overall_status": "blocked",
        "issues": [
            {
                "issue_id": "ISS-001",
                "severity": "blocker",
                "location": "锁定",
                "description": "锁定策略未定义",
                "impact": "无法编写用例",
                "suggested_clarification": "请明确锁定策略",
            }
        ],
        "blocking_count": 1,
        "major_count": 0,
        "minor_count": 0,
        "clarification_questions": ["连续失败多少次后锁定？锁定多久？"],
        "unverified_assumptions": [],
    }
    case_set = _core_path_case_set()
    case_review = _valid_case_review("pass")
    case_review["coverage_matrix"][0]["case_ids"] = ["TC-001", "TC-002", "TC-003", "TC-004"]
    client = FakeLLMClient([review, case_set, case_review])
    runtime = Runtime(
        mock=False,
        human=ScriptedHumanGateway(),
        artifacts_root=workspace["artifacts"],
        audit_path=workspace["audit"],
        idempotency_path=workspace["idempotency"],
        llm_client=client,
        llm_config=_config(),
    )
    result = Orchestrator(runtime).run(str(workspace["doc"]), workflow_id="wf-clarify-visible")
    assert result["state"] == "COMPLETED"
    user_content = client.calls[-1]["messages"][1]["content"]
    assert "clarification_ref" in user_content
    assert "clarification_notes" in user_content
    assert "锁定" in user_content
