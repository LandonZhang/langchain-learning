"""虚构的“星河科技员工手册”与一个本地 BM25 检索器，供第 14、15 节代替内部检索服务。"""

import math
import re
from collections import Counter

HANDBOOK = [
    ("HR-01", "差旅住宿标准", "员工出差住宿按城市等级报销：一线城市（北京、上海、广州、深圳）每晚不超过 600 元；二线城市每晚不超过 450 元；其他城市每晚不超过 350 元。"),
    ("HR-02", "差旅超标审批", "住宿或交通费用超出标准时，必须在出行前通过 OA 提交“超标申请”，由直属上级和部门负责人两级审批。未提前审批的超标部分由员工自行承担。"),
    ("HR-03", "报销时限", "所有费用须在发生后 30 天内提交报销，逾期需部门负责人书面说明原因。发票抬头须为“星河科技有限公司”。"),
    ("HR-04", "年假规定", "入职满一年的员工享有 10 天年假，满五年 15 天。年假须提前 3 个工作日在 OA 申请，当年未休年假可顺延至次年 3 月底。"),
    ("HR-05", "远程办公", "员工每周最多可申请 2 天远程办公，需在周报中说明工作安排。远程办公期间须保持即时通讯在线。"),
    ("HR-06", "加班与调休", "工作日加班不发放加班费，可按 1:1 申请调休；法定节假日加班按国家规定支付 3 倍工资。调休须在 3 个月内使用。"),
    ("HR-07", "餐饮补贴", "出差期间每天餐补 100 元，无需发票；在公司食堂就餐的员工每月补贴 300 元。"),
    ("HR-08", "培训预算", "每位员工每年有 3000 元外部培训预算，参加培训前须提交申请，结束后提交学习总结。"),
    ("IT-01", "设备采购", "笔记本电脑每 3 年可申请更换一次，标准配置为 16GB 内存。特殊岗位需要更高配置时，由部门负责人审批。"),
    ("IT-02", "信息安全", "禁止在代码、文档和聊天记录中明文保存密钥与密码；密钥必须存放在公司密钥管理系统。发现泄露须在 1 小时内上报安全团队。"),
]


def _bigrams(text: str) -> list[str]:
    chars = re.sub(r"[^\w]", "", text.lower())
    return [chars[i : i + 2] for i in range(len(chars) - 1)]


_DOC_TOKENS = [_bigrams(title + content) for _, title, content in HANDBOOK]
_AVG_LEN = sum(map(len, _DOC_TOKENS)) / len(_DOC_TOKENS)
_DOC_FREQ = Counter(token for tokens in _DOC_TOKENS for token in set(tokens))


def search_handbook(query: str, top_k: int = 2, max_chars: int = 200, k1: float = 1.5, b: float = 0.75) -> str:
    """BM25 检索员工手册（按相邻两个字切分），返回最多 top_k 条、每条最多 max_chars 字符的结果。"""
    query_tokens = set(_bigrams(query))
    scored = []
    for (doc_id, title, content), tokens in zip(HANDBOOK, _DOC_TOKENS):
        tf = Counter(tokens)
        score = sum(
            math.log(1 + (len(HANDBOOK) - _DOC_FREQ[t] + 0.5) / (_DOC_FREQ[t] + 0.5))
            * tf[t] * (k1 + 1) / (tf[t] + k1 * (1 - b + b * len(tokens) / _AVG_LEN))
            for t in query_tokens
            if t in tf
        )
        if score > 0:
            scored.append((score, doc_id, title, content))
    hits = sorted(scored, reverse=True)[:top_k]
    return "\n".join(f"[{d}] {t}：{c[:max_chars]}" for _, d, t, c in hits) or "未检索到相关资料。"
