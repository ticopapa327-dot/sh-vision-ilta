from __future__ import annotations


def build_insights(result: dict) -> list[dict]:
    query_type = result.get("query_type")
    summary = result.get("summary", {})
    eta = summary.get("预计到港", "待更新")
    if result.get("source") == "真实免费入口":
        return [
            {"title": "当前阶段", "text": "系统已识别查询对象，并生成合规官方/公开查询入口。"},
            {"title": "关键动作", "text": "打开真实免费查询入口，粘贴编号后在原平台核验最新节点。"},
            {"title": "合规提示", "text": "免费模式不抓取私有平台、不伪造实时节点，最终结果以官方页面为准。"},
        ]
    if query_type == "container":
        return [
            {"title": "当前阶段", "text": "货物已进入海运跟踪流程，下一关键节点通常是中转港或目的港到港。"},
            {"title": "关键时间", "text": f"请重点关注预计到港：{eta}。"},
            {"title": "风险提示", "text": "如中转港变更或预计到港长期不更新，应联系货代复核船期。"},
        ]
    if query_type == "bill":
        return [
            {"title": "当前阶段", "text": "提单维度用于查看整票货物节点，必要时还应追踪对应箱号。"},
            {"title": "关键时间", "text": f"目的港预计到港：{eta}。"},
            {"title": "风险提示", "text": "若报关、舱单、放单节点缺失，建议向货代确认单证状态。"},
        ]
    return [
        {"title": "当前阶段", "text": "船舶定位用于判断船在哪里，不等于货物一定在船上。"},
        {"title": "关键时间", "text": f"船舶预计到港：{eta}。"},
        {"title": "风险提示", "text": "船名可能重名，正式核验应优先使用国际海事组织编号或水上移动通信业务标识码。"},
    ]


def build_checklist(result: dict) -> list[dict]:
    query_type = result.get("query_type")
    carrier = result.get("business", {}).get("carrier", {}).get("name", "承运人")
    if query_type == "container":
        return [
            {"title": "核对箱号", "text": "确认四位字母和七位数字无空格、无横杠、无 O/0 混淆。"},
            {"title": "复核船司", "text": f"用{carrier}官方入口再次核验最新节点和预计到港。"},
            {"title": "关注异常", "text": "重点看中转港、预计到港是否变化，状态停滞超过 48 小时需联系货代。"},
            {"title": "记录结果", "text": "把当前状态、预计到港、查询时间复制到业务跟进表。"},
        ]
    if query_type == "bill":
        return [
            {"title": "核对提单", "text": "确认提单号来自提单草稿、订舱确认书或放单邮件。"},
            {"title": "补充箱号", "text": "若只显示订舱信息，向货代索要对应箱号继续追踪。"},
            {"title": "检查单证", "text": "关注报关、舱单、放单、清关节点是否齐全。"},
            {"title": "同步收货方", "text": "目的港临近到港时同步代理或收货人准备清关提货。"},
        ]
    return [
        {"title": "核对船舶", "text": "优先使用国际海事组织编号或水上移动通信业务标识码，避免同名船误判。"},
        {"title": "复核货物", "text": "船舶位置不等于货物位置，仍需用箱号或提单号确认货物是否已装船。"},
        {"title": "关注航速", "text": "航速、航线或预计到港明显异常时，复核是否改船、绕航或港口拥堵。"},
        {"title": "保存证据", "text": "记录船名、航次、当前位置、预计到港和查询时间。"},
    ]


def build_copy_summary(result: dict) -> str:
    summary = result.get("summary", {})
    query = result.get("query", {})
    carrier = result.get("business", {}).get("carrier", {}).get("name", "暂未识别")
    free_links = result.get("business", {}).get("free_query_links") or []
    first_link = free_links[0] if free_links else {}
    return "\n".join(
        [
            "ILTA 查询摘要",
            f"查询对象：{query.get('text', '待更新')}",
            f"查询类型：{query.get('type_label', '待更新')}",
            f"承运人/船公司：{carrier}",
            f"当前状态：{summary.get('当前状态') or summary.get('当前位置') or '待更新'}",
            f"起运港/始发港：{summary.get('起运港') or summary.get('始发港') or '待更新'}",
            f"目的港：{summary.get('目的港', '待更新')}",
            f"预计到港：{summary.get('预计到港', '待更新')}",
            f"免费入口：{first_link.get('name', '待更新')} {first_link.get('url', '')}".strip(),
            "建议：打开免费入口后粘贴查询对象，按官方/公开平台结果记录最新节点。",
        ]
    )


def build_progress(result: dict) -> list[dict]:
    query_type = result.get("query_type")
    timeline = result.get("timeline", [])
    if query_type == "vessel":
        steps = ["离港", "航行", "中转", "到港"]
    elif query_type == "bill":
        steps = ["订舱", "报关", "装船", "中转", "到港"]
    else:
        steps = ["订舱", "装船", "起航", "中转", "到港", "提货"]
    if isinstance(result.get("progress_done"), int):
        current_index = max(0, min(result["progress_done"], len(steps) - 1))
        return [{"name": step, "done": index <= current_index} for index, step in enumerate(steps)]
    current_index = 0
    for item in timeline:
        item_step = str(item.get("step", ""))
        item_status = str(item.get("status", ""))
        if "预计" in item_status or "待更新" in item_status:
            continue
        for index, step in enumerate(steps):
            if step in item_step:
                current_index = max(current_index, index)
    return [{"name": step, "done": index <= current_index} for index, step in enumerate(steps)]
