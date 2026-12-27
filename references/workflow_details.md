# 详细流程、坐标表与踩坑记录

**遇到异常先查本文件。** 坐标基于 2560×1600 物理像素、任务栏在底部 y=1528、Dev-C++ 与学习通均最大化；其他分辨率需按 `win_helper.py list` 的窗口矩形等比换算。所有脚本已调用 `SetProcessDPIAware()`，坐标单位均为物理像素。

## 1. 桌面控制基础

- 截屏用 `PIL.ImageGrab.grab()`；截图文件先落工作区，检查无误再复制一份到桌面用于上传。
- 窗口枚举用 `EnumWindows` + `GetWindowTextW` + `GetWindowRect` + `GetClassNameW`。`win_helper.py list` 打印句柄、标题、矩形；最小化窗口的坐标形如 `(-32000,-32000,...)`。
- 置前：`activate` 里先发一次 Alt 键再 `BringWindowToTop` + `SetForegroundWindow`，成功率高。
- `activate` 用 `ShowWindow(h,9)` 会**取消最大化**；需要最大化时用 `ShowWindow(h,3)` 再 `SetForegroundWindow`，之后不要再次调用 `activate`。
- 输入中文/代码一律走剪贴板：`set_clipboard`（CF_UNICODETEXT，UTF-16LE）→ `ctrl+v`。逐字符 keybd_event 输入中文会失败。

## 2. Dev-C++ 5.11 的两个关键陷阱

### 2.1 编译器 PATH 冲突（最常见运行失败原因）
系统 PATH 里若另有新版 gcc，Dev-C++ 调用它编译 main.c、链接时报 `cannot find -lxxx`/`skipping incompatible` 之类错误，界面显示「源文件未编译」或编译日志里链接失败。

解决：
1. 用 `launch_devcpp.py` 把 `Dev-Cpp\MinGW64\bin` 前置到 PATH 后启动 `devcpp.exe`；
2. 或直接用自带编译器的封装脚本验证/生成可执行文件（**推荐**）：
   ```
   python scripts/build_project.py "项目1"
   ```
   内部优先 `mingw32-make.exe -B -f Makefile.win` 全量重建；`Makefile.win` 的 `BIN` 不是本项目时自动回退 `gcc.exe -o 项目N.exe main.c`；最后校验 exe 不早于 `main.c`。
   **注意**：不带 `-B` 的 `mingw32-make -f Makefile.win` 可能打印 `Nothing to be done for 'all'` 并返回 0，但 exe 仍是旧的（make 认为 `main.o` 已最新）→ 假成功。手动命令也要加 `-B`：`mingw32-make.exe -B -f Makefile.win`。
   另一个坑：`Makefile.win` 是「当前目录共用一份」，用 Dev-C++ 编译别的项目（如探针工程）会把它覆盖成那个项目的 `BIN`/`OBJ`；编译完检查/重建匹配的 Makefile，或交给 `build_project.py` 自动判断。
3. 编译日志在 Dev-C++ 底部「编译日志」标签（约 (250,1220)），失败时先读它。

### 2.2 Delphi 程序最小化后主窗口 vis=0
Dev-C++ 是 Delphi 应用：最小化后主窗口 `TMainForm` 的 `IsWindowVisible` 变成 0，只剩 `TApplication` 窗口（标题类似「项目1 - Dev-C++」）在 `-48000`。`find` 只看可见窗口会找不到它。恢复必须：
- 用 `enum_windows(include_hidden=True)` 找到标题含 `Dev-C++ 5.11` 的 `TMainForm` 句柄；
- `ShowWindow(h,9)` + `MoveWindow(...)` 才真正恢复。
`shot.py prep` 已内置该逻辑。

### 2.3 多个 .dev 共用同一个 main.c
桌面 `项目1.dev`、`项目2.dev` 的 `[Unit1] FileName=main.c` 指向**同一个** `main.c`。切换项目时 Dev-C++ 直接读当前 `main.c` 内容，因此：
- 打开项目 N 前，先把 `main.c` 写成该题代码，并重新编译出 `项目N.exe`；
- 否则会出现「标题是项目1、编辑器里却是第二题代码」或「exe 是旧题」的错乱；
- 控制台窗口也要重启，不能复用上一题的 `cmd /k`。

### 2.4 打开项目后编辑区空白（`.dev` 与 `.layout` 的硬性格式，2026-12-27 实测）

现象：Dev-C++ 标题是「项目N - [项目N.dev]」，但左边项目树只有项目名没有 `main.c`，或树里有 `main.c` 但编辑区空白、没有标签页 → 截不了「代码+结果同屏」。

根因（用「新建项目」让 Dev-C++ 亲口生成的文件比对出来的）：Dev-C++ 5.11 认的工程文件必须同时满足——
1. `[Project]` 段里有 **`UnitCount=1`**（经常手写 `.dev` 时漏掉，缺它则 `[Unit1]` 被无视）；
2. `[Unit1]` 段在文件**末尾**、`[VersionInfo]` 之后，字段为 `FileName=main.c`（相对文件名，不能是绝对路径/正斜杠）、`CompileCpp=0`、`Folder=`、`Compile=1`、`Link=1`、`Priority=1000`、`OverrideBuildCmd=0`、`BuildCmd=`；
3. 全文 **CRLF** 换行；
4. 同名 `.layout` 文件必须已存在且 `[Editors]` 非空（有效样例：`Order=0` / `Focused=0` / `[Editor_0]` …）；陈旧空白 layout（`Order=` 空、`Focused=-1`）或没有 layout 时，编辑区仍会空白。

处理：
- `python scripts/fix_dev.py "C:\Users\<用户>\Desktop\项目1.dev" [main.c]` 一键修复（补 `UnitCount=1`、把 `[Unit1]` 归位到末尾并转 CRLF、重建 `.layout`；幂等，已正常则输出 `already OK`）。
- 启动时**同时传项目文件和源码文件**，编辑器才会立刻显示代码：
  `python scripts/launch_devcpp.py "…\项目1.dev" --code "…\main.c"`（内部先自动 fix，再以 `devcpp.exe 项目.dev main.c` 启动）。
- 若仍空白：`taskkill /F /IM devcpp.exe` 关掉所有 Dev-C++ 实例后重新执行上面的命令（旧实例/单实例复用会让带源码参数的启动失效）。
- Dev-C++ 自身「新建项目」的流程也有坑：新建后会得到一个**未保存的「未命名1」**，要 Ctrl+S 存成 `main.c` 并保存工程（关闭时弹「确定项目N? → Yes」）后，`.dev` 才会写入 `UnitCount=1` 和 `[Unit1]`。

## 3. 文件对话框陷阱

Windows 通用文件对话框在**工作区绝对路径**（如 `C:\Users\...\WorkBuddy\...\result1.png`）直接输入文件名常误报「文件不存在」。可靠做法：把待上传文件复制到桌面，在对话框左侧点「桌面」，用 `paste "result1.png"` + `key enter` 选简单文件名。Dev-C++ 保存 .dev/.c 同理用简单文件名。

## 4. Dev-C++ 界面坐标与快捷键（最大化基准）

| 动作 | 坐标/快捷键 |
| --- | --- |
| 文件菜单 | (50,60) |
| 新建子菜单 | (100,90) |
| 新建项目 | (450,110) |
| 新项目对话框：Console Application | (1030,640) |
| 新项目对话框：C 项目 | (1310,848) |
| 新项目对话框：确定 | (1340,975) |
| 保存项目对话框：确定/保存 | (1620,860) |
| 覆盖已有文件确认 | (1370,790) |
| 关闭旧项目/保存确认：否 | (1200~1350, 840~860)，按弹窗实际位置 |
| 运行菜单 | (440,60) |
| 运行菜单：运行 | (475,82) |
| 编译运行 | F11；编译 F9；运行 F10 |
| 保存 / 打开 | Ctrl+S / Ctrl+O |
| 编译日志标签 | (250,1220) |

项目对话框切换 Basic/Console 页签时注意当前选中项；选完 `Console Application` 后要选「C 项目」而不是 C++ 项目，确定后弹出保存对话框，输入 `项目N.dev`。

## 5. 学习通客户端坐标（最大化基准）

> 2026-12-27 实测（作业作答页，2560×1600，浏览器标签在顶部）；不同日期界面可能微调，先 `win_helper.py grab` 截图放大确认。

| 动作 | 坐标 |
| --- | --- |
| 顶部标签「作业作答」 | (420,42)；切回课程/作业列表标签约 (900,95) |
| 题号跳转：第 1 题 / 第 2 题 | (1912,336) / (1977,336) |
| 激活答题框编辑器 | 点答题框内部（如 (1000,1250)），工具栏从占位态变为「段落 字体 16px」编辑态 |
| 编辑态工具栏第二排：⚗ 公式 / 🖼 图片 | ⚗ ≈ (575, y)；🖼 ≈ (618, y)；y 随页面滚动变：Q1 实测 1031、Q2 实测 1129 → 用裁剪放大确认 |
| 图片弹窗「上传文件」 | (1360,1081) |
| 系统「打开」对话框的文件名框 | 约 (592,701)（对话框在桌面目录）→ 粘贴 `resultN.png` 后回车（自动落在桌面） |
| 删除答题框旧图片 | 点击图片后按 `del` |
| 「暂时保存」/「提交」 | (2354,142) / (2478,142)，**只点前者** |
| 参考图放大预览的关闭 X | (2252,1434)（误点题目图片会进全屏预览） |
| 误点 ⚗ 弹出的「化学结构」编辑器 → 取消 | 约 (2012,1334)（或按 Esc / 点弹窗右上角 X） |

**Toast 时机**：点「暂时保存」后「保存成功！完成后请及时提交作业！」只显示约 1 秒。脚本点击后 0.5~0.8 秒内截图才能抓到；2.5 秒后再截已消失，但保存已生效——以「切题再切回 / 退出重进作业图片仍在」为准。暂存后作业列表仍显示「未交」属正常。

- 学习通同时可能有「origin.png (2560×1530)」图片预览标签；切回作业作答标签再操作。
- 页面 DOM/自动化接口不可用时，一律用截图 + 坐标点击 + 键盘操作。
- 图片上传后稍等再截图确认插入成功；最后点「暂时保存」(2354,142)，**不点提交**。

### 5.1 学习通专用工具 `cx_tools.py`（2026-12-27 新增）

把原先散落在工作区 `_cxtools.py` 的剪贴板读页能力收编进包，并封装了暂存/提交/上传三个高频动作；与 `win_helper.py` 同目录即可用。

| 子命令 | 作用 | 说明 |
| --- | --- | --- |
| `wake [--win 标题]` | 找学习通窗口（优先可见、面积最大）→ 最大化 → 置前 | 没开则输出 `NOT_RUNNING: …` 并返回 **2**；不要尝试用命令启动客户端（会白屏），请用户手动打开 |
| `read [--click X Y] [--save q.txt] [--no-wake]` | 整页读题：置前→(可选点一下内容区)→Ctrl+A→Ctrl+C→读剪贴板 | 读出文本打印到标准输出（脚本内强制 UTF-8），`--save` 另存 UTF-8 文件；返回 **3** 表示没取到文本（加 `--click` 点内容区、别点输入框；`--no-wake` 会因新起进程抢焦点而失败，一般别用） |
| `clip` | 打印剪贴板文本 | 含重试 `OpenClipboard`，`GlobalLock` 等已设 argtypes |
| `paste "文本"` / `pastefile 路径` | 写剪贴板 + Ctrl+V | 给答题框、文件名框用 |
| `save [--shot png] [--delay 0.15] [--xy X Y]` | 点「暂时保存」→ 等待 → 截图 | 默认 (2354,142)、delay 0.15（`win_helper.click` 自带 0.25s，总覆盖约 0.57s，落在 toast 0.5~0.8s 区间）；输出 `TOAST_SHOT 路径` |
| `submit [--shot png] [--xy X Y]` | 点「提交」→ 0.9s 后截确认框 | 默认 (2478,145)；**只弹框不代点「确定」**，看截图核对题号全蓝后再人工点确定（约 1576~1588,927~931） |
| `upload "result1.png" [--box X Y]` | 系统「打开」对话框：点文件名框(592,701)→Ctrl+A→粘贴→回车 | 只给简单文件名（自动落在桌面目录），不要给绝对路径 |
| `tabs [--from 截图.png] [--save marked.png]` | 认顶部标签栏：输出 `TABBAR y=.. ACTIVE_TAB left=.. right=.. close_xy=(x,y) closable=..` | 学习通顶部是内嵌标签栏：非激活标签底色 `(242,244,247)`、激活标签白底、最右端有灰色「×」。`--save` 在关闭×位置画红圈便于核对；`--from` 可离线分析已有截图；返回 **4** = 顶部认不出标签栏 |
| `closetab [N\|all] [--shot png] [--min-left 380] [--xy X Y]` | 关掉当前激活标签：自动找「×」→点→再认一次确认激活标签变了；`N` 连关 N 个，`all` 关到只剩最左侧「首页」 | 激活标签 `left < 380`（首页）自动停手输出 `KEEP_FIRST`；`--shot cx_closed.png` 存档为 `cx_closed_1.png…`；返回 **5** = 点了×标签没变（确认框/点歪），`NOCHANGE` 时停手看截图。`--xy` 可强制指定 × 坐标（此时不启用最左保护） |
| `click / dblclick / scroll / grab / key / combo` | 直接转给 `win_helper.py` | 一个入口够用 |

实测（2026-12-27 17:20，学习通未运行时）：`wake`→`NOT_RUNNING`、rc=2；`clip` 正常打印；用临时记事本验证 `wake`（最大化+置前 `foreground=True`）、`read --save`（中文逐字一致、`READ_MATCH True`）、`paste`（写入后读回包含粘贴文本）；`save`/`submit`/`upload` 的坐标与之前手工实测一致，本次学习通未开只验证了命令解析与截图链路。

实测（2026-12-27 17:40，`tabs`/`closetab`）：① 对 6 张历史作业截图离线 `tabs --from` 全部认出（末位标签 `close_xy≈(2528,93)`、中间激活标签（如第 4 个标签）`close_xy≈(1814,93)`、两标签时「课程」`(748,93)`），`--save` 红圈正落在「×」上；② 用 WinForms 仿标签栏窗口（同底色/白底激活/灰×/8 个标签）实机端到端：`tabs` 认出 `close_xy=(2426,100)` 与绘制位置一致；`closetab 2` 后标签 8→6、`closetab all` 连关 5 个到只剩「首页」并输出 `KEEP_FIRST`、再 `closetab` 不再点；模拟窗口已关闭清理。学习通本次未开，真机 `closetab` 待下次打开时顺手复核一次即可。

## 6. 截图规范检查清单

1. `shot.py prep`：**只最小化普通可见应用窗口**（白名单校验：有标题、有最小化按钮、无 owner、非工具窗、非系统/托盘/IME/驱动/模拟器类），记录句柄；恢复 Dev-C++ 主窗与控制台。**禁止**遍历隐藏窗/辅助窗批量 `ShowWindow`（曾导致输入法白条、托盘残影、任务视图卡住、模拟器白屏，见 `safety_and_recovery.md`）。截图结束执行 `shot.py restore`。
2. 两窗口无缝铺满工作区：左 `(-10,0,W/2+20,H+4)`、右 `(W/2,0,W-W/2+10,H+4)`，微超出用来盖住窗口边框阴影、桌面图标和悬浮球；两窗口仅在排列与截图期间 TOPMOST，`grab`/`restore` 自动取消置顶。
3. `shot.py grab`：裁到 `(0,0,W,tray_top-2)`。示例 2560×1600、tray_top=1528 → 截图 2560×1526。
4. 目视复核：只有代码窗口 + 结果窗口；无任务栏、无 AI 图标（如豆包/WorkBuddy/Copilot 类）、无桌面图标、无其他软件页面；标题栏完整；代码与输出都清晰。
5. 不合格就调整窗口矩形重截，不要靠裁剪硬修掉中间露出的图标。

## 7. 常见错误速查

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| 「源文件未编译」/ 链接失败 | PATH 中其他 gcc 抢先 | `launch_devcpp.py` 重启，或自带 make/gcc 编译 |
| Dev-C++ 项目加载了但编辑区空白 / 树里无 main.c | `.dev` 缺 `UnitCount=1`、`[Unit1]` 位置或换行不对，或 `.layout` 陈旧/缺失 | `fix_dev.py` 修复 → `launch_devcpp.py 项目 --code main.c`；仍空白则 taskkill devcpp 后重来（见 §2.4） |
| make 打印 `Nothing to be done`（rc=0）但 exe 时间没变 | 不带 `-B`，make 认为 `main.o` 最新 | 用 `build_project.py` 或 `mingw32-make -B`，并核对 exe 时间戳 |
| `Makefile.win` 的 BIN/OBJ 变成别的工程 | 同目录共用一份，被 Dev-C++ 编译其他工程时覆盖 | `build_project.py` 会自动回退 gcc；需要时按 `BIN = 项目N.exe`、`main.o: main.c` 重建 |
| run_console 自动输入报 `OverflowError` 或没输进去 | 旧版 `GlobalUnlock` 缺 argtypes；控制台不在前台 | 新版已修（补齐 argtypes + 置前 + 标题栏点击）；仍不行看 `%TEMP%\cx_console_state.json` 的 hwnd 是否为 0，手动 `win_helper paste` + `key enter` |
| 别的 cmd 窗口被关了 | 旧版 `close_old_consoles` 枚举所有可见 cmd | 新版只关自己记录的 hwnd（状态文件）；不要用旧版 |
| 「保存成功」toast 没截到 | 只显示约 1 秒 | 点击「暂时保存」后 0.5~0.8s 内截图；或以切题→切回/重进作业验证保留 |
| Dev-C++ 窗口找不到了 | 最小化后主窗 vis=0 | include_hidden 枚举主窗句柄后 `ShowWindow(h,9)` |
| 截图里露出桌面/AI 图标 | 窗口没铺满或有其他程序置顶 | 重新 `prep`，检查两窗口矩形与 TOPMOST |
| 截图底部有任务栏图标 | 裁剪高度不够 | 用 `tray_top-2` 裁剪 |
| 文件对话框说「文件不存在」 | 绝对路径兼容问题 | 复制到桌面用简单文件名 |
| 代码与题目不符 / exe 是旧题 | 多个 .dev 共用 main.c | 先写 main.c 再打开项目并重新编译 exe |
| 控制台出现 `'9' 不是内部或外部命令` | 输入发到了 cmd 提示符而非程序 | 重启 `cmd /k 项目N.exe`，确认程序在等待输入后再粘贴 |
| 学习通标签点不动 | 窗口被还原或失去焦点 | `cx_tools.py wake`（找主窗→最大化→置前）后再点 |
| `cx_tools wake` 输出 NOT_RUNNING | 学习通没开或窗口标题不含「学习通」 | 请用户手动打开客户端；标题不同时加 `--win 标题片段` |
| `cx_tools read` 返回 3 / NO_TEXT | 焦点没在页面内容上（新进程抢焦点，或用了 `--no-wake`），或点在了输入框里 | 去掉 `--no-wake`，并加 `--click 1700 800`（内容区空白处）再读 |
| 暂存/提交点歪 | 布局不是「2560×1600 最大化、无侧栏」 | `save --xy X Y` / `submit --xy X Y` 覆盖坐标 |
| 检查课程后顶部堆了十几个标签、每个只剩 ~180px 宽，点课程/作业标签常点歪 | 学习通每个课程/作业页都新开顶部标签且不自动关 | 每检查完一页 `cx_tools.py closetab`；一门课完 `closetab all` 关到只剩首页；别点成窗口右上角的最小化/最大化/关闭（窗口按钮在标题栏 y≈20，标签「×」在 y≈92） |
| `cx_tools closetab` 输出 NO_TABBAR（rc=4）或 NOCHANGE（rc=5） | 不在主界面/窗口未最大化/布局不同；或关闭时弹了确认框、点在标题文字上 | 先 `cx_tools.py tabs --save marked.png` 看红圈是否落在「×」上，再用 `closetab --xy X Y`；NOCHANGE 时看 `--shot` 截图确认是否有弹窗 |

## 8. 收尾与数据保护

- 旧版本代码/项目/截图移入工作区 `_old_backup/` 归档，不永久删除；不递归删除桌面等个人目录。
- 每次完成后在工作区 `.workbuddy/memory/YYYY-MM-DD.md` 追加简短进度（题目、代码文件、运行结果、成绩/状态）。
- 交付时说明：未提交，等待用户检查；用户确认后才可点「提交」。
- **收尾自检**：`shot.py restore` 还原自己最小化的窗口 → 截全屏确认桌面无残影、任务栏正常、目标窗口在前 → 再汇报（恢复手册见 `safety_and_recovery.md`）。
