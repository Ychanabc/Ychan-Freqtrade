from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from typing import Any


_supported_locales = {"en", "zh_CN"}
_default_locale = "en"
_locale_ctx: ContextVar[str | None] = ContextVar("freqtrade_locale", default=None)


_translations: dict[str, dict[str, str]] = {
    "zh_CN": {
        "Simulated balances": "模拟余额",
        "starting trader ...": "正在启动交易程序...",
        "stopping trader ...": "正在停止交易程序...",
        "already running": "已经在运行",
        "already stopped": "已经停止",
        "Reloading config ...": "正在重新加载配置...",
        "paused, no more entries will occur from now. Run /start to enable entries.": (
            "已暂停, 从现在起不会再开新仓。运行 /start 以恢复开仓。"
        ),
        (
            "starting bot with trader in paused state, no entries will occur. "
            "Run /start to enable entries."
        ): "启动机器人并保持暂停状态, 不会开新仓。运行 /start 以恢复开仓。",
        "Bot is not in the correct state.": "机器人当前状态不允许该操作。",
        "Strategy not found": "未找到策略",
        "base64 encoded strategies are not allowed.": "不允许使用 base64 编码的策略。",
        "New Trade": "新交易",
        "New Trade filled": "新交易已成交",
        "Increasing position": "加仓",
        "Position increase filled": "加仓已成交",
        "Exited": "已退出",
        "Exiting": "正在退出",
        "Partially exited": "部分退出",
        "Partially exiting": "部分退出中",
        "Cancel": "取消",
        "Cancelling": "正在取消",
        "partial": "部分",
        "Order": "订单",
        "for": "用于",
        "Reason": "原因",
        "Protection": "保护",
        "triggered due to": "触发原因",
        "will be locked until": "将被锁定直到",
        "All pairs": "所有交易对",
        "Status": "状态",
        "Warning": "警告",
        "ERROR": "错误",
        "Which trade?": "选择交易?",
        "Which pair?": "选择交易对?",
        "Refresh": "刷新",
        "Updated": "更新于",
        "No active locks.": "没有活动锁定。",
        "Using whitelist": "正在使用白名单",
        "with": "包含",
        "pairs": "交易对",
        "Error": "错误",
        "Blacklist contains": "黑名单包含",
        "Open order canceled.": "已取消未成交订单。",
        "No open trade found.": "未找到持仓交易。",
        "No trades yet.": "暂无交易。",
        "Trade-id not set.": "未设置交易编号。",
        "Exit Reason": "退出原因",
        "Exits": "退出次数",
        "Wins": "盈利",
        "Losses": "亏损",
        "Draws": "持平",
        "Avg. Duration": "平均时长",
        "current": "当前",
        "max": "最大",
        "total stake": "总投入",
        "ID": "编号",
        "Pair": "交易对",
        "Until": "直到",
        "ROI": "收益率",
        "Stoploss": "止损",
        "Trail. Stop": "追踪止损",
        "Enter Signal": "进入信号",
        "Force Exit": "强制退出",
        "Emergency Exit": "紧急退出",
        "Profit %": "收益率%",
        "Trades": "交易数",
        "Close Date": "平仓时间",
        "Pair (ID)": "交易对 (ID)",
        "Pair (ID L/S)": "交易对 (ID 多/空)",
        "Profit": "收益",
        "Profit over the last": "最近",
        "recent trades": "最近交易",
        "Enter Tag": "入场标签",
        "Amount": "数量",
        "Direction": "方向",
        "Open Rate": "开仓价",
        "Current Rate": "当前价",
        "New ": "新",
        "Total": "总计",
        "Final Profit": "最终收益",
        "Cumulative Profit": "累计收益",
        "Exit Rate": "平仓价",
        "Remaining": "剩余",
        "Duration": "持仓时长",
        "min": "分钟",
        "Trade ID": "交易编号",
        "Current Pair": "当前交易对",
        "Short": "空",
        "Long": "多",
        "Total invested": "总投入",
        "Number of Entries": "入场次数",
        "Number of Exits": "退出次数",
        "Close Rate": "平仓价",
        "Open Date": "开仓时间",
        "Unrealized Profit": "浮动收益",
        "Close Profit": "平仓收益",
        "Realized Profit": "已实现收益",
        "Total Profit": "总收益",
        "Liquidation": "强平价",
        "Initial Stoploss": "初始止损",
        "Stoploss distance": "止损距离",
        "Open Order": "挂单",
        "Exit Reason Performance": "退出原因统计",
        "Shows the exit reason performance": "显示退出原因统计",
        "Shows combined entry tag + exit reason performance": "显示入场标签 + 退出原因综合统计",
        "This help message": "帮助信息",
        "List all open trades": "列出所有持仓交易",
        "List one trade": "列出单个交易",
        (
            "Lists last closed trades (limited to 10 "
            "by default)"
        ): (
            "列出最近已平仓交易 (默认最多 10 条)"
        ),
        (
            "Lists cumulative profit from all finished trades, "
            "over the last n days"
        ): (
            "列出最近 n 天所有已完成交易的累计收益"
        ),
        "Shows profit or loss per day, over the last n days": "按天统计最近 n 天的收益/亏损",
        "Shows statistics per week, over the last n weeks": "按周统计最近 n 周的数据",
        "Shows statistics per month, over the last n months": "按月统计最近 n 个月的数据",
        (
            "Shows Wins / losses by Sell reason as well as Avg. "
            "holding durations for buys and sells."
        ): (
            "按卖出原因统计胜/负, 并给出买入/卖出的平均持仓时长。"
        ),
        "Show version": "显示版本",
        "Last process": "最近一次处理时间",
        "Initial bot start": "机器人首次启动时间",
        "Last bot restart": "机器人最近重启时间",
        "Version": "版本",
        "Strategy version": "策略版本",
        "Bot Control": "机器人控制",
        "Current state": "当前状态",
        "Statistics": "统计",
        "Starts the trader": "启动交易",
        "Pause the new entries for trader, but handles open trades gracefully": (
            "暂停开新仓(持仓将继续正常处理)"
        ),
        "Stops the trader": "停止交易",
        "Stops entering, but handles open trades gracefully": (
            "停止开仓(持仓将继续正常处理)"
        ),
        "Instantly exits the given trade or all trades, regardless of profit": (
            "立即退出指定交易或全部交易(不考虑盈亏)"
        ),
        "Alias to /forceexit": "/forceexit 的别名",
        (
            "Instantly buys the given pair. Optionally takes a rate at which to buy "
            "(only applies to limit orders)."
        ): (
            "立即买入指定交易对(可选指定买入价, 仅限限价单)"
        ),
        (
            "Instantly shorts the given pair. Optionally takes a rate at which to sell "
            "(only applies to limit orders)."
        ): (
            "立即做空指定交易对(可选指定卖出价, 仅限限价单)"
        ),
        "Instantly delete the given trade in the database": "立即从数据库删除指定交易",
        "Reload trade from exchange Orders": "从交易所订单重新加载交易",
        "Cancels open orders for trade. Only valid when the trade has open orders.": (
            "取消该交易的未成交订单(仅当存在未成交订单时有效)"
        ),
        "Alias to /cancel_open_order": "/cancel_open_order 的别名",
        (
            "Show current whitelist. Optionally in order and/or only displaying the base "
            "currency of each pairing."
        ): (
            "显示当前白名单(可选排序/仅显示基础币)"
        ),
        "Show current blacklist, or adds one or more pairs to the blacklist.": (
            "显示当前黑名单, 或添加交易对到黑名单"
        ),
        "Delete pair / pattern from blacklist. Will reset on reload_conf.": (
            "从黑名单删除交易对/模式(重载配置后会重置)"
        ),
        "Reload configuration file": "重新加载配置文件",
        "Unlock this Pair (or this lock id if it's numeric)": "解锁该交易对(或数值型 lock id)",
        "Show running configuration": "显示当前运行配置",
        "Show currently locked pairs": "显示当前锁定的交易对",
        "Show bot managed balance per currency": "按币种显示机器人管理的余额",
        "Show account balance per currency": "按币种显示账户余额",
        "Show latest logs - defaults to 10": "显示最新日志(默认 10 条)",
        "Show number of active trades compared to allowed number of trades": (
            "显示当前持仓数量/允许的最大持仓数量"
        ),
        "Show latest process timestamp - defaults to 1970-01-01 00:00:00": (
            "显示最新进程时间戳(默认 1970-01-01 00:00:00)"
        ),
        (
            "Updates the user managed variable that represents the current market direction. "
            "If no direction is provided the currently set market direction will be output."
        ): (
            "更新用户维护的市场方向变量(如不提供方向则输出当前值)"
        ),
        "List custom_data for Trade ID & Key combo.": "列出指定交易 ID + Key 的 custom_data",
        "If no Key is supplied it will list all key-value pairs found for that Trade ID.": (
            "如果未提供 Key, 将列出该交易 ID 下所有键值对"
        ),
        "Lists one or more specific trades.": "列出一个或多个指定交易",
        "Separate multiple <trade_id> with a blank space.": "多个 <trade_id> 请用空格分隔",
        "will display trades in a table": "将以表格显示交易",
        "pending buy orders are marked with an asterisk (*)": "未成交买单将用 (*) 标记",
        "pending sell orders are marked with a double asterisk (**)": "未成交卖单将用 (**) 标记",
        "Trailing stop positive": "追踪止损触发值",
        "Trailing stop offset": "追踪止损偏移",
        "Only trail above offset": "仅在超过偏移后追踪",
        "Successfully updated market direction from *{old}* to *{new}*.": (
            "已将市场方向从 *{old}* 更新为 *{new}*。"
        ),
        "Invalid market direction provided.": "提供的市场方向无效。",
        "Valid market directions: *long, short, even, none*": (
            "可用的市场方向: *long, short, even, none*"
        ),
        "Currently set market direction: *{old}*": "当前市场方向: *{old}*",
        "Invalid usage of command /marketdir.": "/marketdir 命令用法不正确。",
        "Usage: */marketdir [short | long | even | none]*": (
            "用法: */marketdir [short | long | even | none]*"
        ),
        "Force exit canceled.": "已取消强制退出。",
        "Manually exiting Trade #{trade_id}, {pair}": "手动退出交易 #{trade_id}, {pair}",
        "Trade {trade_id} not found.": "未找到交易 {trade_id}。",
        "Force enter canceled.": "已取消强制开仓。",
        "Manually entering {order_side} for {pair}": "手动开仓 {order_side} 于 {pair}",
        "Please make sure to take care of this asset on the exchange manually.": (
            "请在交易所手动处理该资产。"
        ),
        "Found custom-data entries:": "已找到自定义数据条目:",
        "Found custom-data entry:": "已找到自定义数据条目:",
        "Key": "键",
        "Type": "类型",
        "Value": "值",
        "Create Date": "创建时间",
        "Update Date": "更新时间",
        "On": "开启",
        "Off": "关闭",
        "Max enter position adjustment": "最大加仓次数",
        "Message dropped because length exceeds maximum allowed characters: {max}": (
            "消息过长已丢弃, 超过最大允许字符数: {max}"
        ),
        "Didn't find any custom-data entries for Trade ID: `{trade_id}`": (
            "未找到交易 ID: `{trade_id}` 的自定义数据条目"
        ),
        " and Key: `{key}`.": " 以及键: `{key}`。",
    }
}


def get_supported_locales() -> set[str]:
    return set(_supported_locales)


def get_translations(locale: str | None = None) -> dict[str, str]:
    if locale is None:
        locale = get_locale()
    if locale not in _supported_locales:
        locale = _default_locale
    if locale == _default_locale:
        return {}
    return dict(_translations.get(locale, {}))


def set_default_locale(locale: str | None) -> None:
    global _default_locale
    if locale in _supported_locales:
        _default_locale = locale


def get_locale() -> str:
    return _locale_ctx.get() or _default_locale


@contextmanager
def locale_context(locale: str | None) -> Iterator[None]:
    if locale not in _supported_locales:
        locale = None
    token = _locale_ctx.set(locale)
    try:
        yield
    finally:
        _locale_ctx.reset(token)


def gettext(message: str, **kwargs: Any) -> str:
    locale = get_locale()
    translated = _translations.get(locale, {}).get(message, message)
    if kwargs:
        try:
            return translated.format(**kwargs)
        except Exception:
            return translated
    return translated


_ = gettext
