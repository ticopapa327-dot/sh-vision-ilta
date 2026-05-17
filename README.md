# SH-VISION ILTA

International Logistics Trace Assistant，国际物流新手查询辅助系统。

ILTA 是一套轻量 B/S 架构工具，面向外贸、供应链、货代新手，帮助用户用一个输入框识别集装箱号、提单号、船名、IMO 或 MMSI，并生成合规的官方/公开免费查询入口、业务复核清单和可复制跟进摘要。

## 特性

- 单输入框自动识别集装箱、提单、船舶查询。
- 默认免费真实模式：生成官方/公开查询入口，不抓取私有平台、不伪造实时状态。
- 常见船公司前缀识别：马士基、MSC、中远海运、达飞、ONE、赫伯罗特、长荣、现代商船、阳明、东方海外、以星、太平船务、万海等。
- 集装箱号格式和 ISO 6346 校验位提示。
- 粘贴容错：支持全角字母数字、中文冒号、空格、横杠等常见单据复制场景。
- 查询号一键复制、业务跟进摘要复制、查询历史导出。
- Flask + SQLite 后端，可配置正式 API Key 后接入真实商业接口。
- `static-demo/index.html` 提供免后端静态演示页。

## 快速启动

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python app.py
```

浏览器访问：

```text
http://127.0.0.1:5000
```

默认登录：

```text
admin / admin123
```

上线前请修改 `.env` 中的 `SECRET_KEY`、`ILTA_ADMIN_USERNAME`、`ILTA_ADMIN_PASSWORD`。

## 免费真实模式

默认：

```env
ILTA_DEMO_MODE=0
```

在此模式下，系统不会抓取船公司私有页面，也不会把演示数据伪装成实时物流状态。系统会根据输入生成真实官方/公开查询入口，用户跳转到对应平台后粘贴查询号完成核验。

## 演示模式

如需培训演示固定样例：

```env
ILTA_DEMO_MODE=1
```

## API 接入

未来如开通正式接口，可在 `.env` 中配置：

```env
VESSELFINDER_API_KEY=
VESSELFINDER_CONTAINER_API_KEY=
MARINETRAFFIC_API_KEY=
MAERSK_TRACKING_USERNAME=
MAERSK_TRACKING_PASSWORD=
```

接口适配入口：

```text
ilta/services/providers.py
```

## 静态演示页

无需后端时，可直接打开：

```text
static-demo/index.html
```

静态页保留识别预览、前缀速查、免费入口、复制查询号、复制摘要、查询历史等核心体验。

## 测试

```bash
python -m unittest discover -s tests
```

## 部署

生产环境建议使用 gunicorn：

```bash
gunicorn -w 2 -b 127.0.0.1:5016 app:app
```

Nginx 子路径反向代理示例见：

```text
deploy/nginx-location.conf
```

## 合规说明

本项目坚持免费、合规、可持续：

- 不内置违规爬虫。
- 不绕过船公司或海事平台访问控制。
- 未配置正式 API Key 时，只生成官方/公开查询入口。
- 自动实时状态回传需接入具备授权的 API 服务。

## License

MIT
