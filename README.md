# CamilleLand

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
- **合规规则初判与 SDK 归属**：内置 R1 同意前收集、R2 第三方 SDK 私自收集、R3 同意前申请敏感权限、R4 高频/超范围读取；SDK 匹配采用栈帧包名前缀精确匹配与栈顶优先策略，规则与 SDK 库网页可配置。
- **延迟实时取证截图**：敏感行为发生后延迟可配置时间（默认 800ms）再实时抓取全新屏幕画面，确保截到异步弹出的权限弹窗等界面结果，而非行为前缓存帧。
- **自定义 Hook 编辑器**：网页直接添加类名/方法名/参数过滤规则动态下发；支持从调用栈一键 `+ Hook` 反向生成规则。
- **自动截图留证与报告导出**：SQLite 实时持久化，一键导出 Excel 双 Sheet（问题汇总 + 全量轨迹）与带截图、调用栈、整改建议的 Word 报告。
- **性能友好的投屏与留证**：「实时捕捉截图」开关默认关闭，提供手动「截一帧」；页面切后台自动暂停投屏拉流，空闲时零后台截图负担。
- **同时支持 Frida 16 与 Frida 17（适配 Android 15/16）**：
  - Frida 17 起不再内置 `Java` bridge，仓库已预编译好内嵌 `frida-java-bridge` 的 `island/agent/agent.bundle.js`（普通用户 `git clone` 后无需 Node 编译注入脚本，直接加载即可）。
  - 后端按本机 `frida` 主版本自动选择注入脚本（16.x 用 `agent.js`，17.x 用 `agent.bundle.js`），并自动下载部署与本机主版本一致的 `frida-server`（根权限方式自动兼容 Magisk `su -c`、toybox `su 0` 与模拟器 `adb root`，脚本经 stdin 传输不受 Windows 引号转义影响）。
- **免 Root 一键 Gadget 注入（重打包重签名）**：左栏「Gadget 注入（免 Root）」一键完成从设备拉取 APK（或上传本地 APK）→ 自动识别 CPU ABI → 自动准备 `apktool` 与官方匹配版本 `frida-gadget` → `apktool -r` 反编译并在 Application / 启动 Activity 注入 `loadLibrary` → 写入 `on_load: wait` 配置 → 回编译、`zipalign`、`apksigner` 签名 → 卸载原包并安装测试包 → 自动通过 `adb forward` 连接进程内 Gadget 并恢复放行冷启动，全程无需 Root 即可抓取首启「同意前收集」。
- **权限预授权与无线调试工具箱**：
  - **权限预授权（免 Root）**：通过 `pm grant/revoke` 管理定位、相机、麦克风、通讯录、电话、存储等 9 类敏感运行时权限，支持一键全授/全撤，方便对照测试「授权后超范围收集」「拒绝权限后是否偷跑」。
  - **无线调试 / Shizuku**：支持 `adb connect` 无线连接、`adb pair` 配对码配对、USB 切换 `tcpip` 网络监听；提供 Shizuku 安装/服务/`rish` 状态检测及能力边界说明。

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

## 目录结构

```text
.
├── Start-Camille-Island.bat    # Windows 双击启动脚本
├── launch_island.py            # 智能启动器（复用已运行服务 / 拉起后台服务）
├── start_island.py             # 后端入口（含前端自动构建、frida-server 预热）
├── island/                     # Python 后端与核心引擎
│   ├── agent/                  # agent.js（16.x 原生桥）+ agent.bundle.js（17+ 内嵌 Java 桥）与构建配置
│   ├── core/                   # 会话管理、gadget.py 重打包注入、规则引擎、SDK 匹配、取证与报告
│   └── server/                 # FastAPI REST + WebSocket 服务
├── web/                        # Vue 3 + Vite 前端源码
├── utlis/sdk.json              # 第三方 SDK 识别规则库（源自上游 Camille）
├── camille.py / script.js      # 保留的原版命令行程序（基于 Frida 16.x 内置 Java 桥，若在 17.x 下使用请用 Frida 17 REPL）
└── tests/                      # 单元测试（后端核心、预检拦截、Gadget 插桩与权限逻辑）
```

运行单元测试（均不需要真机）：

```bash
python tests/test_backend.py
python tests/test_precheck.py
python tests/test_gadget_and_tools.py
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
