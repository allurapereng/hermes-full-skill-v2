# reverse-browser-automation (sumber lama, digabung)


# Reverse browser automation

## When to use

- Kerjakan tugas setara reverse browser automation.

## Alur

- 用 OpenReverse CUA 模式打开 IDA Pro
- 自动加载目标二进制
- 等待分析完成
- 通过 UI 操作导出函数列表
- 同时用 network lane 观察 IDA 的网络行为（如 Lumina 请求）
- 用 OpenReverse UIA 模式启动 x64dbg
- 加载目标程序
- 设置断点
- 运行并观察寄存器/内存变化
- 截图保存证据
- `git clone https://github.com/zhexulong/openreverse.git`
- `cd openreverse && npm install`

## Aturan kerja

- Analysis requires scripted interaction with a browser or desktop application.
- Collecting reproducible UI evidence (screenshots, network traces) during an assessment.
- 打开网页并操作页面元素（点击、填表、提交）
- 爬取页面内容或截图
- 自动化登录流程
- 渗透测试中与 Web 页面交互（提交 payload、触发 XSS）
- 验证码页面的自动化处理
- 批量表单提交
- 操作 Windows 桌面应用（IDA Pro、x64dbg、Wireshark 等）
- 需要视觉驱动交互（CUA 模式）
- 需要结构化 UI 操作（UIA 模式）
- 桌面应用的网络流量观察（内置 mitmproxy）
- 自动化逆向工具的 GUI 操作
- 黑盒测试桌面软件
- 目标是网页 → Playwright
- 目标是 Windows 桌面应用 → OpenReverse

## Perintah kunci

```
# 1. 打开页面
agent-browser open <url>

# 2. 获取可交互元素（返回 @e1, @e2... 引用）
agent-browser snapshot -i

# 3. 用引用操作元素
agent-browser click @e1
agent-browser fill @e2 "text"

# 4. 完成后关闭
agent-browser close