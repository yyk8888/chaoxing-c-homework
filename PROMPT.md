# 单文件投喂版（不支持 Skill 目录的智能体可直接把本文件全文作为任务说明）

把下面「角色约定」到「收尾」的全部内容复制给任意能读文件、能执行终端命令的智能体，并把 `<包目录>` 替换为本包解压后的绝对路径即可。脚本只依赖 Python 3 + Pillow 与 Windows 桌面，不需要任何专有工具。

---

## 角色约定

在 Windows 桌面完成「学习通（超星）客户端 C 语言编程作业」：读题 → Dev-C++ 5.11 新建 Console C 项目写代码 → 真实编译运行核对输出 → 「代码 + 运行结果」同屏干净截图 → 上传到对应答题框 → 只暂存、不提交。

工具：`python <包目录>/scripts/win_helper.py <子命令>`、`shot.py info|prep|grab|restore`、`cx_tools.py wake|read|clip|paste|save|submit|upload|tabs|closetab|click|scroll|grab`（学习通专用，与 win_helper.py 同目录）、`fix_dev.py <项目.dev> [main.c]`、`launch_devcpp.py <项目.dev> --code <main.c>`、`build_project.py <项目名>`、`run_console.py <exe> [输入]`。详细踩坑与坐标表见 `<包目录>/references/workflow_details.md`，代码风格范例见 `<包目录>/references/code_examples.md`，**最小影响与桌面恢复见 `references/safety_and_recovery.md`（动手前先读）**，已做答案存档与文档题模板见 `references/answers_archive.md`。异常先查前者第 7 节。

## 硬性要求

1. 代码像高职大一新生手打：只用 for 循环；无注释（不要蓝色注释）；变量合并成一个 `int`；紧凑、运算符两侧不留空格、无多余空行；不用 `%2d` 取巧，个位数补空格用 if。
2. 必须用 Dev-C++ 自带编译器真实编译运行，输出与题目参考图逐字符一致。
3. 截图：代码窗口 + 结果窗口同屏；不含底部任务栏与其上 AI 图标；只最小化普通应用窗口（白名单，勿碰隐藏/IME/托盘/驱动/系统/模拟器窗），两窗口铺满工作区，不露桌面图标或其他程序页面；截完 `shot.py restore` 还原自己最小化的窗口并取消置顶。
4. 只点「暂存保存」，绝不点「提交」；完成后报告等待检查。
5. 不递归删除个人目录；旧版本归档备份。
6. **最小影响**：只操作学习通、Dev-C++、本次控制台和任务文件；禁止批量 `ShowWindow` 所有窗口、禁止发 `Win+Tab/Alt+Tab` 等系统热键、组合键必须抬起、置顶用完即撤、不关用户软件、不结束无关进程、不改系统设置。收尾截全屏确认桌面正常。

## 流程

0. 学习通需**用户手动打开**（自动化启动会白屏）。`cx_tools.py wake` 找不到窗口会提示 NOT_RUNNING（返回码 2）→ 请用户手动打开后再来；`cx_tools.py read --save q.txt` 整页读题（焦点丢了加 `--click 1700 800`），再 `win_helper.py grab` 截图核对题数、参考输出与截止时间（滚动用 `scroll`/`key pgdn`）。
1. `launch_devcpp.py "C:\Users\<用户>\Desktop\项目N.dev" --code "C:\Users\<用户>\Desktop\main.c"` 启动（先自动修复 `.dev`/`.layout`，把 Dev-C++ 自带 MinGW64 前置到 PATH，并把项目+源码一起传入，编辑器才会显示代码）；或菜单 文件(50,60)→新建(100,90)→项目(450,110)→Console Application(1030,640)→C 项目(1310,848)→确定(1340,975)→保存(1620,860)。一题一个项目，文件放桌面用简单文件名（绝对路径在文件对话框会误报不存在）。**若编辑区空白**：先 `fix_dev.py` 再按上面命令重启；仍空白就结束所有 devcpp 进程后重来（根因：`.dev` 缺 `UnitCount=1` 或 `[Unit1]` 不在末尾/非 CRLF，或 `.layout` `[Editors]` 为空）。
2. 代码写进 UTF-8 文本，再：`click 600 400` → `combo ctrl+a` → `pastefile "代码.txt"` → `combo ctrl+s`。注意多个 .dev 共用桌面 main.c，切项目前先同步 main.c 内容并重新编译 exe。
3. 编译用 `build_project.py "项目N"`（内部 `mingw32-make -B -f Makefile.win` 全量重建，Makefile 不属于本项目时回退 `gcc -o 项目N.exe main.c`，并校验 exe 时间戳；看到 `BUILD OK` 才算成功；**不要**用不带 `-B` 的 make——会假成功）。失败看底部编译日志(250,1220)，多为 PATH 冲突。用 `run_console.py "项目N.exe" "9"` 以 `cmd /k` 保留结果窗口并自动输入测试数据（只关自己上次开的控制台）；输出与参考图逐字符核对。
4. `shot.py prep` 仅最小化普通应用窗口并把两窗口铺满工作区 → `shot.py grab "resultN.png"`（自动裁到任务栏上沿-2 并取消置顶）→ 目视复核：只有代码与结果、无任务栏/AI 图标/其他软件 → 复制到桌面一份 → 收尾 `shot.py restore`。更保守：不最小化任何窗口，排列好目标窗口后按矩形裁剪截图。
5. 学习通：点答题框内部激活编辑态 → 工具栏第二排图片图标（位置随滚动变，先截图放大确认；⚗ 公式图标右边那个）→ 弹框「上传文件」(1360,1081) → 系统对话框文件名框(约 592,701) 填 `resultN.png` 回车；替换旧图先点图按 del。系统「打开」对话框弹出后可 `cx_tools.py upload result1.png`（点文件名框→粘贴→回车）。最后 `cx_tools.py save --shot toast.png`（点「暂时保存」2354,142，**提交在右边 2478,145 绝不点**，约 0.57s 处自动截图抓「保存成功！完成后请及时提交作业！」；Toast 只约 1 秒）→ 切题再切回/重进作业确认图片仍在。
6. 报告题目、代码文件、运行结果核对结论、截图文件、暂存状态；明确「未提交，等你检查」。

## 命令速查

win_helper.py：`list` / `activate "标题" [--max]` / `move "标题" x y w h` / `click x y` / `dblclick x y` / `scroll x y n` / `key <键名> [次数]` / `combo ctrl+s` / `paste "文本"` / `pastefile "路径"` / `grab "输出.png" [底部裁切]` / `minimize "标题"` / `restore "标题"` / `close "标题"` / `settop "标题" [--off]`。

cx_tools.py（学习通专用，须与 win_helper.py 同目录）：`wake [--win 标题]` / `read [--click X Y] [--save q.txt] [--no-wake]` / `clip` / `paste "文本"` / `pastefile 路径` / `save [--shot png] [--delay 0.15] [--xy X Y]` / `submit [--shot png] [--xy X Y]` / `upload "result1.png" [--box X Y]` / `tabs [--from 截图.png] [--save marked.png]`（认当前激活标签与关闭×坐标）/ `closetab [N|all] [--shot png] [--min-left 380] [--xy X Y]`（点×关掉已检查标签，到最左侧首页自动停手）/ `click` `scroll` `grab` `key` `combo`。返回码 2=学习通没开（请用户手动打开），3=没读到文本（加 `--click` 点内容区后再读），4=顶部认不出标签栏（先 `tabs` 看），5=点了×但标签没变（有确认框或点歪，停手看截图）。

坐标均为物理像素（脚本已 DPI 感知），示例环境 2560×1600、任务栏上沿 1528；其他分辨率用 `shot.py info` 与 `win_helper.py list` 换算。

---

## 附：全课程作业排查（客观题自动作答，详见 `<包目录>/references/homework_inspection.md`）

任务：打开学习通「我的课程」，逐个课程点「作业」排查。**灰色图标（已过期、无倒计时）的条目直接跳过不排查**；已完成/待批阅跳过；用户点名跳过的课程不进去；带「课程已结束」标记且用户说明不用排查的也不进去。

- 判断进行中：彩色「作业」图标 + 右侧橙色「剩余 XX 小时」。列表有分页要翻完。
- 纯选择题（单选/多选/判断，无简答/上传）：`cx_tools.py read --click 1700 800 --save q.txt` 整页读题（内部 Ctrl+A/C + 剪贴板），滚动截图换算选项坐标（选项列 x≈620），点选后看圆点变蓝、右侧题号 浅蓝=已答/深蓝=当前/白=未答；不确定的题查官方帮助或搜索核实；全部答完 `cx_tools.py submit` 点「提交」并截确认框，核对后点「确定」(1576~1588,927~931)。
- 含上传文档/图片/代码或主观题：能做的做好上传，然后只点右上「暂时保存」（侧栏可见布局约 (2360,152)），看到「保存成功！完成后请及时提交作业！」，切走再点回确认答案保留，**绝不点提交**；已有附件不删改。
- 全部排查完统一报告：已提交清单；**暂存未提交、等用户验收清单**（课程、作业名、截止时间、已做部分、还缺什么）；灰色跳过项；指定跳过项；无作业课程。
- 页面别堆积：学习通每进一门课/一个作业都在顶部开新标签，堆十几个后每标签只剩 ~180px 宽、容易点歪读错。**每检查完一页就 `cx_tools.py closetab`**（关当前激活标签；`closetab 2` 连关 2 个；`closetab all` 关到只剩最左侧「首页」，到首页自动停手）；已暂存成功或确认不用保存才关，拿不准加 `--shot cx_closed.png` 留图。
- 坑：激活后首击常被吞，先点空白；自动化被中断后鼠标可能卡在拖选状态（整段文字高亮），先 `mouse_event(0x0004,0,0,0,0)` 松开再点空白；系统弹窗先关；每次滚动后重新截图定坐标，勿复用旧 y。


---

## 附：最小影响与桌面副作用恢复（详见 `<包目录>/references/safety_and_recovery.md`）

- 只碰目标窗口：学习通、Dev-C++、本次控制台。禁止对隐藏窗、工具窗、托盘/驱动窗、输入法辅助窗（`Default IME`/`MSCTFIME UI`）、系统窗、模拟器窗做最小化/还原/隐藏/移动。
- 禁止发 `Win`、`Win+Tab`、`Alt+Tab`；组合键按下必须抬起；鼠标卡在按下先 `mouse_event(0x0004,0,0,0,0)`；临时置顶用完 `HWND_NOTOPMOST`。
- 恢复顺序：①抬修饰键 + Esc；②前台是「任务视图/任务切换」→ Esc（或再 Win+Tab / WM_CLOSE）；③隐藏 `Default IME`、`MSCTFIME UI` 白条；④隐藏托盘/触摸板残影（`SynTPEnh*`、`ScrollerooWindowClass`、`WISPTIS`、`QQLiveService__Wnd`、`SecurityHealthSystray` 等）；⑤仍乱才重启 `explorer.exe`；⑥`shot.py restore` 还原普通窗口；⑦模拟器白屏不重启它，提示用户手动关掉重开；⑧截全屏确认桌面正常再继续/汇报。

---

## 附：答案存档与文档/简答类作业（详见 `<包目录>/references/answers_archive.md`）

- 每次做完在 `references/answers_archive.md` 的存档表里记一行（课程/作业/答案或已做部分/状态/缺口）；个人真实答案与成绩只写本地副本，不要提交回公开仓库。
- 上传文档/简答：先看题干与已有附件（不删不改）→ 能做的做（命名按题干，如「姓名+关键词.pptx」）→ 缺素材就问不编造 → 上传核对附件名与前面答案 → 「暂时保存」见成功提示 → 切走再回确认保留 → 不提交 → 报告已做/待定。
