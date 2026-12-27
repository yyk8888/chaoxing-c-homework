# Changelog

本项目遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/) 风格，版本号遵循 [语义化版本](https://semver.org/lang/zh-CN/)。

## [v1.0.0] - 2026-12-27

首个公开版本。把学习通（超星）桌面客户端的作业流程固化为可移植技能包（Python 标准库 `ctypes` + Pillow，零专有依赖）。

### 新增

- **入口文档**：`SKILL.md`（技能入口）、`PROMPT.md`（单文件投喂版）、`README.md`（投递与适配说明）。
- **脚本（7 个）**：
  - `win_helper.py`：窗口枚举/激活/移动/点击/键盘/剪贴板/截图。
  - `shot.py`：白名单式最小化普通应用窗口并可还原、双窗铺满工作区、裁掉任务栏、自动取消置顶。
  - `fix_dev.py`：修复 Dev-C++ 5.11 `.dev` 工程（补 `UnitCount=1`、`[Unit1]` 归位到末尾并转 CRLF、重建 `.layout`），幂等。
  - `launch_devcpp.py`：把 Dev-C++ 自带 MinGW64 前置到 PATH，连同项目与源码启动，编辑器直接显示代码。
  - `build_project.py`：`mingw32-make -B` 全量重建，失败或 Makefile 不匹配时回退 gcc，校验 exe 时间戳并输出 `BUILD OK`。
  - `run_console.py`：`cmd /k` 运行并自动输入测试数据；只关闭自己上次记录的控制台窗口。
  - `cx_tools.py`：学习通专用——`wake`、`read`（整页读题）、`clip`、`paste`/`pastefile`、`save`（暂存并抓 toast）、`submit`（只弹确认框、不代点确定）、`upload`、`tabs`（像素识别激活标签与关闭×）、`closetab`（关已检查页面、首页自动停手）。
- **参考文档（5 份）**：`workflow_details.md`（坐标表/踩坑/排错）、`homework_inspection.md`（全课程排查与页面管理）、`safety_and_recovery.md`（最小影响与桌面恢复手册）、`answers_archive.md`（脱敏存档模板与提示词骨架）、`code_examples.md`（新手风格代码范例）。
- 仓库配套：`LICENSE`（MIT）、`.gitignore`、`requirements.txt`。

### 设计要点

- **只暂存、不提交**为默认红线；`submit` 只点「提交」并截确认框，由人确认后点「确定」。
- **最小影响**：不批量 `ShowWindow`、不碰隐藏/IME/托盘/系统/模拟器窗口、不发系统热键、置顶用完即撤、收尾截图自检。
- **零硬编码个人路径**：路径均由参数传入；屏幕尺寸与任务栏高度运行时读取。

[v1.0.0]: https://github.com/yyk8888/chaoxing-c-homework/releases/tag/v1.0.0
