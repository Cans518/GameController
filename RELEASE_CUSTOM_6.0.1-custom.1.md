# GameController Custom Release 6.0.1-custom.1

## 版本定位

这是基于上游 `6.0.1` 整理出的一个自定义版本，主要目的是：

- 修复本地开发时的 Tauri 版本漂移问题
- 为前端增加中英文切换
- 补齐通信协议说明文档
- 提供 monitor 对接脚本和 GUI 工具

## 本次改动

### 1. Tauri 版本对齐

- 将 Rust 侧 `tauri` 依赖对齐到 `2.8.x`
- 将前端 `@tauri-apps/api` 对齐到 `2.8.0`
- 更新 `Cargo.lock`
- 更新 `frontend/package-lock.json`

目标：

- 避免 fresh setup 下出现 Rust 侧和前端侧 Tauri 小版本不一致
- 降低 `cargo tauri dev` 启动失败的概率

### 2. 前端中英文切换

新增内容：

- `frontend/src/i18n.jsx`
- `frontend/src/components/LanguageSwitcher.jsx`

覆盖范围：

- Launcher 页面
- 主控制界面
- 处罚按钮
- 状态面板
- 球员卡片
- Undo 面板

说明：

- 语言选择会写入浏览器 `localStorage`
- 重启后保留上次语言设置

### 3. 通信协议文档

新增文档：

- `COMMUNICATION_PROTOCOLS.md`
- `COMMUNICATION_PROTOCOLS_APPENDIX.md`

内容包括：

- 协议用途与方向
- 端口说明
- 二进制字段偏移表
- `RoboCupGameControlData` 与 `RoboCupGameControlReturnData` 长度表
- 十六进制报文示例
- Python / C++ 第三方对接样例

### 4. Monitor 工具脚本

新增脚本：

- `scripts/monitor_listener.py`
- `scripts/monitor_listener_gui.py`

用途：

- 发送 monitor 注册请求
- 接收 true control message
- 接收 forwarded status message
- 用命令行或 GUI 实时查看比赛状态

## 文档索引

- 仓库说明与启动方式：`REPO_SUMMARY.md`
- Tauri issue 草稿：`ISSUE_TAURI_VERSION_MISMATCH.md`
- 协议总览：`COMMUNICATION_PROTOCOLS.md`
- 协议附录：`COMMUNICATION_PROTOCOLS_APPENDIX.md`

## 本地开发验证

已完成：

- 前端构建验证：`npm run build`
- Python monitor 脚本语法检查
- Python monitor GUI 脚本语法检查

未完成：

- 未在当前文档中包含完整 GUI 实机运行截图
- 未执行完整打包发布产物校验

## 建议提交信息

```text
feat: add bilingual UI and protocol docs for custom release
```

## 建议发布方式

### 开发运行

```powershell
cd d:\Deskpot\GameController
cargo tauri dev
```

### 前端构建

```powershell
cd d:\Deskpot\GameController\frontend
npm run build
```

### Windows 打包

```powershell
cd d:\Deskpot\GameController
.\dist\mkdist-windows.ps1 6.0.1-custom.1
```

该命令会生成当前自定义版本的 Windows 分发包。
