---
name: chaoxing-c-homework
description: This skill should be used when completing C-language programming homework in the Windows desktop 学习通/超星 (Chaoxing) client by writing code in Dev-C++ 5.11, compiling and running it, capturing code-and-output screenshots, and uploading them to the answer boxes; and when sweeping all courses in the 学习通 client to audit assignment status (skip greyed-out/expired and finished items, auto-answer pure multiple-choice assignments after verifying accuracy and submit them, prepare file-upload/code assignments as drafts only and report for user review). It covers project creation, freshman-style compact for-loop code, clean screenshots without taskbar/AI icons/other apps, upload and staging without submitting, and the course-inspection workflow. Portable to any agent because it relies only on Python standard library (ctypes) plus Pillow and ordinary terminal commands, not on any vendor-specific tools.
agent_created: true
---

# 学习通 C 语言作业桌面实操

## 概述

本技能包含三条可组合的工作流：

- **A. C 语言编程题作业**：在 Windows 桌面端完成「学习通（超星）客户端 → C 语言编程作业」的全流程：查看题目 → 用桌面 Dev-C++ 5.11 新建 Console C 项目并编写符合大一新生水平的紧凑代码 → 真实编译运行核对输出 → 把「代码 + 运行结果」同屏截图（干净、无任务栏/AI 图标/其他软件）→ 上传到对应答题框 → 只做「暂存保存」，等待用户检查后再提交。
- **B. 全课程作业排查**：从「我的课程」逐个课程进入作业列表，跳过灰色过期与已完成/待批阅项；纯选择题作业自动作答（先核实答案准确）并提交；含文档/图片/代码上传或主观题的作业只做到暂存保存、不提交，排查结束后统一列清单交用户验收。检查过的页面顺手用 `cx_tools.py closetab` 点「×」关掉，避免顶部标签堆积。详见 `references/homework_inspection.md`。
- **C. 上传文档/简答类作业**：按题目要求制作文档（WPS 演示/Word 等）或提示词模板交给别的智能体补做，上传后只暂存；缺素材先问用户，不编造。通用处理模板与（脱敏）答案存档模板见 `references/answers_archive.md`。

> **首要纪律：最小影响**——除任务必需的目标窗口与文件，绝不干扰用户电脑上的其他窗口/程序/设置；操作前先读 `references/safety_and_recovery.md`。

本技能包自带全部脚本，只用 Python 标准库 `ctypes` + `Pillow` 与终端命令，不依赖任何智能体专有工具（浏览器 MCP、computer-use 等）。任何能执行命令行与读文件的智能体解压后按 `SKILL.md` 执行即可。

## 硬性要求（用户偏好，不得违背）

1. **代码风格**：像高职大一新生手打的作业。
   - 只用 `for` 循环（多重循环用嵌套 for）。
   - 不要蓝色注释（Dev-C++ 里注释会显示为蓝色），不要任何注释。
   - 变量声明能合并成一个 `int` 就合并，例如 `int n,i,j,k,space,star;`。
   - 紧凑：运算符两侧不留空格、不留多余空行、字符与字符之间不留不必要间隔（除非输出格式要求），但要保持基本缩进让代码像人手打。
   - 不用 `%2d` 之类取巧写法，个位数补空格用 `if` 判断；`n-i`、`2*i-1`、`i*j` 可直接写在循环或表达式里。
2. **必须真实运行**：写完要用 Dev-C++ 自带编译器编译并运行，检查输出与题目参考图逐字符一致；不能只凭代码推断。
3. **截图规范**：
   - 代码窗口（Dev-C++）与运行结果窗口（控制台）**同屏同时可见**。
   - 截图范围不含底部任务栏，尤其不能出现任务栏上的 AI 相关图标。
   - 除要求用到的内容外不得截到其他软件程序页面：截图前把其他窗口最小化，两个目标窗口铺满工作区，不露桌面图标、悬浮球或其他程序。
   - 截图保存后再上传，上传的图与保存的图一致。
4. **只暂存、不提交**：上传完成点「暂存保存」，绝不点「提交」；完成后告知用户等待检查，确认无误后才可提交。
5. **不破坏个人文件**：旧版本内容移入工作区备份目录归档，不永久删除；不递归删除桌面/文档等个人目录。
6. **课程排查规则**：逐个课程看作业列表，**灰色图标（已过期）的条目不再排查**，已完成/待批阅跳过；用户点名跳过的课程直接跳过。
7. **提交边界**：确认**全是选择题**的未完成作业，核实答案准确后自动作答并提交；凡涉及上传文档/图片/代码的作业、或混有简答/主观题的作业，只作答能确定的部分并「暂时保存」，**不提交**，全部排查结束后逐条列出暂存清单交用户验收。已有附件不要删改。
8. **最小影响（不得干扰用户电脑）**：只操作任务必需的目标窗口（学习通、Dev-C++、本次启动的控制台）和任务文件；**禁止**对隐藏/工具/托盘/输入法/系统/模拟器窗口做最小化、还原、移动、隐藏；禁止发 `Win+Tab`/`Alt+Tab` 等系统热键，组合键必须成对抬起；置顶只限目标窗口且截完/收尾立即取消；不关用户软件、不结束无关进程、不改系统设置、不删改用户文件。截图结束执行 `shot.py restore` 还原自己最小化的普通窗口，并截全屏确认桌面正常后再汇报。恢复手册见 `references/safety_and_recovery.md`。

## 环境与自检

- Windows 桌面，Dev-C++ 5.11 装在 `C:\Program Files (x86)\Dev-Cpp`（自带 MinGW64 编译器在 `MinGW64\bin`）。
- 学习通客户端已登录并打开作业页。
- Python 3 + Pillow（`pip install pillow`）。
- 所有脚本用 `python <脚本绝对路径> <子命令> [参数...]` 调用；坐标均为**物理像素**（脚本已做 DPI 感知）。示例环境为 2560×1600、任务栏在 y=1528，脚本自动读取 `Shell_TrayWnd` 上沿，需按实际屏幕换算坐标。

自检：

```bash
python scripts/win_helper.py list          # 列出可见窗口及矩形
python scripts/shot.py info                # 屏幕尺寸、任务栏上沿、建议截图高度
```

## 工作流

### 步骤 0 · 读题

学习通客户端**需用户手动打开**（自动化启动会白屏）。之后统一用学习通专用工具 `cx_tools.py`：

```bash
python scripts/cx_tools.py wake                 # 找窗口、最大化、置前；没开则提示 NOT_RUNNING（返回码 2）
python scripts/cx_tools.py read --save q.txt    # 整页读题：Ctrl+A→Ctrl+C→读剪贴板，题干/选项/填空文字一次拿全
python scripts/cx_tools.py read --click 1700 800 --save q.txt   # 焦点丢了或读空时，先点一下内容区再读
```

再用 `win_helper.py grab` 截图核对：题数、每题要求、参考输出图、选项位置、截止时间；滚动用 `scroll` / `key pgdn`。第一遍只做识别与记录，不动答题框。

### 步骤 1 · 新建 Console C 项目

必须按「新建项目」流程，不要直接开单个 .c 文件（否则 Dev-C++ 编译链容易报「源文件未编译」）。

- 菜单路径（最大化窗口、2560×1600 基准）：文件(50,60) → 新建(100,90) → 项目(450,110)；选 `Console Application`(1030,640)、`C 项目`(1310,848)、确定(1340,975)；保存对话框确定(1620,860)。
- **最稳的方式：用脚本启动并把源码带进编辑器**（先自动修复 `.dev`/`.layout`，再传「项目 + 源码」两个参数）：

```bash
python scripts/launch_devcpp.py "C:\Users\<用户>\Desktop\项目1.dev" --code "C:\Users\<用户>\Desktop\main.c"
```

  该脚本把 `Dev-Cpp\MinGW64\bin` 前置到 PATH 后启动 `devcpp.exe`（避免系统里其他版本 gcc 抢先导致链接失败），并先调用 `fix_dev.py` 规范化项目。
- **编辑区空白 = `.dev`/`.layout` 不规范**：Dev-C++ 5.11 的工程文件要求 `[Project]` 里有 `UnitCount=1`、`[Unit1]`（CRLF 换行）在文件**末尾** `[VersionInfo]` 之后、`FileName` 用相对文件名；`.layout` 里 `[Editors]` 不能是 `Order=` 空列表。缺任一项，项目树就没有源文件、或树有而编辑区仍空白。`fix_dev.py <项目.dev> [main.c]` 可一键修复（自动补 `UnitCount=1`、把 `[Unit1]` 挪到末尾并改 CRLF、重建 `.layout`）。若仍空白：先关掉 Dev-C++ 再重新执行上面的命令。
- 一题一个项目，项目文件与 `main.c` 放在桌面（文件对话框对绝对路径会误报「文件不存在」，用桌面简单文件名最稳）。多个项目同目录时 `Makefile.win` 只会保留最后编译的那个项目，`build_project.py` 会自动识别并回退到 gcc。

### 步骤 2 · 写代码

把代码写成 UTF-8 文本文件，用剪贴板粘贴进 Dev-C++ 编辑器（避免逐字符输入出错），再 Ctrl+S 保存：

```bash
python scripts/win_helper.py activate "Dev-C++ 5.11"
python scripts/win_helper.py click 600 400
python scripts/win_helper.py combo ctrl+a
python scripts/win_helper.py pastefile "C:\路径\code1.txt"
python scripts/win_helper.py combo ctrl+s
```

保存对话框弹出时用 `paste "项目N.dev 或 main.c"` + `key enter`。代码范例见 `references/code_examples.md`。

### 步骤 3 · 编译运行并核对

- Dev-C++ 内：F11 编译并运行、F9 编译、F10 运行；菜单「运行」(440,60) → 运行(475,82)。
- 若提示「源文件未编译」或链接失败：检查编译日志（`win_helper.py` 点击底部「编译日志」标签，约 (250,1220)），多为 PATH 中另一个 gcc 抢先。用 `launch_devcpp.py` 重启，或改用脚本编译（**推荐**）：

```bash
python scripts/build_project.py "项目1"
```

  脚本内部用 `mingw32-make.exe -B -f Makefile.win` 全量重建（`-B` 不能省：不带 `-B` 时 make 会打印 `Nothing to be done for 'all'` 且返回 0，但 exe 仍是旧的），`Makefile.win` 不属于该项目时自动回退为 `gcc.exe -o 项目N.exe main.c`，最后打印 exe 大小/时间并校验 `exe` 不早于 `main.c`；看到 `BUILD OK` 才算编译成功。
- 用 `run_console.py` 以 `cmd /k` 启动可执行文件保留运行结果窗口，并自动在控制台内输入测试数据（如 `9`）：

```bash
python scripts/run_console.py "C:\Users\<用户>\Desktop\项目1.exe" "9"
```

  脚本只关闭**自己上次**开的控制台（记录在 `%TEMP%\cx_console_state.json`），不会碰用户自己的 cmd 窗口；它会把新控制台置前（必要时点一下标题栏，不点正文、避免触发快速编辑选区），再粘贴输入并回车。

- 核对输出：逐字符比对题目参考图（星号个数、空格数、`i*j= 结果` 格式）。不一致先改代码再重编译。

### 步骤 4 · 干净同屏截图

```bash
python scripts/shot.py prep     # 仅最小化普通应用窗口（白名单），铺排 Dev-C++ 与控制台
python scripts/shot.py grab "C:\...\result1.png"
```

- `prep` 把 Dev-C++ 主窗口放到左半、控制台放右半，两者无缝覆盖整个工作区；只最小化**普通可见应用窗口**（白名单校验：有标题、有最小化按钮、无 owner、非工具窗、非系统/托盘/IME/驱动/模拟器类），记录句柄以便还原；不动任何辅助窗口。
- 截图后执行 `python scripts/shot.py restore` 把自己最小化的窗口还原；`grab` 保存后自动取消目标窗口的置顶。
- `grab` 调用 `PIL.ImageGrab`，裁剪到任务栏上沿再减 2 像素，因此底部任务栏与其上的 AI 图标完全不进入截图。
- 截图后**必须人工查看**，确认：只有代码窗口 + 结果窗口、无任务栏/AI 图标/其他软件页面、标题栏完整、代码与结果都清晰可见。不合要求就调整窗口位置后重截。
- 更保守的做法：不最小化任何窗口，直接排列目标窗口后用 `ImageGrab.grab(bbox=目标矩形)` 只抓目标区域（完全不碰其他窗口）。
- 把成品复制到桌面一份（上传用简单文件名）：`result1.png`、`result2.png`。

### 步骤 5 · 上传到学习通答题框

- 激活并最大化学习通（注意 `activate` 会还原窗口，最大化后再用 `ShowWindow(h,3)`）。
- 先**点击答题框内部**激活编辑器（蓝框 + 工具栏从「段落格式」占位态变成「段落 字体 16px」编辑态）；进入第 N 题可点右侧题号卡片（2560×1600 下题号 1 ≈ (1912,336)、题号 2 ≈ (1977,336)）。
- 点工具栏第二排的**图片图标**（⚗ 公式图标右边那个；位置随页面滚动变：Q1 实测 y≈1031、Q2 实测 y≈1129，x≈618 → 每次先 `win_helper.py grab` 截图放大确认再点，别复用旧坐标）。误点左边 ⚗ 会弹「化学结构」编辑器，点「取消」即可。
- 弹「图片」上传框 → 点「上传文件」(约 1360,1081) → 系统「打开」对话框（一般在桌面目录）→ 在**文件名框**(约 592,701) 粘贴 `resultN.png` 回车（不要粘绝对路径，会报「文件名无效」）。
- 替换旧图：先点答题框里的旧图片，按 `del` 删除，再走上传流程；删除后先「暂存保存」一次再上传更稳。
- 系统「打开」对话框弹出后可直接 `python scripts/cx_tools.py upload result1.png`（点文件名框→Ctrl+A→粘贴文件名→回车）。
- 全部上传后点右上「暂时保存」(约 2354,142)——**提交按钮在它右边 (约 2478,145)，绝不点**。用 `python scripts/cx_tools.py save --shot toast.png` 一步完成「点暂时保存 + 约 0.57 秒处截图」，正好抓「保存成功！完成后请及时提交作业！」（Toast 只显示约 1 秒；没抓到不代表失败，切到别的题再切回来或退出重进作业看图片还在即已保存）。作业列表在暂存后仍显示「未交」，属正常。
- 纯选择题作业要提交时：`python scripts/cx_tools.py submit --shot confirm.png` 只点「提交」并截下确认框，**脚本不代点「确定」**——看过截图确认题号全蓝后再人工点确定（约 1576~1588,927~931）。

### 步骤 6 · 收尾

向用户报告：题目、代码文件、运行结果核对结论、截图文件、上传与暂存状态；明确「未提交，等你检查」。把两张成品截图展示给用户。在工作区 `.workbuddy/memory/YYYY-MM-DD.md` 追加简短进度。

## 工作流 B · 全课程作业排查（客观题自动作答）

完整坐标、判断规则、踩坑与报告模板见 `references/homework_inspection.md`，要点：

1. 顶部「课程」标签 (约 550,88) → 「我的课程」(325,318) → 按课程卡片坐标逐个进入 → 左侧「作业」→ 可点「未完成」筛选 (约 799,375)，并翻页确认。
2. 判断：彩色图标 + 橙色倒计时 = 进行中；灰色图标（无倒计时、详情页截止时间已过）= 过期 → 跳过。已完成/待批阅跳过。
3. 纯选择题：`cx_tools.py read --click 1700 800 --save q.txt` 整页读题 → 逐题滚动截图换算坐标（选项列 x≈620）→ 点击作答 → 用右侧题号面板核对（浅蓝=已答、深蓝=当前、白=未答）→ 全部答完 `cx_tools.py submit` 点「提交」并截图确认框，核对后点确定 (1576~1588,927~931)。不确定的题先查官方文档再选。
4. 含上传/主观题：能做的做好上传，然后点右上「暂时保存」（侧栏可见布局约 (2360,152)），看到 toast「保存成功！完成后请及时提交作业！」，切走再点回验证保留，**不提交**。
5. **页面别堆积——检查完就关掉**：学习通每进一个课程/作业都会在顶部开一个新标签，全查完能堆十几个、每个挤到 ~180px 宽，点和读都容易歪。每检查完一页就执行 `python scripts/cx_tools.py closetab`（关掉当前激活标签，`closetab 2` 连关 2 个，`closetab all` 一路关到只剩最左侧「首页」，到首页会自动停手不关）。建议节奏：作业详情/作业作答读完 → `closetab`；一门课的作业列表查完 → `closetab` 关掉该课的作业页/课程标签，回到「课程」标签再进下一门。只有**已暂存成功或确认无需保存**的页面才关；不确定先 `--shot` 留截图再关。
6. 全部课程排查完后按模板报告：已提交清单、**暂存待验收清单**（含缺什么）、灰色跳过项、用户指定跳过项、无作业课程。
7. 常见坑：首击被吞先点空白；自动化中断导致鼠标左键拖选文字时先 `mouse_event(0x0004)` 松开再点空白；系统弹窗先关；每次滚动后重新截图定坐标。

## 脚本速查

| 脚本 | 主要子命令 |
| --- | --- |
| `scripts/win_helper.py` | `list` · `activate "标题" [--max]` · `move "标题" x y w h` · `click x y` · `dblclick x y` · `scroll x y n` · `key <键名> [次数]` · `combo ctrl+s` · `paste "文本"` · `pastefile "路径"` · `grab "输出.png" [底部裁切]` · `minimize "标题"` · `restore "标题"` · `close "标题"` |
| `scripts/shot.py` | `info` · `prep` · `grab "输出.png"` · `restore`（还原自己最小化的窗口并取消置顶） |
| `scripts/fix_dev.py` | `<项目.dev 路径> [源文件名]`：补 `UnitCount=1`、把 `[Unit1]` 归位到末尾（CRLF）、重建 `.layout` |
| `scripts/launch_devcpp.py` | `<项目.dev 路径> [--code "<main.c 路径>"] [--cwd "<目录>"] [--no-fix]`（先自动 fix，再连同源码一起打开） |
| `scripts/build_project.py` | `<项目名> [--dir "<目录>"]`：`make -B` 全量重建 / 回退 gcc，校验 exe 时间戳，输出 `BUILD OK` |
| `scripts/run_console.py` | `<exe 路径> [输入文本]`：只关自己上次的控制台；自动置前并粘贴输入+回车 |
| `scripts/cx_tools.py` | 学习通专用（与 `win_helper.py` 同目录）：`wake [--win 标题]` · `read [--click X Y] [--save q.txt] [--no-wake]` · `clip` · `paste "文本"` / `pastefile 路径` · `save [--shot png] [--delay 0.15] [--xy X Y]`（点暂时保存并抓 toast）· `submit [--shot png] [--xy X Y]`（点提交并截确认框，不代点确定）· `upload "result1.png" [--box X Y]` · `tabs [--from 截图.png] [--save marked.png]`（认当前激活标签与关闭×坐标）· `closetab [N\|all] [--shot png] [--min-left 380] [--xy X Y]`（点×关掉已检查的标签，到最左侧首页自动停手）· `click/scroll/grab/key/combo`（转 win_helper） |

## 参考资料

- `references/workflow_details.md`：完整踩坑记录、坐标表、失败恢复、界面识别要点。**遇到任何异常先查这里。**
- `references/homework_inspection.md`：全课程作业排查与客观题自动作答流程（判断规则、作答坐标、暂存验证、报告模板、排查记录模板、页面管理）。
- `references/code_examples.md`：两道多重循环题的新手风格代码与预期输出，作为代码风格与输出核对基准。
- `references/safety_and_recovery.md`：**最小影响原则**、窗口/按键纪律、桌面被误改后的恢复手册（Alt+Tab/任务视图残影、IME 白条、托盘白条、模拟器白屏）。做任何桌面自动化前先读。
- `references/answers_archive.md`：答案与作业状态存档模板（下次同题快速复用；个人真实答案只写本地副本），及上传文档/简答类作业的通用处理与提示词骨架。
- `README.md`：把本包投递给任意智能体的使用说明（零专有依赖）。
- `PROMPT.md`：单文件投喂版，不支持 Skill 目录的智能体可直接把其全文作为任务说明。
