# DOOM · Cinematic v1.2.0

绿袍轻轻起伏，Doom 在等下一件事。工作时他翻开魔典，接连施展七种法术。双哨兵守门时轮到你回应，白袍王座出现时可以查看结果。

按住 Doom 拖动，他会张开双手悬空飞行。横飞时肩膀前压，双脚向后收起，脚下法阵随身体倾斜。上升时掌心泛蓝，俯冲时变成金色。

![八向飞行演示](release/Doom-Flight.gif)

[桌宠安装包](release/Doom.zip)  ·  [互动预览](index.html)  ·  [短片《碎冠》](release/Doom.mp4)  ·  [15 个 Blender 场景](release/Doom-Studio.zip)  ·  [构建指南](studio/STUDIO.md)

![绿袍空闲、工作施法、哨兵待命与白袍神君](release/Doom-States.png)

## 原生桌宠

安装包包含 `pet.json` 和一张 1536 × 3536 的透明 WebP 动画图集。角色保持静音，使用客户端自带的桌宠交互。

| 触发时机 | 对应动作 |
| --- | --- |
| 空闲 | 绿袍站立，轻微呼吸和披风起伏 |
| 工作 | 魔典、敕令、雷霆裁决、碎冠、蚀日、截雷、护盾连续衔接，约 20 秒一轮 |
| 等你输入 | 两台哨兵升起，Doom 展开双臂 |
| 任务完成、待审阅 | 白袍神君登座 |
| 失败 | 红色裂隙和幽影 |
| 悬停 | 原生掌心符印。安装 Mac 组件后，停留约 0.4 秒，掌心向指针送出一缕微光 |
| 唤醒 | 抬头致意 |
| 拖动 | 八向魔法飞行。双脚离地，掌中光芒在身后拉出尾迹 |
| 追视 | 兜帽旁的光点随指针方向变化，共十六个方向 |

原生图集由客户端选择状态。客户端可能在播放几轮后返回空闲。Mac 组件会在本地任务仍运行时接续手臂动作和法术，悬停与拖动期间暂时让出画面。若桌宠可见且暂无手势，任务正常结束时会闪过一次银白冠冕。双哨兵与白袍王座分别由客户端的等待和待审阅状态触发，持续时间由客户端决定。

### 安装与检查

1. 解压 [Doom.zip](release/Doom.zip)，将整个 `doom-cinematic` 文件夹放在 `~/.codex/pets/` 下。设置过 `CODEX_HOME` 的用户请使用对应目录下的 `pets/`。已有同名目录时，先将旧版移出安装目录并保留。
2. 在支持 v3 图集的桌面客户端中选择 **Doom · Cinematic**。若客户端仍显示旧图，切换一次桌宠或重新打开客户端。

也可在本地仓库根目录运行以下命令。安装程序遇到同名且内容不同的目录会停止。像素检查需要 Pillow。

```sh
python3 studio/verify.py release/Doom.zip --atlas
python3 -m unittest discover
python3 studio/verify.py release/Doom.zip --install
```

## Mac 快捷操作 v1.5.0

[下载 Apple 芯片版](release/Doom-Mac.zip) · [安装和源码构建](studio/desk/README.md)

需要 macOS 13 或更高版本。应用使用本地签名，未经过 Apple 公证。

桌面上只有客户端原来的 Doom。Mac 快捷操作给这个浮窗加上手势和光效，不占用菜单栏。启用自动跟随后，打开客户端即可使用，完全退出客户端时手势随之停止。关掉聊天窗口或者把客户端藏到后台，仍然可以使用桌宠。

| 操作 | 效果 |
| --- | --- |
| 点兜帽或面具 | 两束绿光从披风扣升起，在头顶合成金冠 |
| 点画面左侧的臂甲 | 蓝紫色闪电沿指节散成火星 |
| 点胸甲或画面右侧的手掌 | 翡翠星轨从掌心升起 |
| 点袍摆 | 脚边展开翡翠法阵 |
| 原地按住约 0.8 秒再松手 | 掌中黑日吸入碎片，随后收回。保持按住不会连播 |
| 双击 | 金色时轮展开，打开苹果「时钟」的计时器页 |
| ⌥ Option ＋ 悬停 | 指针放在 Doom 身上，单独按住 Option 约半秒，不点击即可进入系统选区截屏，适合在其他应用里截图 |
| 三击 | 若连击使客户端来到前台，会尝试先恢复原先的应用，再进入系统选区截屏。按 Esc 取消 |
| 拖动后松开 | 原生图集负责飞行。松手落在角色区域内时，脚边展开短暂的落地光环。拖动会取消连击 |

悬停只响应一次，离开后再移入可再次触发。单击松手即有反馈。第二击会等到系统连击间隔结束，期间按下第三次就取消时钟。快捷操作只在已校准的官方浮窗上生效，同一布局下换成其他宠物也会响应。程序不会读取截图或记录点击。

自动跟随只需在本机启用一次。手势运行时，重新打开「Doom 快捷操作」可以暂停，再打开一次即可恢复。也可以等下次启动客户端自动恢复。

[八种手势图解](release/Doom-Mac.png) · [Mac 安装、自动启动和关闭方法](studio/desk/README.md)

## 放大预览

下载并解压整个项目，将 `release` 文件夹保留在 `index.html` 旁边，再用浏览器打开 `index.html`。单文件版 `Doom.html` 已内嵌短片。

从角色身上起手。缓慢拖动可看八向魔法飞行，快速划动后松手可触发下列法术。这些施法手势用于放大预览。

| 手势 | 施法 |
| --- | --- |
| 向上快划 | 雷霆裁决 |
| 向下快划 | 秘法魔典 |
| 向左快划 | 碎石护盾 |
| 向右快划 | 召唤哨兵 |
| 顺时针或逆时针画一整圈 | 蚀日引力 |

- 轻点躯干轮换绿袍法术，快速连点会合并。施法中最多预留一个后续动作。按 Esc 取消预留。长按约 0.76 秒请求加冕，当前施法结束后再播放。白袍动作有 45 秒冷却，点选动作栏可随时回看。拖动时暂时切到飞行动作，松手后接着播放。
- 指针在角色身上停留约 0.41 秒，会触发一次抬眼。短时间内反复经过不会连播抬眼。悬停最多推迟自动施法 6.5 秒。
- 五秒内可连划两式，也可直接点下方箭头。↓ → 触发钢铁军团，← ↑ 触发逆转雷霆，↑ ○ 触发雷吞黑日，○ ↓ 触发禁书回响。
- 按 R 播放「君临」，召唤哨兵、牵引黑日、登临王座。Esc 可中止。
- 可单独点选任意动作。选择追视后移动指针。空格暂停或播放，左右方向键逐帧查看。
- 选择「原生尺寸」可直接查看安装包中的动画图集，试拖飞行或点选对应状态。轻点换法术、长按加冕、慢放和逐帧控制属于放大预览。

<p align="center"><img src="release/Doom.gif" width="288" alt="七式工作循环"></p>

## 《碎冠》 · Crownfall

雷电击中指尖。Doom 把它锁进碎石围成的盾里，用这股力量唤醒两台哨兵。幽影扑向碎冠的瞬间，雷声突然止住。白光退去，他已在王座上。

这部 20 秒的独立三维短片采用 1440 × 612 画幅、24 fps 与立体声配乐。互动预览内可单独回看八个段落。短片保留了最初的镜头和造型。

## Development

The native archive has no executable code. Its v3 grid contains 77 occupied cells and 59 transparent cells, including four flight poses per direction and 16 poses for gaze tracking. The animated WebP updates the idle, work and notification rows on separate tracks. The browser viewer uses a separate high-resolution timeline. See [the studio guide](studio/STUDIO.md) for builds and [SHA256SUMS](SHA256SUMS) for digests. An optional offline Chromium regression test lives in `tests/browser.cjs` and accepts the viewer path as its first argument. It requires Playwright and Chrome. Run `node tests/gestures.cjs index.html` for swipe, circle, drag, queue and cancellation checks. Run `node tests/desk.cjs index.html` for casting, tap zones and the sovereign sequence.

这是独立创作的非官方同人项目。MIT 许可仅适用于原创软件和技术文档。角色造型及相关标识归各自权利人所有。详见 [NOTICE.md](NOTICE.md)。
