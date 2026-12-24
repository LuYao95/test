from __future__ import annotations

from typing import Any, Protocol
from uuid import uuid4

from orchestrator.audit import utc_now


class HumanGateway(Protocol):
    def clarify(self, workflow_id: str, questions: list[str], issues: list[dict[str, Any]]) -> dict[str, Any]:
        ...

    def accept(self, workflow_id: str, review: dict[str, Any]) -> dict[str, Any]:
        ...

    def escalate(self, workflow_id: str, reason: str, artifact_refs: list[dict[str, str]]) -> dict[str, Any]:
        ...


def build_decision(
    workflow_id: str,
    decision: str,
    notes: str,
    answered_issue_ids: list[str] | None = None,
) -> dict[str, Any]:
    payload = {
        "decision_id": f"hd-{uuid4().hex[:8]}",
        "workflow_id": workflow_id,
        "decision": decision,
        "notes": notes,
        "decided_at": utc_now(),
    }
    if answered_issue_ids is not None:
        payload["answered_issue_ids"] = answered_issue_ids
    return payload


class CliHumanGateway:
    def clarify(self, workflow_id: str, questions: list[str], issues: list[dict[str, Any]]) -> dict[str, Any]:
        print("\n[人类门禁] 阻塞性需求澄清")
        for issue in issues:
            print(f"- {issue['issue_id']} [{issue['severity']}] {issue['description']}")
        answers = []
        for index, question in enumerate(questions, start=1):
            answer = input(f"Q{index}. {question}\n> ").strip()
            answers.append(f"{question} => {answer or '未回答'}")
        notes = "\n".join(answers) if answers else "无澄清问题"
        return {
            "decision": build_decision(
                workflow_id,
                "resolve",
                notes,
                answered_issue_ids=[issue["issue_id"] for issue in issues],
            ),
            "answers": answers,
        }

    def accept(self, workflow_id: str, review: dict[str, Any]) -> dict[str, Any]:
        print("\n[人类门禁] 最终验收")
        print(f"verdict={review.get('verdict')} review_id={review.get('review_id')}")
        raw = input("请输入 approve / reject / revise: ").strip().lower() or "approve"
        if raw not in {"approve", "reject", "revise"}:
            raw = "revise"
        notes = input("备注（可空）: ").strip()
        return {"decision": build_decision(workflow_id, raw, notes)}

    def escalate(self, workflow_id: str, reason: str, artifact_refs: list[dict[str, str]]) -> dict[str, Any]:
        print("\n[人类门禁] 异常裁决")
        print(f"原因: {reason}")
        for ref in artifact_refs:
            print(f"- {ref['type']}: {ref['ref']}@v{ref['version']}")
        raw = input("请输入 resolve / revise: ").strip().lower() or "resolve"
        if raw not in {"resolve", "revise"}:
            raw = "resolve"
        notes = input("备注（可空）: ").strip()
        return {"decision": build_decision(workflow_id, raw, notes)}


TEMPLATE_ANSWERS = {
    "该问题已由产品确认，可按常规安全默认实现，并在用例中标记假设。",
    "未回答",
}
FALLBACK_ANSWER_PREFIX = "按当前需求文档已写明规则执行"
TOPIC_COVERAGE_RULES = (
    (("会话", "过期", "登录态", "会话有效期", "登出"), ("2 小时", "2小时", "过期", "重定向")),
    (("锁定", "连续失败", "锁定多久", "解锁"), ("锁定", "解锁", "5 次", "15")),
    (("提示文案", "邮箱不存在", "失败提示"), ("邮箱或密码错误", "统一提示")),
    (("格式", "校验", "空值", "密码为空", "大小写", "首尾空格"), ("格式", "大小写", "空", "不计入", "本地部分")),
)

ISSUE_ID_ANSWERS = {
    "iss-001": "同一邮箱连续失败 5 次后锁定 15 分钟，到期自动解锁，失败计数清零。",
    "ISS-001": "同一邮箱连续失败 5 次后锁定 15 分钟，到期自动解锁，失败计数清零。",
    "ISSUE-001": "失败计数按规范化邮箱累计；同一邮箱连续失败 5 次后锁定 15 分钟。锁定期间再次失败不延长锁定、不增加计数。到期自动解锁，失败计数清零；解锁后再次连续失败 5 次会重新锁定。",
    "ISS-002": "邮箱必须符合本地部分@域名；匹配前去除首尾空格且不区分大小写。邮箱格式非法、邮箱未注册、密码为空时统一提示“邮箱或密码错误”，不进入首页，也不计入失败次数。",
    "ISSUE-002": "邮箱必须符合本地部分@域名；匹配前去除首尾空格且不区分大小写。邮箱格式非法、邮箱未注册、密码为空时统一提示“邮箱或密码错误”，不进入首页，也不计入失败次数。",
    "ISS-003": "失败时统一提示“邮箱或密码错误”，不区分具体原因。",
    "ISSUE-003": "失败时统一提示“邮箱或密码错误”，不区分具体原因。",
}

DEFAULT_CLARIFICATION_RULES = [
    (("失败计数", "永久累计", "时间窗口", "连续失败 5 次", "计数序列", "计数口径"), "失败计数按规范化邮箱永久累计，直到登录成功或锁定到期清零；不设时间窗口或衰减。同一规范化邮箱连续失败 5 次后锁定 15 分钟；锁定期间再次失败不延长锁定。到期自动解锁并清零计数，解锁后再次连续失败 5 次会重新锁定。"),
    (("锁定期间", "到期判定", "首次请求", "格式非法请求"), "锁定期间提交正确或错误密码都先做到期判定；到期后的首次有效登录请求先解锁清零再处理本次登录；格式非法请求不算首次请求，也不改变锁定状态。"),
    (("受保护页面", "相对路径", "非法示例"), "受保护页面为除 /login 外的需登录站内页面。站内相对路径必须以单个 / 开头，且不包含协议、主机名或 // 前缀；非法示例包括 https://evil.example 和 //evil.example。"),
    (("访问 `/login`", "会话有效性", "过期会话", "已登录访问"), "访问 /login 时先校验会话有效性；过期会话视为未登录并展示登录页；已登录访问 /login 直接进入 /home，不刷新会话过期时间。"),
    (("本地部分", "域名为空", "非 ASCII", "点号规则"), "邮箱本地部分和域名都不能为空；域名只允许 ASCII 标签，标签不能以连字符开头或结尾；点号规则为不能连续点、首尾点。"),
    (("组合字符", "代理对", "零宽", "密码长度计算"), "密码长度按 Unicode 码点计算；组合字符按码点计数；零宽字符计入长度；空格计入长度。"),
    (("禁用/未激活", "账号状态变更", "解锁后的登录"), "禁用或未激活账号在锁定期间仍提示“邮箱或密码错误”；解锁后若仍禁用或未激活，继续失败并重新计数；账号恢复正常后失败计数清零。"),
    (("时间基准", "立即失效", "多端会话独立性"), "会话从认证成功响应生成时开始计算 2 小时绝对过期；过期会话标识在下次校验时立即失效；多端会话相互独立，一端过期不影响另一端。"),
    (("原始值", "规范化值", "密码框清空"), "失败提示时邮箱输入框保留用户原始输入值，密码输入框清空。"),
    (("重复登录", "旧会话", "多标签页", "作用范围"), "重复登录只使同一浏览器或同一端的旧会话失效，不影响该账号其他端的独立会话；多标签页共享同一会话。"),
    (("恢复正常", "判定时点", "解除锁定"), "账号恢复正常由启用或激活立即生效，同时清零失败计数并解除锁定；恢复后首次失败从 1 开始。"),
    (("锁定期间提交正确密码", "不计数", "到期时间"), "锁定期间提交正确密码或错误密码都不增加失败计数，也不延长锁定到期时间。"),
    (("域名标签", "国际化域名", "非 ASCII"), "域名标签最长 63；长度统计不含点号；非 ASCII 或国际化域名一律视为格式非法。"),
    (("纯空格密码", "空密码", "长度不符"), "空密码和纯空格密码都按长度或不满足非空要求处理，提示“邮箱或密码错误”，不计入失败次数。"),
    (("查询串", "片段", "编码斜杠", "反斜杠", "路径穿越"), "回跳目标不允许查询串、片段、编码斜杠、反斜杠和路径穿越；非法目标在登录成功后回跳时判定，并改为回跳 /home。"),
    (("HttpOnly", "Secure", "SameSite", "Cookie"), "会话 Cookie 必须设置 HttpOnly、Secure、SameSite=Lax、Path=/，Max-Age=7200；过期后清除 Cookie；2 小时绝对过期由服务端判定。"),
    (("不存在路径", "静态资源", "API 路径"), "受保护页面为除 /login、静态资源和公开 API 外的需登录页面；访问不存在路径返回未找到；/login 发现会话失效时清除会话标识并展示登录页。"),
    (("失败计数", "跨会话", "规范化"), "失败计数按去除首尾空格且不区分大小写后的邮箱全局累计，跨会话、IP、设备共享，不设时间窗口。"),
    (("锁定期间", "延长锁定", "解锁后"), "锁定期间再次失败不延长锁定、不增加计数；解锁后失败计数从 0 开始。"),
    (("连续失败", "锁定多久", "锁定账户"), "同一邮箱连续失败 5 次后锁定 15 分钟，到期自动解锁，失败计数清零。"),
    (("邮箱格式非法", "邮箱未注册", "密码为空", "账号已锁定"), "邮箱格式非法、邮箱未注册、密码为空或账号已锁定时，统一提示“邮箱或密码错误”，不进入首页，也不计入失败次数。"),
    (("输入校验", "邮箱格式", "密码长度", "空值处理"), "邮箱必须符合本地部分@域名；匹配前去除首尾空格且不区分大小写。密码长度按已注册密码原样比对。邮箱格式非法、密码为空或空值提交时统一提示“邮箱或密码错误”，不进入首页，也不计入失败次数。"),
    (("提示文案", "密码错误", "邮箱不存在"), "失败时统一提示“邮箱或密码错误”，不区分具体原因。"),
    (("会话标识", "并发会话", "清理"), "会话标识通过 Cookie 传递；同一账号不限制并发会话数量；过期会话在下次校验时判定失效。"),
    (("Unicode", "码点", "字素"), "密码长度按 Unicode 码点计算。"),
    (("密码输入框", "清空", "展示位置"), "登录失败后清空密码输入框；锁定期间提示文案和展示位置与普通失败一致。"),
    (("邮箱格式校验", "大小写", "首尾空格", "规范化"), "邮箱必须符合本地部分@域名；匹配前去除首尾空格且不区分大小写。非法格式提示“邮箱或密码错误”，不计入失败次数。"),
    (("锁定期间", "正确密码", "提示文案"), "锁定期间即使密码正确，也提示“邮箱或密码错误”，不进入首页。"),
    (("会话保持", "跳转行为", "会话过期", "重新登录", "会话有效期", "登录态", "登出"), "登录成功后进入首页并建立会话。测试约定会话有效期 2 小时，过期后访问受保护页面重定向到登录页。"),
]


class ClarificationInvalid(ValueError):
    """澄清回答为空、套话或答非所问。"""


def _best_issue_id(question: str, issues: list[dict[str, Any]], index: int) -> str:
    best_id = ""
    best_score = 0
    for issue in issues:
        blob = " ".join(
            [
                str(issue.get("suggested_clarification") or ""),
                str(issue.get("description") or ""),
                str(issue.get("location") or ""),
            ]
        )
        score = sum(1 for token in ("失败", "计数", "锁定", "解锁", "邮箱", "密码", "会话", "提示", "格式", "过期") if token in question and token in blob)
        if score > best_score:
            best_score = score
            best_id = str(issue.get("issue_id") or "")
    if best_id:
        return best_id
    if index < len(issues):
        return str(issues[index].get("issue_id") or "")
    return ""


def answer_clarification_question(
    question: str,
    index: int,
    provided: list[str] | None,
    issue_id: str = "",
) -> str:
    if provided:
        if index < len(provided):
            return provided[index]
        return provided[-1]
    matched: list[tuple[int, str]] = []
    for keywords, answer in DEFAULT_CLARIFICATION_RULES:
        score = sum(1 for keyword in keywords if keyword in question)
        if score:
            matched.append((score, answer))
    if matched:
        best_score = max(score for score, _ in matched)
        answers: list[str] = []
        for score, answer in matched:
            if score == best_score or score >= 1 and _is_compound_clarification(question):
                if answer not in answers:
                    answers.append(answer)
        return " ".join(answers)
    if issue_id and issue_id in ISSUE_ID_ANSWERS:
        mapped = ISSUE_ID_ANSWERS[issue_id]
        if answer_addresses_question(question, mapped) and _answer_matches_question_topic(question, mapped):
            return mapped
    tokens = [token for token in ("失败", "计数", "锁定", "解锁", "邮箱", "密码", "会话", "提示", "登录", "过期", "禁用", "格式", "回跳", "Cookie") if token in question]
    if tokens:
        return "按当前需求文档已写明规则执行：" + "、".join(tokens) + "相关行为以文档验收标准为准。"
    return ""


def extract_answer_text(answer_line: str) -> str:
    if "=>" in answer_line:
        return answer_line.split("=>", 1)[1].strip()
    return answer_line.strip()


def _is_compound_clarification(question: str) -> bool:
    topics = (
        any(marker in question for marker in ("锁定", "连续失败", "计数")),
        any(marker in question for marker in ("提示", "文案")),
        any(marker in question for marker in ("格式", "校验", "空值", "密码为空")),
        any(marker in question for marker in ("会话", "过期", "登录态", "首页")),
    )
    return sum(1 for item in topics if item) >= 2


def _answer_matches_question_topic(question: str, answer: str) -> bool:
    validation_markers = ("输入校验", "邮箱格式", "密码长度", "空值", "格式非法", "大小写", "首尾空格")
    if any(marker in question for marker in validation_markers):
        return any(marker in answer for marker in ("本地部分", "大小写", "首尾空格", "格式非法", "不计入失败"))
    prompt_markers = ("提示文案", "邮箱不存在", "密码错误")
    if any(marker in question for marker in prompt_markers) and not any(marker in question for marker in validation_markers):
        return "邮箱或密码错误" in answer
    return True


def answer_addresses_question(question: str, answer: str) -> bool:
    question_tokens = [token for token in ("失败", "计数", "锁定", "解锁", "邮箱", "密码", "会话", "提示", "登录", "过期", "禁用", "格式", "回跳", "Cookie") if token in question]
    if not question_tokens:
        return True
    return any(token in answer for token in question_tokens)


def answer_covers_question_topics(question: str, answer: str) -> bool:
    for question_markers, answer_markers in TOPIC_COVERAGE_RULES:
        if any(marker in question for marker in question_markers) and not any(marker in answer for marker in answer_markers):
            return False
    return True


def is_incomplete_clarification_answer(answer: str) -> bool:
    text = (answer or "").strip()
    return (not text) or text in TEMPLATE_ANSWERS or text.startswith(FALLBACK_ANSWER_PREFIX)


def validate_clarification_answers(
    questions: list[str],
    answers: list[str],
    issues: list[dict[str, Any]],
) -> None:
    if questions and len(answers) != len(questions):
        raise ClarificationInvalid("澄清回答数量与问题数量不一致")
    blocking = [issue for issue in issues if issue.get("severity") == "blocker"]
    if blocking and not answers:
        raise ClarificationInvalid("阻塞问题缺少澄清回答")
    extracted = [extract_answer_text(item) for item in answers]
    if len(set(extracted)) == 1 and len(extracted) > 1:
        raise ClarificationInvalid("多个不同问题使用了同一条套话回答")
    for index, question in enumerate(questions):
        answer = extracted[index] if index < len(extracted) else ""
        if is_incomplete_clarification_answer(answer):
            raise ClarificationInvalid(f"问题缺少有效回答: {question}")
        if not answer_addresses_question(question, answer):
            raise ClarificationInvalid(f"回答未回应问题: {question}")
        if not answer_covers_question_topics(question, answer):
            raise ClarificationInvalid(f"回答未覆盖问题主题: {question}")


class ScriptedHumanGateway:
    def __init__(
        self,
        clarification_answers: list[str] | None = None,
        acceptance: str = "approve",
        escalation: str = "resolve",
    ) -> None:
        self.clarification_answers = clarification_answers
        self.acceptance = acceptance
        self.escalation = escalation
        self.calls: list[str] = []

    def clarify(self, workflow_id: str, questions: list[str], issues: list[dict[str, Any]]) -> dict[str, Any]:
        self.calls.append("clarify")
        answers = []
        for index, question in enumerate(questions):
            issue_id = _best_issue_id(question, issues, index)
            answer = answer_clarification_question(
                question,
                index,
                self.clarification_answers,
                issue_id=issue_id,
            )
            answers.append(f"{question} => {answer}")
        return {
            "decision": build_decision(
                workflow_id,
                "resolve",
                "\n".join(answers),
                answered_issue_ids=[issue["issue_id"] for issue in issues],
            ),
            "answers": answers,
        }

    def accept(self, workflow_id: str, review: dict[str, Any]) -> dict[str, Any]:
        self.calls.append("accept")
        return {"decision": build_decision(workflow_id, self.acceptance, "scripted acceptance")}

    def escalate(self, workflow_id: str, reason: str, artifact_refs: list[dict[str, str]]) -> dict[str, Any]:
        self.calls.append("escalate")
        return {"decision": build_decision(workflow_id, self.escalation, reason)}
