const panes = {
    container: document.querySelector("#container-pane"),
    vessel: document.querySelector("#vessel-pane"),
    bill: document.querySelector("#bill-pane"),
};

const endpoints = window.ILTA_ENDPOINTS || {
    query: "/api/query",
    history: "/api/history",
    terms: "/api/terms",
    channels: "/api/channels",
    prefixes: "/api/prefixes",
};

const map = window.L ? L.map("map", { zoomControl: true }).setView([31.1, 121.9], 4) : null;
if (map) {
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        maxZoom: 18,
        attribution: "&copy; OpenStreetMap",
    }).addTo(map);
} else {
    document.querySelector("#map").innerHTML = '<div class="empty-state py-3">地图组件加载失败，不影响物流状态查询。</div>';
}

let mapLayers = [];

function setLoading(isLoading) {
    document.querySelector("#queryButton").disabled = isLoading;
    document.querySelector(".button-text").classList.toggle("d-none", isLoading);
    document.querySelector(".spinner-border").classList.toggle("d-none", !isLoading);
}

function showToast(message) {
    const toastEl = document.querySelector("#appToast");
    toastEl.querySelector(".toast-body").textContent = message;
    bootstrap.Toast.getOrCreateInstance(toastEl).show();
}

function escapeHtml(value) {
    return String(value ?? "")
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;")
        .replaceAll("'", "&#039;");
}

function renderResult(data) {
    const activeTab = data.active_tab || data.query?.type || "container";
    Object.entries(panes).forEach(([type, pane]) => {
        pane.innerHTML = type === activeTab ? resultHtml(data) : pane.innerHTML;
    });
    bootstrap.Tab.getOrCreateInstance(document.querySelector(`#${activeTab}-tab`)).show();
    renderMap(data.map || {});
}

function resultHtml(data) {
    const summary = Object.entries(data.summary || {})
        .map(([label, value]) => `
            <div class="summary-item">
                <div class="summary-label">${escapeHtml(label)}</div>
                <div class="summary-value">${escapeHtml(value)}</div>
            </div>
        `)
        .join("");

    const timeline = (data.timeline || [])
        .map(item => `
            <div class="timeline-item">
                <div class="timeline-step">${escapeHtml(item.step)}</div>
                <div class="timeline-card">
                    <div class="timeline-time">${escapeHtml(item.time)}</div>
                    <div class="timeline-meta">${escapeHtml(item.place)}</div>
                    <span class="timeline-status">${escapeHtml(item.status)}</span>
                </div>
            </div>
        `)
        .join("");

    return `
        <div class="result-heading">
            <div>
                <h2>${escapeHtml(data.title)}</h2>
                <p>${escapeHtml(data.subtitle || data.query?.type_label || "")}</p>
            </div>
            <div class="result-actions">
                <button class="copy-button" type="button" data-copy-summary="${escapeHtml(data.copy_summary || "")}">
                    <i class="bi bi-clipboard"></i>
                    <span>复制摘要</span>
                </button>
                <span class="source-badge">${escapeHtml(data.from_cache ? "缓存数据" : data.source)}</span>
            </div>
        </div>
        ${data.query?.note ? `<div class="notice">${escapeHtml(data.query.note)}：${escapeHtml(data.query.text)}</div>` : ""}
        ${data.notice ? `<div class="notice">${escapeHtml(data.notice)}</div>` : ""}
        <div class="summary-grid">${summary}</div>
        ${insightsHtml(data.insights)}
        ${progressHtml(data.progress)}
        ${inputQualityHtml(data.input_quality)}
        ${freeLinksHtml(data.business?.free_query_links)}
        ${checklistHtml(data.checklist)}
        ${businessHtml(data.business)}
        <div class="section-title">物流时间线</div>
        <div class="timeline">${timeline || '<div class="empty-state">暂无节点，请稍后刷新。</div>'}</div>
    `;
}

function insightsHtml(insights) {
    if (!Array.isArray(insights) || !insights.length) return "";
    return `
        <div class="status-board">
            ${insights.map(item => `
                <div class="status-card">
                    <strong>${escapeHtml(item.title)}</strong>
                    <span>${escapeHtml(item.text)}</span>
                </div>
            `).join("")}
        </div>
    `;
}

function progressHtml(progress) {
    if (!Array.isArray(progress) || !progress.length) return "";
    return `
        <div class="progress-rail">
            ${progress.map(item => `
                <div class="progress-step ${item.done ? "done" : ""}">
                    <span></span>
                    <strong>${escapeHtml(item.name)}</strong>
                </div>
            `).join("")}
        </div>
    `;
}

function inputQualityHtml(inputQuality) {
    if (!inputQuality) return "";
    const details = (inputQuality.details || [])
        .map(item => `<li>${escapeHtml(item)}</li>`)
        .join("");
    return `
        <div class="quality-strip quality-${escapeHtml(inputQuality.level || "info")}">
            <div>
                <strong>${escapeHtml(inputQuality.title)}</strong>
                <span>${escapeHtml(inputQuality.message)}</span>
            </div>
            ${details ? `<ul>${details}</ul>` : ""}
        </div>
    `;
}

function checklistHtml(items) {
    if (!Array.isArray(items) || !items.length) return "";
    return `
        <div class="checklist-panel">
            <div class="section-title">查询后复核清单</div>
            <div class="checklist-grid">
                ${items.map(item => `
                    <div class="checklist-item">
                        <span class="checklist-icon"><i class="bi bi-check2"></i></span>
                        <span>
                            <strong>${escapeHtml(item.title)}</strong>
                            <span>${escapeHtml(item.text)}</span>
                        </span>
                    </div>
                `).join("")}
            </div>
        </div>
    `;
}

function freeLinksHtml(links) {
    if (!Array.isArray(links) || !links.length) return "";
    return `
        <div class="business-panel">
            <div class="section-title">真实免费查询入口</div>
            <div class="portal-list">
                ${links.map(item => `
                    <div class="portal-row">
                        <a class="platform-link" href="${escapeHtml(item.url)}" target="_blank" rel="noopener noreferrer">
                            <span>
                                <strong>${escapeHtml(item.name)}</strong>
                                <small>${escapeHtml(item.hint)}</small>
                            </span>
                            <i class="bi bi-box-arrow-up-right"></i>
                        </a>
                        <button class="portal-copy" type="button" data-copy-query="${escapeHtml(item.query_text || "")}" title="复制查询号">
                            <i class="bi bi-copy"></i>
                        </button>
                    </div>
                `).join("")}
            </div>
        </div>
    `;
}

function businessHtml(business) {
    if (!business) return "";
    const platforms = (business.recommended_platforms || [])
        .map(item => `
            <a class="platform-link" href="${escapeHtml(item.url)}" target="_blank" rel="noopener noreferrer">
                <span>
                    <strong>${escapeHtml(item.name)}</strong>
                    <small>${escapeHtml(item.hint)}</small>
                </span>
                <i class="bi bi-box-arrow-up-right"></i>
            </a>
        `)
        .join("");
    const tips = (business.number_tips || []).map(item => `<li>${escapeHtml(item)}</li>`).join("");
    const steps = (business.next_steps || []).map(item => `<li>${escapeHtml(item)}</li>`).join("");

    return `
        <div class="business-panel">
            <div class="business-head">
                <div>
                    <div class="section-title">业务辅助</div>
                    <div class="business-carrier">识别承运人：${escapeHtml(business.carrier?.name || "暂未识别")}</div>
                </div>
            </div>
            <div class="business-grid">
                <div>
                    <div class="mini-title">推荐核验渠道</div>
                    <div class="platform-list">${platforms || '<div class="muted-text">暂无推荐渠道</div>'}</div>
                </div>
                <div>
                    <div class="mini-title">编号查找提示</div>
                    <ul class="business-list">${tips}</ul>
                    <div class="mini-title mt-3">下一步操作</div>
                    <ul class="business-list">${steps}</ul>
                </div>
            </div>
        </div>
    `;
}

function renderMap(mapData) {
    if (!map) return;
    mapLayers.forEach(layer => map.removeLayer(layer));
    mapLayers = [];

    const center = Array.isArray(mapData.center) ? mapData.center : [31.1, 121.9];
    map.setView(center, mapData.markers?.length ? 5 : 3);

    (mapData.markers || []).forEach(marker => {
        if (!marker.lat || !marker.lng) return;
        const layer = L.marker([marker.lat, marker.lng])
            .addTo(map)
            .bindPopup(`<strong>${escapeHtml(marker.name)}</strong><br>${escapeHtml(marker.text)}`);
        mapLayers.push(layer);
    });

    if (Array.isArray(mapData.route) && mapData.route.length > 1) {
        const route = L.polyline(mapData.route, { color: "#1769aa", weight: 3, opacity: 0.85 }).addTo(map);
        mapLayers.push(route);
        map.fitBounds(route.getBounds(), { padding: [30, 30] });
    }

    setTimeout(() => map.invalidateSize(), 80);
}

async function loadTerms() {
    const resp = await fetch(endpoints.terms);
    const payload = await resp.json();
    const terms = payload.data || [];
    document.querySelector("#terms").innerHTML = terms
        .map(item => `<span class="term-chip" tabindex="0" data-bs-toggle="tooltip" data-bs-title="${escapeHtml(item.name)}：${escapeHtml(item.text)}">${escapeHtml(item.term)}</span>`)
        .join("");
    document.querySelectorAll('[data-bs-toggle="tooltip"]').forEach(el => new bootstrap.Tooltip(el));
}

async function loadHistory() {
    const resp = await fetch(endpoints.history);
    const payload = await resp.json();
    const rows = payload.data || [];
    document.querySelector("#historyList").innerHTML = rows.length
        ? rows.map(row => `
            <button class="history-item text-start" type="button" data-query="${escapeHtml(row.query_text)}">
                <div class="history-title">${escapeHtml(row.query_text)}</div>
                <div class="history-meta">${escapeHtml(row.query_type_label)} · ${escapeHtml(row.created_at)}</div>
            </button>
        `).join("")
        : '<div class="empty-state py-3">暂无查询记录</div>';
}

async function loadChannels() {
    const resp = await fetch(endpoints.channels);
    const payload = await resp.json();
    const carriers = payload.data?.carriers || [];
    const general = payload.data?.general || [];
    const vessels = payload.data?.vessels || [];
    document.querySelector("#channelList").innerHTML = [
        ...carriers.slice(0, 8),
        ...general.slice(0, 1),
        ...vessels.slice(0, 1),
    ].map(item => `
        <a class="channel-item" href="${escapeHtml(item.url)}" target="_blank" rel="noopener noreferrer">
            <span>${escapeHtml(item.carrier || item.name)}</span>
            <i class="bi bi-box-arrow-up-right"></i>
        </a>
    `).join("");
}

async function loadPrefixes() {
    const resp = await fetch(endpoints.prefixes);
    const payload = await resp.json();
    const rows = payload.data || [];
    document.querySelector("#prefixList").innerHTML = rows.length
        ? rows.slice(0, 14).map(item => `
            <a class="prefix-item" href="${escapeHtml(item.url)}" target="_blank" rel="noopener noreferrer">
                <span class="prefix-code">${escapeHtml(item.prefix)}</span>
                <span>
                    <strong>${escapeHtml(item.carrier)}</strong>
                    <span class="prefix-meta">${escapeHtml(item.type_label)}</span>
                </span>
            </a>
        `).join("")
        : '<div class="empty-state py-3">暂无前缀数据</div>';
}

document.querySelector("#queryForm").addEventListener("submit", async (event) => {
    event.preventDefault();
    const query = document.querySelector("#queryInput").value.trim();
    if (!query) {
        showToast("请输入箱号、提单号或船名航次");
        return;
    }

    setLoading(true);
    try {
        const resp = await fetch(endpoints.query, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ query }),
        });
        const payload = await resp.json();
        if (!resp.ok || !payload.ok) {
            throw new Error(payload.message || "查询失败");
        }
        renderResult(payload.data);
        bindCopySummary();
        bindFreeQueryCopy();
        await loadHistory();
    } catch (err) {
        showToast(err.message || "查询失败，请稍后重试");
    } finally {
        setLoading(false);
    }
});

document.querySelector("#historyList").addEventListener("click", (event) => {
    const item = event.target.closest("[data-query]");
    if (!item) return;
    document.querySelector("#queryInput").value = item.dataset.query;
    document.querySelector("#queryForm").requestSubmit();
});

loadTerms().catch(() => showToast("术语加载失败"));
loadChannels().catch(() => showToast("渠道加载失败"));
loadPrefixes().catch(() => showToast("前缀速查加载失败"));
loadHistory().catch(() => showToast("历史加载失败"));

function bindCopySummary() {
    const button = document.querySelector("[data-copy-summary]");
    if (!button) return;
    button.addEventListener("click", async () => {
        const text = button.dataset.copySummary || "";
        try {
            await navigator.clipboard.writeText(text);
            button.querySelector("span").textContent = "已复制";
            setTimeout(() => {
                button.querySelector("span").textContent = "复制摘要";
            }, 1600);
        } catch {
            showToast("浏览器不支持自动复制，请手动选择摘要内容");
        }
    });
}

function bindFreeQueryCopy() {
    document.querySelectorAll("[data-copy-query]").forEach(button => {
        button.addEventListener("click", async () => {
            const text = button.dataset.copyQuery || "";
            try {
                await navigator.clipboard.writeText(text);
                button.innerHTML = '<i class="bi bi-check2"></i>';
                setTimeout(() => {
                    button.innerHTML = '<i class="bi bi-copy"></i>';
                }, 1400);
            } catch {
                showToast(`请手动复制查询号：${text}`);
            }
        });
    });
}
