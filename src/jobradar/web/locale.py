"""Chinese labels for dashboard-owned values; job and company text stays as supplied."""

# ruff: noqa: RUF001 - Chinese punctuation is intentional in interface copy.

from __future__ import annotations

import re

from jobradar.sinks.email_template import Reason

LABELS = {
    "New": "新岗位",
    "Shortlisted": "已收藏",
    "Resume ready": "简历已就绪",
    "Applied": "已投递",
    "Interview": "面试中",
    "Offer": "录用意向",
    "Rejected": "已拒绝",
    "Skipped": "不感兴趣",
    "Hidden": "已隐藏",
    "Not a job": "非招聘信息",
    "Needs a look": "待核实",
    "Just found": "刚发现",
    "Being scored": "评分中",
    "Jobs (not hidden)": "岗位（不含隐藏）",
    "Everything": "全部记录",
    "All": "全部",
    "Eligible": "符合条件",
    "Remote or hybrid": "远程或混合办公",
    "Internships": "实习",
    "Closing soon": "即将截止",
    "Newest first": "最新优先",
    "Oldest first": "最早优先",
    "Best match": "匹配度优先",
    "Most relevant": "相关度优先",
    "Any score": "不限分数",
    "Any time": "不限时间",
    "Last 24 h": "最近 24 小时",
    "Last 3 days": "最近 3 天",
    "Last week": "最近一周",
    "Last month": "最近一个月",
    "Company boards": "企业招聘板",
    "Watched pages": "监测页面",
    "Added by you": "手动添加",
    "Email": "邮件",
    "Dashboard": "控制台",
    "Watching": "监测正常",
    "Needs attention": "需要处理",
    "Late": "更新延迟",
    "Not checked": "尚未检查",
    "Paused": "已暂停",
    "Checks are off": "监测已关闭",
    "Waiting for the first read": "等待首次读取",
    "No successful read recently": "近期没有成功读取",
    "Last read succeeded": "上次读取成功",
    "Never": "从未",
    "Found": "已发现",
    "Pending": "待处理",
    "Running": "处理中",
    "Done": "已完成",
    "Failed": "失败",
    "I applied": "我已投递",
    "Shortlist": "收藏岗位",
    "Not interested": "不感兴趣",
    "I followed up": "我已跟进",
    "Interview invite": "面试邀请",
    "Online test": "在线测试",
    "Rejection": "拒绝通知",
    "Role not stated": "未注明岗位",
    "Company not stated": "未注明公司",
    "title": "职位",
    "name": "名称",
    "company": "公司",
    "location": "地点",
    "dates": "起止时间",
    "url": "链接",
    "stack": "技术栈",
    "context": "项目背景",
    "school": "学校",
    "degree": "学历",
    "field": "专业",
    "graduation_year": "毕业年份",
    "cgpa": "绩点",
    "Location": "工作地点",
    "Work mode": "工作方式",
    "Type": "岗位类型",
    "Experience": "经验要求",
    "Batch": "毕业届别",
    "Degree": "学历要求",
    "Salary": "薪资",
    "Closes": "截止时间",
    "Posted": "发布时间",
    "Remote": "远程",
    "Hybrid": "混合办公",
    "Onsite": "线下办公",
    "Internship": "实习",
    "Skills you have": "已掌握的技能",
    "Role fits what you want": "岗位匹配目标",
    "Right level for you": "经验要求匹配",
    "Location works": "地点匹配",
    "Must have": "必备",
    "In its skill list": "技能列表中提到",
    "One of": "多选一",
    "Nice to have": "加分项",
    "You're covered": "你已具备",
    "Any one of a few": "多选一",
    "Board": "招聘板",
    "Page": "页面",
    "Next digest, so far": "当前摘要",
    "Morning digest": "早间摘要",
    "Afternoon digest": "午间摘要",
    "Evening digest": "晚间摘要",
    "So far": "当前",
    "AI read the whole job": "AI 阅读了岗位全文",
    "Rules (a hard filter)": "规则筛选",
    "Skills only (no AI)": "仅技能匹配",
    "Eligibility unclear": "申请条件待核实",
    "Not a fit": "不匹配",
    "Weak fit": "匹配度较低",
    "Partial fit": "部分匹配",
    "Good fit": "匹配度较高",
    "Strong fit": "高度匹配",
    "skills only": "仅依据技能匹配",
    "Covered by your skills": "已掌握替代技能",
}

MONTHS = {"Jan": "1月", "Feb": "2月", "Mar": "3月", "Apr": "4月", "May": "5月",
          "Jun": "6月", "Jul": "7月", "Aug": "8月", "Sep": "9月", "Oct": "10月",
          "Nov": "11月", "Dec": "12月"}  # fmt: skip


def zh(value: object) -> str:
    """Translate only labels authored by the dashboard, not arbitrary job text."""
    raw = str(value)
    if raw in LABELS:
        return LABELS[raw]
    if raw == "just now":
        return "刚刚"
    if " · " in raw and not raw.startswith("Your applications: "):
        return " · ".join(zh(part) for part in raw.split(" · "))
    if raw.startswith("Not eligible"):
        return "不符合申请条件" + raw[len("Not eligible") :]
    if match := re.fullmatch(r"Scored (\d+)\+", raw):
        return f"匹配分数 ≥{match.group(1)}"
    if match := re.fullmatch(r"The one job naming (.+) takes (.+) instead, which you have\.", raw):
        return f"提到 {match.group(1)} 的这个岗位也接受你已掌握的 {match.group(2)}。"
    if match := re.fullmatch(
        r"None of these (\d+) jobs needs (.+): each takes (.+), which you have\.", raw
    ):
        return (
            f"这 {match.group(1)} 个岗位都接受你已掌握的 {match.group(3)}，无需 {match.group(2)}。"
        )
    if match := re.fullmatch(
        r"(\d+) of (\d+) jobs ask for (.+) outright(?:, and (\d+) more call it a plus)?\.", raw
    ):
        extra = f"；另有 {match.group(4)} 个将其列为加分项" if match.group(4) else ""
        return f"{match.group(2)} 个岗位中有 {match.group(1)} 个明确要求 {match.group(3)}{extra}。"
    if match := re.fullmatch(
        r"(\d+) of (\d+) jobs take (.+) instead, which you already have\. "
        r"Only (\d+) really needs? (.+)\.",
        raw,
    ):
        return (
            f"{match.group(2)} 个岗位中有 {match.group(1)} 个接受你已掌握的 "
            f"{match.group(3)}；只有 {match.group(4)} 个真正要求 {match.group(5)}。"
        )
    if match := re.fullmatch(
        r"(\d+) of (\d+) jobs take any one of (.+)\. Get good at one "
        r"and these are covered; the rest ask for it outright or as a plus\.",
        raw,
    ):
        return (
            f"{match.group(2)} 个岗位中有 {match.group(1)} 个接受 {match.group(3)} 中的任意一项。"
        )
    if raw.startswith("Named most often with it: "):
        return "最常同时提到：" + raw[len("Named most often with it: ") :].replace(
            " jobs)", " 个岗位)"
        ).replace("Also once each:", "另有各出现一次：")
    if raw.startswith("Named once each: "):
        return "各出现一次：" + raw[len("Named once each: ") :]
    if raw.startswith("you have "):
        return "你已掌握 " + raw[len("you have ") :]
    if match := re.fullmatch(
        r"(.+): (must have|in its skill list|one of|nice to have|you're covered)", raw
    ):
        return f"{match.group(1)}：{zh(match.group(2).capitalize())}"
    if match := re.fullmatch(r"(\d+)% of (.+)", raw):
        return f"占上一阶段的 {match.group(1)}%"
    if match := re.fullmatch(r"(\d+) applications? from (\d+) sources?\. (.+)", raw):
        tail = match.group(3)
        if tail == "None has reached an interview yet.":
            tail = "暂未进入面试。"
        elif next_round := re.fullmatch(r"(\d+) reached the next round\.", tail):
            tail = f"其中 {next_round.group(1)} 个进入下一轮。"
        return f"来自 {match.group(2)} 个来源的 {match.group(1)} 次投递。{tail}"
    if match := re.fullmatch(r"(\d+) with a resume ready", raw):
        return f"{match.group(1)} 个简历已就绪"
    if match := re.fullmatch(r"(\d+) due for a follow-up", raw):
        return f"{match.group(1)} 个需要跟进"
    if match := re.fullmatch(r"(\d+) replied", raw):
        return f"{match.group(1)} 个已回复"
    if match := re.fullmatch(r"waiting (\d+) days? on average", raw):
        return f"平均等待 {match.group(1)} 天"
    if raw == "No resumes built yet":
        return "尚未生成简历"
    if raw == "Prepare, then set Offer or Rejected":
        return "准备面试，之后更新结果"
    for english, chinese in (
        ("Shortlisted", "已收藏"),
        ("Marked as applied", "已标记为投递"),
        ("Skipped", "已标记为不感兴趣"),
        ("Follow-up noted", "已记录跟进"),
        ("Moved to Interview", "已进入面试"),
        ("Moved to Offer", "已记录录用意向"),
        ("Marked as rejected", "已标记为拒绝"),
    ):
        if raw.startswith(english + ": "):
            return chinese + "：" + raw[len(english) + 2 :]
    if raw.startswith("Follow-up noted for "):
        return "已记录跟进：" + raw[len("Follow-up noted for ") :]
    if raw.startswith("Now ") and ": " in raw:
        status, title = raw[4:].split(": ", 1)
        return f"状态已更新为{zh(status)}：{title}"
    if raw.startswith("Already "):
        return "当前已是" + zh(raw[8:].rstrip(".")) + "。"
    if raw.startswith("Not changed: "):
        return "状态未更改。请在岗位详情页手动修改。"
    if raw.startswith("Unknown action ") or raw.endswith(" isn't a status you set."):
        return "无法识别该操作或状态。"
    if raw.startswith("Your applications: "):
        line = raw[len("Your applications: ") :]
        for english, chinese in (
            ("shortlisted", "已收藏"),
            ("applied", "已投递"),
            ("interviews", "面试中"),
            ("offers", "录用意向"),
        ):
            line = re.sub(rf"\b{english}\b", chinese, line)
        return "投递进度：" + line.replace(" since then", "（此后新增）")
    if raw.startswith("Saved config.yaml"):
        return "设置已保存。重启 jobradar run 后生效。"
    if raw == "Nothing to change: these are your current answers.":
        return "设置没有变化。"
    if raw.startswith("Not saved: "):
        return "未保存：请检查输入内容。"
    if raw == "basics.name is missing":
        return "请填写姓名。"
    if match := re.fullmatch(r"Good (morning|afternoon|evening)(?:, (.+))?\.", raw):
        part = {"morning": "早上好", "afternoon": "下午好", "evening": "晚上好"}
        if match.group(2):
            return f"{match.group(2)}，{part[match.group(1)]}。"
        return part[match.group(1)] + "。"
    no_new = r"Nothing new scored (\d+)\+ in the last (\d+) days\. I'll keep looking\."
    if match := re.fullmatch(no_new, raw):
        return f"近 {match.group(2)} 天暂无匹配分数 ≥{match.group(1)} 的新岗位。我会继续查找。"
    if match := re.fullmatch(r"(\d+) good matches waiting\. The best is (.+), a (\d+)\.", raw):
        return (
            f"有 {match.group(1)} 个高匹配岗位待查看。"
            f"最高分：{match.group(2)}，{match.group(3)} 分。"
        )
    if match := re.fullmatch(r"One good match waiting\. The best is (.+), a (\d+)\.", raw):
        return f"有 1 个高匹配岗位待查看：{match.group(1)}，{match.group(2)} 分。"
    for pattern, unit in ((r"^(\d+) min ago$", "分钟前"), (r"^(\d+) h ago$", "小时前"),
                          (r"^(\d+) days ago$", "天前")):  # fmt: skip
        if match := re.fullmatch(pattern, raw):
            return match.group(1) + unit
    if raw.startswith("since "):
        raw = "自 " + raw[6:]
    raw = raw.replace(" to ", " 至 ")
    for weekday, label in (("Mon", "周一"), ("Tue", "周二"), ("Wed", "周三"),
                           ("Thu", "周四"), ("Fri", "周五"), ("Sat", "周六"),
                           ("Sun", "周日")):  # fmt: skip
        raw = re.sub(rf"\b{weekday}\b", label, raw)
    for period, label in (("Morning", "早间"), ("Afternoon", "午间"),
                          ("Evening", "晚间")):  # fmt: skip
        raw = re.sub(rf"\b{period}\b", label, raw)
    for month, label in MONTHS.items():
        raw = re.sub(rf"\b(\d{{1,2}}) {month}\b", rf"{label}\1日", raw)
    return raw


def take_zh(reason: Reason) -> str:
    """Summarize structured match reasons without translating employer text."""
    parts: list[str] = []
    if reason.fit:
        parts.append(zh(reason.fit))
    if reason.eligible is True:
        parts.append("符合申请条件")
    elif reason.eligible is False:
        parts.append(zh(reason.eligibility or "Not eligible"))
    elif reason.eligibility:
        parts.append("申请条件待核实")
    if reason.place and reason.place_ok:
        parts.append(f"工作地点 {reason.place} 符合要求")
    elif reason.place_ok is False:
        parts.append("工作地点不符合要求")
    if reason.have:
        parts.append("已掌握 " + "、".join(reason.have))
    if reason.missing:
        parts.append("尚缺少 " + "、".join(reason.missing))
    if reason.unsure:
        parts.append("分数待核实")
    return "；".join(parts) + "。" if parts else "岗位信息不足，暂时无法判断。"
