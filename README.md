# CamilleLand

[![CI](https://github.com/Ado1phu5/CamilleLand/actions/workflows/ci.yml/badge.svg)](https://github.com/Ado1phu5/CamilleLand/actions/workflows/ci.yml)

> 基于 [zhengjim/camille](https://github.com/zhengjim/camille) 二次开发的 Android App 隐私合规可视化「中岛」检测工作台。

CamilleLand 将 Camille 的 Frida 敏感接口 Hook 能力与现代化的 Web 中岛工作台结合：手机投屏居中、模块开关与规则在左、实时行为事件流与取证详情在右，内置隐私政策 **T0 同意时间轴**、规则初判、SDK 归属识别、自动取证截图与一键 Word / Excel 合规报告导出。

![CamilleLand 工作台界面](docs/screenshots/overview.png)

## 核心特性

- **中岛式可视化工作台**：Vue 3 + 深色安全风 UI，事件实时推送（WebSocket）、T0 时间轴红绿切分（同意前 / 同意后）、历史会话回放。
- **12 大敏感模块 Hook + 运行时软开关**：权限、电话、系统标识、应用列表、位置、网络、摄像头、蓝牙、文件、麦克风、传感器、自定义接口，毫秒级热切换不还原 Hook，稳定防崩溃。
- **防卡与防刷屏设计**：
  - 冷启动拉起 + 轮询抢 PID Attach（绕开加固/大型 App 的 Frida `spawn` 启动门控超时），支持一键 `pm clear` 复现首启隐私弹窗测「同意前收集」。
  - 200ms 同指纹合并 + 参数/堆栈懒计算，避免高频接口卡死目标 App。
  - 去除原版 `ApplicationPackageManager` 中的同步 `recv().wait()` 阻塞；参数过滤不命中时正确返回原值（修复原版返回 `null` 导致崩溃的问题）。
- **frida-server 环境预检与自动部署**：
  - 拉起前体检 ADB 在线状态、CPU 架构、Root（兼容 Magisk `su` 与模拟器 `adb root`）、SELinux 与设备端 server 现状。
  - 非 Root / 非支持架构直接拦截并弹出体检报告与整改建议；设备缺失 frida-server 或版本不一致时，自动下载匹配本机版本的官方包并 Push 启动。
  - 原生区分 `access == jailed` 非 Root 受限模式与 Root Server 模式，不把 ADB fallback 误判为可用 server。
- **合规规则初判与 SDK 归属**：内置 R1 同意前收集、R2 第三方 SDK 私自收集、R3 同意前申请敏感权限、R4 高频/超范围读取、R5 权限未授予/申请中读取（结合设备实时权限状态快照 `perm_state` 与 `requestPermissions` 申请后 5s 窗口判定 denied 仍读取或弹窗未返回抢跑读取）；SDK 匹配采用栈帧包名前缀精确匹配与栈顶优先策略，规则与 SDK 库网页可配置。
- **延迟实时取证截图**：敏感行为发生后延迟可配置时间（默认 800ms）再实时抓取全新屏幕画面，确保截到异步弹出的权限弹窗等界面结果，而非行为前缓存帧。
- **自定义 Hook 编辑器**：网页直接添加类名/方法名/参数过滤规则动态下发；支持从调用栈一键 `+ Hook` 反向生成规则。
- **自动截图留证与报告导出**：SQLite 实时持久化，一键导出 Excel 双 Sheet（问题汇总 + 全量轨迹）与带截图、调用栈、整改建议的 Word 报告。
- **性能友好的投屏与留证**：「实时捕捉截图」开关默认关闭，提供手动「截一帧」；页面切后台自动暂停投屏拉流，空闲时零后台截图负担。
- **同时支持 Frida 16 与 Frida 17（适配 Android 15/16）**：
  - Frida 17 起不再内置 `Java` bridge，仓库已预编译好内嵌 `frida-java-bridge` 的 `island/agent/agent.bundle.js`（普通用户 `git clone` 后无需 Node 编译注入脚本，直接加载即可）。
  - 后端按本机 `frida` 主版本自动选择注入脚本（16.x 用 `agent.js`，17.x 用 `agent.bundle.js`），并自动下载部署与本机主版本一致的 `frida-server`（根权限方式自动兼容 Magisk `su -c`、toybox `su 0` 与模拟器 `adb root`，脚本经 stdin 传输不受 Windows 引号转义影响）。
- **免 Root 一键 Gadget 注入（重打包重签名）**：左栏「Gadget 注入（免 Root）」一键完成从设备拉取 APK（或上传本地 APK）→ 自动识别 CPU ABI → 自动准备 `apktool` 与**严格匹配本机版本**的官方 `frida-gadget`（校验 ELF 架构与内嵌版本号，防旧版本缓存/遗留文件混入导致协议握手失败）→ `apktool -r` 反编译并在 Application / 启动 Activity 注入 `loadLibrary` → 自动补入 `android.permission.INTERNET`（支持纯 Python 直接修改二进制 AXML 清单，避免部分 ROM/无资源包全量解码编译异常；缺少 INTERNET 会导致内核拒绝 Gadget 创建 socket）→ 写入 `on_load: wait` 配置 → 回编译、`zipalign`、`apksigner` 签名 → 卸载原包（未安装自动跳过卸载）并安装测试包 → 自动通过 `adb forward` 连接进程内 Gadget 并恢复放行冷启动，全程无需 Root 即可抓取首启「同意前收集」。
  - **独立随机监听端口 + 自动重试**：每个 Gadget 测试包默认写入 `20000~55000` 的独立随机端口（避开多个测试包后台并存时争抢默认 `27042` 导致 `adb forward` 连错别的 App），并自动记忆「设备+包名 → 端口」供后续 `start_session(launch_mode="gadget")` 免填端口重连；安装完成后自动创建会话，若失败/超时/未进入 `running` 会停止失败会话并退避重试，**最多 3 次且仅在会话真正 `running` 时任务才置 `done`**（全失败则 `status=error`，杜绝假完成）。
  - 同一设备并发重复提交 Gadget 注入会被 `409` 拦截并返回进行中的 `job_id`，防止互卸互装与互停会话；会话停止/异常退出时会主动移除 `remove_remote_device` 与端口转发，释放 Gadget 客户端连接槽位。
  - **国产 ROM 安装增强防护提示**：ColorOS / OriginOS / MIUI 等系统首次 USB 安装第三方重签名 APK 时可能弹出「深度扫描 / 开发者身份未验证 / 仍然安装」确认页，需在手机屏幕上手动确认（或在 AI 接入时通过 MCP 的 `get_screen` + `tap_screen` 自动点击确认），安装步骤超时时间已放宽至 600s。
- **权限预授权与无线调试工具箱**：
  - **权限预授权（免 Root）**：通过 `pm grant/revoke` 管理定位、相机、麦克风、通讯录、电话、存储等 9 类敏感运行时权限，支持一键全授/全撤，方便对照测试「授权后超范围收集」「拒绝权限后是否偷跑」。
  - **无线调试 / Shizuku**：支持 `adb connect` 无线连接、`adb pair` 配对码配对、USB 切换 `tcpip` 网络监听；提供 Shizuku 安装/服务/`rish` 状态检测及能力边界说明。
- **内置 MCP Server（AI Agent 自动检测）**：提供 25 个 MCP 工具与 4 个内置合规检测 SOP Prompts（stdio / Streamable HTTP，兼容 mcp 1.x / 2.x），支持多模态截图+坐标网格看屏点击、合规问题聚合结论清单、事件过滤分页、自动拉起后端，可直接接入 WorkBuddy / Claude Desktop 自动跑隐私合规检测闭环（见下文「MCP 接入」）。

## 环境要求

| 组件 | 要求说明 |
| --- | --- |
| 操作系统 | Windows（一键脚本原生支持；后端基于 FastAPI，ADB/投屏路径已适配 Windows） |
| Python | 3.10+（推荐 3.11），`frida>=16.5,<18`（16.x 与 17.x 均可；设备端 `frida-server` 或 `frida-gadget` 会自动匹配本机版本） |
| Node.js | 18+（仅首次构建 Vue 前端时需要；前端已 `vite build` 一次后双击 bat 直接跑） |
| ADB | Android Platform-Tools（加入系统 PATH） |
| Root 模式设备 | 已 Root（Magisk 或模拟器 `adb root`）的手机或模拟器，运行与主端一致的 `frida-server`（点「拉起 server」自动下载部署） |
| 非 Root Gadget 模式 | JDK 17+（提供 `java` / `keytool`）及 Android SDK build-tools（可选 `apksigner.jar`，缺失时回退 JDK `jarsigner`）；`apktool` 会自动复用本机 `apktool*.jar` 或自动下载到 `data/gadget_tools/` |

## 快速开始

### 1. 安装后端依赖

```bash
pip install -r requirements.txt
```

### 2. 启动（三选一）

**方式 A：Windows 一键脚本（推荐）**

双击项目根目录的 **`Start-Camille-Island.bat`**：
- 自动启动后端（默认 `127.0.0.1:18765`），首次自动构建前端；
- 自动在后台检测并尝试拉起已连接设备的 frida-server；
- 服务就绪后自动用默认浏览器打开页面；再次双击则直接打开已运行的页面。

**方式 B：Python 命令行**

```bash
# 启动并自动打开浏览器
python start_island.py --open

# 也可后台自动尝试拉起设备 frida-server
python start_island.py --open --auto-frida-server
```

**方式 C：开发模式（前后端分离热更新）**

```bash
# 终端 1：后端 API（端口 18765）
python -m uvicorn island.server.app:app --host 127.0.0.1 --port 18765

# 终端 2：前端 Vite 开发服务（端口 18766，已配置代理到 18765）
cd web
npm install
npm run dev
```

启动后默认访问地址：`http://127.0.0.1:18765`。无连接设备时可点击页面上的 **「演示模式」/「一键启动演示会话」** 体验完整交互流程（无需真机）。

## 典型使用流程（隐私合规检测）

1. **选择设备与拉起 server**：顶栏选择目标设备，查看右侧状态胶囊。若未就绪点击「拉起 server」；非 Root 或架构不适配会弹出环境预检报告说明原因。
2. **选择目标包名 / PID**：点击包名输入框展开下拉面板，可从「已安装应用」或「运行进程 PID」两个 Tab 选择，支持关键字搜索。
3. **配置注入方式**（「高级选项 ▾」内）：
   - **冷启动拉起 + 抢注入（默认推荐）**：`am force-stop` 后拉起 App 并快速抢 PID Attach，避免原生 `spawn` 超时。勾选「清除数据复现首启弹窗」可重置隐私政策状态，专门检测同意前收集。
   - **Attach 已运行进程**：附加到当前已打开的 App（输入纯数字 PID 时也会自动强制使用 Attach）。
4. **控制隐私政策 T0 时间点**：
   - 在左侧开启需要的 Hook 模块，右侧事件流实时显示规则命中级别、行为主体（APP 本身 / 第三方 SDK）。
   - 在投屏上点击「同意」并勾选「下次点击画面视为同意隐私政策」，或直接点「标记已同意 · 记 T0」，时间轴即按 T0 切分前后行为归属。
5. **查看取证与导出报告**：点击右侧任一事件查看参数、调用栈（可一键 `+ Hook`）与延迟抓取的真实屏幕快照；点顶栏「导出 Excel」「导出 Word」获取合规问题单与行为轨迹。

### 非 Root 真机检测路径怎么选？

| 场景 | 推荐方式 | 说明 |
| --- | --- | --- |
| 想保留原 App 签名、免重打包 | 用 Root 手机 / Root 模拟器 +「拉起 server」 | 体验最完整、无签名校验问题 |
| 非 Root 手机、普通未加固 App | 左栏「🧬 Gadget 注入（免 Root）」 | 自动拉取 APK 重打包安装并连接，实测约 15~40 秒完成全流程（不含大包下载） |
| 只想测「权限授予后 / 拒绝后行为」 | 左栏「权限预授权」+ Attach 进程 | 直接 `pm grant/revoke` 免 Root 操作权限 |
| 加固壳、强签名校验 App 且无 Root | 优先在 Root 模拟器（脱壳/去校验环境）测试 | Gadget 重签名包可能被壳自校验拦截 |

### 重新编译注入脚本（仅开发者修改 `agent.js` 后需要）

仓库已提交编译产物 `island/agent/agent.bundle.js`，日常使用者无需执行本步骤。若修改了 `agent.js`：

```bash
cd island/agent
npm install
npm run build   # 使用 esbuild 将 frida-java-bridge 内联打包为 agent.bundle.js
```

## MCP 接入（AI Agent 自动隐私合规检测）

CamilleLand 内置标准 **MCP Server**（`island/mcp_server.py`），可直接挂载到 **WorkBuddy / Claude Desktop / Cursor** 等支持 MCP 的 AI 客户端，让多模态模型自主完成「环境预检 → 拉起 server / Gadget 注入 → 开会话 → 截图看屏点击 → T0 同意标记 → 拉取违规事件 → 动态加自定义 Hook 复验 → 导出 Word/Excel」全流程闭环。

### 设计要点

- **薄封装解耦**：MCP 进程通过本机 HTTP（`httpx`，强制绕过系统/环境代理）调用后端 FastAPI，与 Web GUI 共用同一后端，不额外占用 Frida 会话状态。
- **开箱即用、自动拉起后端**：默认 `stdio` 传输。若本机 `127.0.0.1:18765` 后端未启动，首次调用会自动在后台静默拉起无头后端（日志写入 `data/logs/mcp_autostart_backend.log`，不打开浏览器、不污染 stdio；可用 `CAMILLE_MCP_AUTOSTART=0` 关闭）。
- **多模态看屏闭环**：`get_screen` 直接返回图片内容给模型查看，支持叠加带像素坐标的参考网格（`grid=true`），配合 `tap_screen` / `press_key` 自动点隐私弹窗「同意/拒绝」。
- **上下文友好**：`query_events` 支持 `only_risk`、`verdict_level`、`subject`、`agreed`（同意前后）、`module` 组合过滤；默认精简模式截断长参数、调用栈只保留前 5 行（`stack_top`），`last_id` 游标分页，避免几千条堆栈撑爆模型上下文。
- **状态就绪反馈与长任务轮询**：`start_session` 会等待会话进入 `running` 或明确报错（含 `state.error` 原因）再返回；`inject_gadget` 搭配 `gadget_job_status(wait_seconds=60)` 可在一次调用内阻塞等待重打包与自动重试完成——仅当会话真正 `running` 才返回 `status=done` 与 `session_id`，否则返回 `status=error` 与具体失败原因。
- **清晰的工具级错误**：后端 400/404/500 详情与参数校验错误通过 MCP `isError=true` 原样返回给模型，便于 AI 自我修正（兼容 `mcp` 1.x `FastMCP` 与 2.x `MCPServer`）。
- **安全边界**：默认仅通过 stdio 本机通信；HTTP 模式默认只绑定 `127.0.0.1` 且**未内置身份鉴权**，切勿暴露到公网或不可信网络。`inject_gadget`（会卸载重装重签名包）与 `add_custom_hook`（Hook 任意 Java 方法）仅限授权测试使用。

### 配置方式（stdio，推荐）

先安装依赖：`pip install -r requirements.txt`（已包含 `mcp>=1.9,<3`、`httpx`、`Pillow`）。

在 WorkBuddy 的 `~/.workbuddy/mcp.json` 或 Claude Desktop 的 `claude_desktop_config.json` 的 `mcpServers` 中新增：

```json
{
  "mcpServers": {
    "camilleland": {
      "command": "python",
      "args": ["D:/tools/camille-island/island/mcp_server.py"],
      "env": {
        "CAMILLE_BASE_URL": "http://127.0.0.1:18765",
        "CAMILLE_MCP_AUTOSTART": "1"
      }
    }
  }
}
```

> - `args` 建议写 `island/mcp_server.py` 的**绝对路径**，这样客户端无需配置 `cwd` 即可直接运行；也可在仓库根目录下用 `"args": ["-m", "island.mcp_server"]`。
> - Windows 上若客户端 PATH 中找不到 `python`，建议将 `command` 写成本机 Python 解释器的完整路径（如 `C:\\Python311\\python.exe`）。
> - 环境变量：`CAMILLE_BASE_URL`（后端地址，默认 `http://127.0.0.1:18765`）；`CAMILLE_MCP_AUTOSTART`（后端未运行时自动拉起本机后端，`1` 开 / `0` 关）。

### Streamable HTTP 模式（可选）

```bash
python island/mcp_server.py --transport streamable-http --host 127.0.0.1 --port 18766
```

客户端连接地址：`http://127.0.0.1:18766/mcp`。

### 25 个 MCP 工具一览

| 分组 | 工具名 | 说明 |
| --- | --- | --- |
| 环境与设备 | `get_health` | 后端健康、Frida 版本、设备数与 12 模块目录 |
| | `list_devices` | 列出 ADB 设备 |
| | `env_check` | 注入环境预检（Root/ABI/SELinux/server）与整改建议 |
| | `frida_server_status` | 查询 server 真实状态（`access=full/jailed`） |
| | `control_frida_server` | 启动（自动下载部署对齐版本）或停止 frida-server |
| | `wireless_adb` | 无线调试 `connect` / `pair` / `tcpip` |
| 应用与注入 | `list_packages` | 第三方包名列表，支持关键字过滤与条数上限 |
| | `manage_permissions` | 权限状态查询、`grant` / `revoke` / 全授 / 全撤（免 Root） |
| | `inject_gadget` | 非 Root 免 server 重打包注入（独立随机端口，自动建会话并最多重试 3 次直至 `running`；可选 `gadget_port` 指定端口） |
| | `gadget_job_status` | Gadget 任务状态，支持阻塞等待至完成（`done` 必对应 `running` 会话）并返回 `session_id` |
| 会话与规则 | `start_session` | 创建 Hook 会话（`am_attach`/`attach`/`spawn`/`gadget`，支持 `clear_data`、预选模块与 `gadget_port`）并等待就绪 |
| | `get_session` | 会话详情、统计与 T0 时间轴 markers |
| | `list_sessions` | 最近会话概要列表 |
| | `stop_session` | 停止会话并落盘取证数据 |
| | `mark_agreed` | 标记隐私政策同意/重置 T0（同意前 vs 同意后切分） |
| | `set_session_modules` | 运行时模块热开关（单个或批量） |
| | `rules_config` | 查看或部分更新 R1~R5 合规规则阈值与等级 |
| 屏幕交互 | `get_screen` | 实时截屏（返回图片 + 尺寸 + 可选坐标网格） |
| | `tap_screen` | 按像素坐标模拟点击 |
| | `press_key` | 模拟返回/Home/多任务等按键 |
| 事件与 Hook | `query_events` | 多条件过滤 + 摘要/精简事件流（含权限状态 `perm_state`）+ 游标分页 |
| | `get_event_detail` | 单条事件完整调用栈 + 取证截图图片返回 |
| | `add_custom_hook` | 动态下发自定义 Java 方法 Hook（自动开启 custom 模块并持久化） |
| 聚合与报告 | `summarize_compliance_issues` | 自动分页拉全会话事件并按规则+模块+操作聚合为问题清单（级别、次数、同意前/后分布、SDK 主体、参数样本、证据截图 URL、调用栈样本与整改建议），并给出可直接复述的 `summary_text` 结论；支持 `only_risk` / `module` / `agreed`（False=仅同意前、True=仅同意后）/ `max_issues` 过滤与截断 |
| | `export_report` | 导出 Word / Excel 报告并返回本地文件路径 |

### 内置合规检测 SOP Prompts

MCP Server 同时内置 4 个标准 MCP Prompts（`prompts/list` / `prompts/get` 可获取），把标准测试流程直接交给模型按步骤执行：

| Prompt 名称 | 参数 | 适用场景 |
| --- | --- | --- |
| `compliance_first_launch_audit` | `package`（必填）、`serial`（可选） | 首启「同意隐私政策前违规收集」专项：选路注入 → 隐私弹窗停留取证（先不点同意）→ 点击同意并 `mark_agreed` → 前后对比 → 聚合与导出报告 |
| `permission_dialog_compliance_audit` | `package`（必填）、`serial`（可选） | 权限弹窗合规专项：弹窗前是否偷跑（对比 `permission` 模块 `requestPermissions` 事件与敏感接口事件先后）、拒绝后是否偷跑、授权后是否超范围 |
| `sdk_tracking_audit` | `package`（必填）、`serial`（可选） | 第三方 SDK 私自收集与高频超范围（R2 / R4）：静置观察自启动与后台轮询、SDK 栈归属核查、阈值对照、取证截图与整改建议汇总 |
| `non_root_injection_guide` | 无参数 | 非 Root 真机选路与排障指引（jailed 拦截、Gadget 适用边界、国产 ROM 安装确认页处理、INTERNET 权限、409 并发互斥与重连说明） |

> **WorkBuddy 等客户端怎么用**：若客户端聊天框提供 MCP Prompts 菜单，可直接选择模板填入参数；若没有展示 Prompt 入口，直接用自然语言调用工具也会按上述逻辑工作，例如对 AI 发送：
> 「用 camilleland 按首启同意前收集专项流程，检测 serial 为 `<设备序列号>` 的设备上的 `com.example.app`，最后给我聚合问题结论并导出 Word。」

## 合规规则速查（R1 ~ R5）

| 规则 | 默认等级 | 触发逻辑 | 配置项 |
| --- | --- | --- | --- |
| R1 同意前收集个人信息 | high | 隐私政策同意（T0）前发生非权限类敏感调用 | `enabled` / `level` |
| R2 第三方 SDK 私自收集 | medium（同意前升为 high） | 调用栈归属为第三方 SDK 时命中 | `enabled` / `level` |
| R3 同意前申请敏感权限 | medium | 同意前发生 `permission` 模块权限申请事件 | `enabled` / `level` |
| R4 高频/超范围读取 | medium | 10s 滑窗内同接口累计 `count` 超阈值后阶梯消费配额触发（默认 `default: 3`、`clipboard: 10`） | `enabled` / `level` / `thresholds` |
| R5 权限未授予/申请中读取 | medium | ① 实时权限快照 `perm_state == denied` 仍调用对应敏感接口；② 该权限组发起 `requestPermissions` 后 5s 窗口内未确认授予（含窗口期内仍为 `denied`）即读取，`reason` 记录距申请的具体毫秒数（权限组映射：location/phone/camera/media，读取 `perm_state` 经 1.5s 缓存由 `PackageManager.checkPermission` 获取；应用列表等 AppOps 特殊权限无精确快照时返回 `unknown`，仅按窗口分支判定） | `enabled` / `level` |

> **R5 真机实测说明与已知边界**：
> - **权限拒绝抛异常也会捕获**：Android/ColorOS 上定位等权限拒绝后，敏感接口常直接抛 `SecurityException`。Hook 已增强为对 `SecurityException` 调用尝试同样上报（消息标注「权限拒绝抛出异常被拦截」，原异常原样重抛不改变 App 逻辑；非安全类参数异常如 `IllegalArgumentException` 不上报以免产生噪音）。
> - **权限组按模块粗粒度映射**：`perm_state` 反映的是「该模块对应权限组」的整体状态（如 `phone` 模块看 `READ_PHONE_STATE`）。若模块内个别免权限接口（如部分 SIM 国家码/运营商名接口）在权限拒绝时也能返回，R5 也会命中，判定时可结合具体接口用途复核是否为免权限接口。
> - **国产 ROM 禁止 shell 撤销权限**：实测一加 ColorOS 禁止 `adb shell pm revoke`（报 `REVOKE_RUNTIME_PERMISSIONS` 缺失，`manage_permissions` 会如实返回 `ok=false` 而非假成功）；需用系统「设置 → 应用管理 → 权限」页撤销，或测试权限弹窗时点「不允许」。另注意：撤销定位等敏感权限可能导致系统重启目标进程，使当前会话断开（属正常系统行为，重连会话即可）。

## 持续集成与真机回归记录

仓库配置了 GitHub Actions（`.github/workflows/ci.yml`）：Windows + Python 3.11 跑 4 套纯离线单测（不依赖真机，共 49 项），Ubuntu 跑 Vue 前端构建检查。

**一加 ColorOS（Android 16）真机回归结果（2026-12-29）**：
- ✅ **多 Gadget 并存不串包**：监听旧默认端口的测试包（27042）与监听独立随机端口（如 22772）的测试包同时在后台 LISTEN；不传 `gadget_port` 重连后者时自动通过端口记忆找到 22772 并 attach 到目标包自身 PID，另一测试包 PID 与运行完全不受影响。
- ✅ **独立端口 + 自动重试**：`inject_gadget` 自动写入随机端口并在第 1 次尝试即进入 `running`，`job=done` 与真实会话状态一致；离线单测另覆盖重试 2 次成功、3 次全败 job 标 `error` 分支。
- ✅ **R5 核心分支真机验证**：权限拒绝后读取命中 R5（denied 分支，含被系统抛 SecurityException 拦截的调用尝试）；权限弹窗停留未点期间发起读取于申请后 6ms 命中 R5（窗口期分支并记录毫秒差）；授予权限后正常读取 `perm_state=granted`、`rules=[]` 不误报；Word/Excel 与 MCP `summarize_compliance_issues` 均正常输出 R5 原因与整改建议。

## 目录结构

```text
.
├── Start-Camille-Island.bat    # Windows 双击启动脚本
├── launch_island.py            # 智能启动器（复用已运行服务 / 拉起后台服务）
├── start_island.py             # 后端入口（含前端自动构建、frida-server 预热）
├── island/                     # Python 后端与核心引擎
│   ├── agent/                  # agent.js（16.x 原生桥）+ agent.bundle.js（17+ 内嵌 Java 桥）与构建配置
│   ├── core/                   # 会话管理、gadget.py 重打包注入、规则引擎、SDK 匹配、取证与报告
│   ├── server/                 # FastAPI REST + WebSocket 服务
│   └── mcp_server.py           # MCP Server（stdio / Streamable HTTP，兼容 mcp 1.x / 2.x）
├── web/                        # Vue 3 + Vite 前端源码
├── utlis/sdk.json              # 第三方 SDK 识别规则库（源自上游 Camille）
├── camille.py / script.js      # 保留的原版命令行程序（基于 Frida 16.x 内置 Java 桥，若在 17.x 下使用请用 Frida 17 REPL）
└── tests/                      # 单元测试（后端核心、预检拦截、Gadget 插桩与权限逻辑、MCP 工具层）
```

运行单元测试（均不需要真机）：

```bash
python tests/test_backend.py
python tests/test_precheck.py
python tests/test_gadget_and_tools.py
python tests/test_mcp.py
```

## 原版 Camille 说明

仓库保留了上游原版命令行工具 `camille.py` 与 `script.js`，习惯命令行的用户仍可照旧使用（详见 `docs/use.md` 与 [上游原版 README](docs/legacy_camille_readme.md)）：

```bash
python camille.py com.example.app -u phone,system -f demo.xls
```

## 致谢与声明

- 本项目基于 **[zhengjim/camille](https://github.com/zhengjim/camille)** 二次开发，感谢原作者 [@zhengjim](https://github.com/zhengjim) 及原项目贡献者在 Android 敏感接口 Hook 模块上的积累与开源分享。
- 本工具仅供**已获授权的 Android 应用安全测试与隐私合规自查**使用。请遵守相关法律法规，不得用于未授权测试。使用本工具产生的测试数据、截图与报告均保存在本地 `data/` 目录（已被 `.gitignore` 忽略，不会误传至公开仓库）。

## License

本项目自有代码采用 [MIT](LICENSE) 许可证。

第三方组件说明：
- `island/agent/agent.bundle.js` 内联打包了官方未修改的 [`frida-java-bridge`](https://github.com/frida/frida-java-bridge)（遵循其原许可 LGPL-2.0 WITH wxWindows-exception-3.1）。
- 运行时自动下载的 `frida-server` / `frida-gadget` 来自 [Frida 官方 Release](https://github.com/frida/frida/releases)（Frida 许可证为 wxWindows Library Licence 3.1）。
