# -*- coding: utf-8 -*-

import requests

from api import ApiError

##############################################################################################################################

# 客户端展示的用量区间, 与服务端 /api/usage 的 range 保持一致
USAGE_RANGES = ("today", "7d")

USAGE_RANGE_LABELS = {
    "today": "今日",
    "7d": "近 7 天",
}

##############################################################################################################################

def formatTokenCount(value) -> str:
    """
    紧凑展示 token 数 (128K / 2.1M), 非法值返回占位符
    """
    try:
        count = int(value)
    except (TypeError, ValueError):
        return "-"
    if count >= 1_000_000:
        text = f"{count / 1_000_000:.2f}".rstrip("0").rstrip(".")
        return f"{text}M"
    if count >= 1_000:
        text = f"{count / 1_000:.1f}".rstrip("0").rstrip(".")
        return f"{text}K"
    return str(count)


def formatCost(value) -> str:
    """
    美元成本: 小额保留 4 位小数, 便于观察单次调用
    """
    try:
        cost = float(value)
    except (TypeError, ValueError):
        return "-"
    return f"${cost:.4f}" if abs(cost) < 1 else f"${cost:.2f}"


def usageTotals(summary) -> dict:
    """
    取出 /api/usage 响应中的 totals, 缺失时返回空字典
    """
    totals = summary.get("totals") if isinstance(summary, dict) else None
    return totals if isinstance(totals, dict) else {}


def formatUsageLine(rangeName: str, summary) -> str:
    """
    状态栏单行文本: 今日 12.3K tokens · $0.0123
    """
    label = USAGE_RANGE_LABELS.get(rangeName, rangeName)
    if not isinstance(summary, dict):
        return f"{label}: 用量不可用"
    totals = usageTotals(summary)
    tokens = int(totals.get("tokensIn") or 0) + int(totals.get("tokensOut") or 0)
    text = f"{label}: {formatTokenCount(tokens)} tokens · {formatCost(totals.get('costUsd'))}"
    if int(totals.get("estimatedCalls") or 0) > 0:
        text += " · 含估算"
    return text


def loadUsage(api, ranges = USAGE_RANGES) -> dict:
    """
    拉取各区间用量; 单个区间失败时返回 None, 不影响其他区间
    """
    usage = {}
    for rangeName in ranges:
        try:
            usage[rangeName] = api.getUsage(rangeName)
        except (ApiError, requests.RequestException):
            usage[rangeName] = None
    return usage

##############################################################################################################################