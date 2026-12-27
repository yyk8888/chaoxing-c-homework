# chaoxing-c-homework

> 学习通（超星）客户端桌面自动化能力包 · v1.0.0
>
> 把「C 语言编程作业 → Dev-C++ 编写 → 真实编译运行 → 代码+结果干净同屏截图 → 上传暂存」「全课程作业排查 → 客观题核实后作答提交」「上传文档/简答题只暂存、等验收」三条流程固化成可移植技能，**内置「最小影响」桌面纪律**，零专有依赖。

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.9%2B-blue.svg)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Windows%2010%2F11-lightgrey.svg)](#环境要求)
[![Version](https://img.shields.io/badge/version-v1.0.0-orange.svg)](CHANGELOG.md)

> **English summary**: A portable skill package that automates Chaoxing (学习通) desktop-client homework workflows on Windows using only Python's `ctypes` + Pillow: Dev-C++ project creation/repair, compilation, clean side-by-side screenshots, tab detection/closing, and staged answer saving. No vendor-specific tools or cloud services. Documentation is in Chinese (matching the target app).

## 它解决什么

| 场景 | 能力 |
| --- | --- |
| **A · C 语言编程作业** | 读题 → 修复/启动 Dev-C++ 5.11 工程 → 粘贴代码 → `make -B` 全量重建（失败回退 gcc）→ `cmd /k` 运行并自动输入测试数据 → 仅最小化普通应用窗口、两窗铺满、裁掉任务栏的干净同屏截图 → 上传答题框 → **只暂存不提交** |
| **B · 全课程作业排查** | 逐个课程进作业列表，灰色过期/已完成/待批阅跳过；纯选择题整页读题、作答、核对题号面板后提交；混有主观题/上传题的只暂存；检查完一页用 `closetab` 关掉顶部标签，避免堆积；结束后输出清单报告 |
| **C · 文档/简答题** | 按题干做文档（或缺素材先问、不编造），上传核对附件，只暂存；内置给其他智能体的提示词骨架 |
| **桌面纪律** | 白名单式最小化、只关自己开的控制台、不批量 `ShowWindow`、不发系统热键、置顶用完即撤、收尾整屏自检；桌面被误改时有逐步恢复手册 |

## 环境要求

- **Windows 10/11**，学习通（超星）Windows 桌面客户端已登录并**由用户手动打开**（脚本自动启动客户端会白屏）。
- **Dev-C++ 5.11**（默认装在 `C:\Program Files (x86)\Dev-Cpp`，自带 MinGW64）。
- **Python 3.9+** 与 Pillow：`pip install -r requirements.txt`（脚本仅用标准库 `ctypes` + Pillow）。
- 无任何智能体专有依赖：不需要浏览器 MCP、computer-use、editor_sdk、厂商 API 或云端服务。

## 目录结构

```
chaoxing-c-homework/
├── SKILL.md                       # 技能入口：硬性要求、工作流、脚本速查
├── PROMPT.md                      # 单文件投喂版（任意能读文件/执行命令的智能体可直接粘贴）
├── README.md                      # 本文件：投递与适配说明
├── LICENSE / CHANGELOG.md         # MIT 许可证 / 版本记录
├── scripts/
│   ├── win_helper.py              # 窗口枚举/激活/移动/点击/键盘/剪贴板/截图
│   ├── shot.py                    # 仅最小化普通应用窗（白名单+可还原）+ 铺满工作区 + 裁任务栏 + restore
│   ├── fix_dev.py                 # 修复 .dev：补 UnitCount=1、[Unit1] 归位到末尾(CRLF)、重建 .layout
│   ├── launch_devcpp.py           # 以正确 PATH 启动 Dev-C++，--code 同时传源码让编辑器显示代码
│   ├── build_project.py           # make -B 全量重建 / 回退 gcc，校验 exe 时间戳，输出 BUILD OK
│   ├── run_console.py             # cmd /k 运行 exe 并自动输入测试数据；只关自己上次开的控制台
│   └── cx_tools.py                # 学习通专用：wake/read/save/submit/upload/tabs/closetab 等
└── references/
    ├── workflow_details.md        # 坐标表、踩坑、失败恢复、检查清单
    ├── homework_inspection.md     # 全课程作业排查、客观题自动作答、暂存验证与报告模板
    ├── safety_and_recovery.md     # 最小影响原则、按键/窗口纪律、桌面误改后的恢复手册
    ├── answers_archive.md         # 答案存档模板（已脱敏）、文档/简答处理与提示词骨架
    └── code_examples.md           # 新手风格代码范例与预期输出
```

## 三种投递方式

1. **支持 Skill 机制的智能体**（WorkBuddy / Claude 类）：把整个目录放到其 skills 目录（用户级 `~/.workbuddy/skills/` 或项目级 `.workbuddy/skills/`）。frontmatter 中的 `name` 与 `description` 会自动触发；`SKILL.md` 是唯一必需入口。
2. **无技能框架的智能体**：把 `PROMPT.md`（单文件投喂版，已自带完整流程与命令契约）或 `SKILL.md` 全文放入系统提示/对话首条消息，并说明「脚本位于 `<解压目录>/scripts/`，用终端调用」。细节按需让它读 `references/workflow_details.md`。
3. **纯人工/脚本化执行**：直接按 README 与 `SKILL.md` 的步骤调用脚本，不需要智能体。

## 最小可执行示例

```bash
S=/path/to/chaoxing-c-homework/scripts
python "$S/win_helper.py" list
python "$S/shot.py" info
python "$S/launch_devcpp.py" "C:\Users\<用户>\Desktop\项目1.dev" --code "C:\Users\<用户>\Desktop\main.c"
python "$S/win_helper.py" pastefile "C:\path\code1.txt"   # 需先点编辑器并 ctrl+a
python "$S/build_project.py" "项目1"                      # 看到 BUILD OK 且 exe 时间更新才算成功
python "$S/run_console.py" "C:\Users\<用户>\Desktop\项目1.exe" "9"
python "$S/shot.py" prep
python "$S/shot.py" grab "C:\Users\<用户>\Desktop\result1.png"
python "$S/shot.py" restore        # 收尾：还原自己最小化的窗口并取消置顶

# 学习通环节（cx_tools.py，客户端需已手动打开；未开会提示 NOT_RUNNING）
python "$S/cx_tools.py" wake
python "$S/cx_tools.py" read --save q.txt          # 整页读题到 q.txt
python "$S/cx_tools.py" upload result1.png         # 系统「打开」对话框已弹出时
python "$S/cx_tools.py" save --shot toast.png      # 点暂时保存并在约 0.57s 抓 toast
python "$S/cx_tools.py" submit --shot confirm.png  # 仅纯选择题作业：点提交并截确认框，不代点确定
python "$S/cx_tools.py" tabs                       # 认当前激活标签与关闭×坐标
python "$S/cx_tools.py" closetab                   # 检查完当前页：点激活标签的「×」关掉
python "$S/cx_tools.py" closetab all               # 一路关到只剩最左侧「首页」（到首页自动停手）
```

之后按 `SKILL.md` 步骤 5 上传、暂存、报告。

## `cx_tools.py` 子命令一览

| 子命令 | 作用 | 关键点 |
| --- | --- | --- |
| `wake [--win 标题]` | 找学习通窗口 → 最大化 → 置前 | 没开输出 `NOT_RUNNING`，返回码 **2**（请用户手动打开） |
| `read [--click X Y] [--save q.txt]` | 整页读题：Ctrl+A → Ctrl+C → 读剪贴板 | 返回码 **3** = 没读到文本，加 `--click 1700 800` 点内容区再读 |
| `clip` / `paste "文本"` / `pastefile 路径` | 读写剪贴板、粘贴 | 中文/代码一律走剪贴板 |
| `save [--shot png] [--xy X Y]` | 点「暂时保存」并约 0.57s 截图抓 toast | 默认 (2354,142)；**绝不点提交** |
| `submit [--shot png] [--xy X Y]` | 点「提交」并截确认框 | 只弹框，**不代点「确定」**；仅限纯选择题作业 |
| `upload "result1.png" [--box X Y]` | 在系统「打开」对话框填文件名并回车 | 只给简单文件名（自动落在桌面目录） |
| `tabs [--from 截图.png] [--save marked.png]` | 像素识别顶部标签栏：当前激活标签与关闭「×」坐标 | 返回码 **4** = 认不出标签栏 |
| `closetab [N\|all] [--shot png] [--xy X Y]` | 点「×」关闭激活标签并复验标签已变化；`all` 关到只剩首页 | 返回码 **5** = 点了×但标签没变（确认框/点歪），自动停手 |
| `click / dblclick / scroll / grab / key / combo` | 透传给 `win_helper.py` | 一个入口够用 |

## 适配不同机器

- 用户名/桌面路径、屏幕分辨率、任务栏位置可能不同：`shot.py info` 给出屏幕尺寸与建议截图高度；坐标表按 `win_helper.py list` 的窗口矩形等比换算。
- Dev-C++ 不在默认路径：修改 `launch_devcpp.py` 与 `build_project.py` 顶部的 `DEVCPP_DIR`。
- 打开项目若编辑区空白：先跑 `fix_dev.py <项目.dev>`（修 `.dev`/`.layout`），再用 `launch_devcpp.py <项目.dev> --code <main.c>` 重启 Dev-C++；仍空白就关掉旧 Dev-C++ 实例再来一次。
- 学习通窗口标题不同：`cx_tools.py` 各子命令可加 `--win 标题片段`，或设环境变量 `CX_WIN`；保存/提交/上传坐标不同时用 `--xy X Y` / `--box X Y` 覆盖（默认 `2354,142` / `2478,145` / `592,701`）。
- `tabs`/`closetab` 靠像素识别顶部标签栏（非激活标签底色 `242,244,247`、激活标签白底带「×」）：布局差异导致认不出时先 `tabs --save marked.png` 看红圈，再用 `closetab --xy X Y` 指定；也可 `tabs --from 截图.png` 离线分析旧截图。
- 任务在别的应用/客户端时，替换「上传」环节的坐标，其余截图与编译流程不变。

## 设计红线

- **只做「暂存保存」，绝不替用户点「提交」**（纯选择题排查场景除外），完成后报告等待用户检查。
- **最小影响**：只操作目标窗口（学习通、Dev-C++、本次控制台）和任务文件；不批量最小化/还原无关窗口，不碰隐藏/IME/托盘/驱动/系统/模拟器窗口，不发系统热键，不改系统设置，不关用户软件；收尾还原窗口、取消置顶并截全屏确认桌面正常。详见 `references/safety_and_recovery.md`。
- 不递归删除桌面/文档等个人目录；旧版本归档到备份目录。
- 截图不得包含任务栏、AI 图标或其他软件页面；必须真实编译运行验证输出。
- 排查课程时灰色图标（已过期）不排查；含上传文档/图片/代码或主观题的只暂存不提交，结束时列清单给用户验收；已有附件不删改。
- 缺素材/题目原文时先问用户，不编造。

## 免责声明

- 本项目仅用于**个人学习效率与桌面自动化技术研究**，与学习通/超星、Dev-C++ 官方无关，未获其授权或认可。
- 请遵守所在学校的学术诚信规定与平台用户协议；是否允许使用自动化工具以学校/课程要求为准，使用本工具产生的一切后果由使用者自负。
- 仓库内的课程名、作业名、坐标、答案存档模板均为**脱敏示例**，不代表任何真实课程或个人成绩。
- 本项目按「现状」提供，不附带任何明示或暗示的担保。

## 参与贡献

欢迎提 Issue / PR：新增适配（更多客户端版本、分辨率）、改进识别算法、补充踩坑记录。提交前请确认：不包含个人姓名/学号/学校/真实答案与截图；脚本仅依赖标准库 + Pillow；遵守最小影响红线。

## 许可证

[MIT](LICENSE) © 2026 yyk8888

## 版本记录

见 [CHANGELOG.md](CHANGELOG.md)。当前 **v1.0.0**（2026-12-27）：首个公开版本，含 7 个脚本、5 份参考文档与 3 份入口文档。
