# DOOM · Cinematic

**不用切回聊天窗口，也能一眼看出任务跑到了哪一步。**

我做这个桌宠，是因为工作时总想知道两件事，任务还在跑吗，轮到我回复了吗？于是把毁灭博士放进客户端原来的桌宠浮窗，让他用动作回答。工作时连续施法，等回复时召出哨兵，待审阅时登上王座。

日常操作也藏在动作里。拖动就飞，按下就亮盾，双击打开计时器。想截取眼前的页面，悬停按住 ⌥ Option 即可。后面三项由可选的 Mac 组件提供。

[**下载桌宠 v1.2.1**](release/Doom.zip)　·　[Mac 快捷操作 v1.5.1](release/Doom-Mac.zip)　·　[短片《碎冠》](release/Doom.mp4)　·　[Blender 工程](release/Doom-Studio.zip)

![四个任务状态，从绿袍静候到白袍登座](release/Doom-States.png)

## 看动作，认状态

<table>
<tr>
<td width="48%" align="center"><img src="release/Doom.gif" width="288" alt="魔典起手，连续施展七种法术"></td>
<td width="52%">

**为什么工作时一直施法？**

动作之间一旦站定，就容易让人以为任务停了。于是把魔典、敕令、雷霆裁决、碎冠、蚀日、截雷和护盾接成约 20 秒的循环。空闲时才收手，让披风随呼吸轻动。

**两种需要你看一眼的时刻**

双哨兵只用来等回复，白袍王座只用来等审阅。失败时改用红色裂隙和幽影，避免和正常施法混淆。

</td>
</tr>
<tr>
<td width="48%">

**拖动时，Doom 会飞。**

横向拖动时身体前倾约 38°，双脚收向身后。往上飞时掌心泛蓝，下降时变成金色。披风和光尾随八个方向变化。装有 Mac 组件时，在角色身上松手会亮起落地光环。

**停在他身边**

唤醒时抬头，悬停时掌心显出符印。客户端触发追视时，兜帽旁的光点会跟随指针，分十六个方向。

</td>
<td width="52%" align="center"><img src="release/Doom-Flight.gif" width="410" alt="八向飞行和反向魔法尾迹"></td>
</tr>
</table>

原生状态由客户端决定。若客户端提前切回站立，Mac 组件会根据最近一次主任务的运行状态接续施法。任务正常结束时会短暂亮起银冠。白袍王座仍需客户端发出待审阅提示。

## 按一下，绿盾从指尖展开

**Mac 快捷操作 · 截屏时不用点 Doom。** 把鼠标放到他身上，按住 **⌥ Option 约半秒**，看到十字光标就松开 Option，再拖选范围。这样不会因为点击桌宠而切走正在看的页面。按 Esc 取消。

![按下绿盾、双击计时器、Option 悬停截屏、飞行、长按黑日和四个部位的单击效果](release/Doom-Mac.png)

| 操作 | 反馈 |
| --- | --- |
| 悬停约 0.4 秒 | 掌心送出一缕微光。持续悬停只响应一次 |
| 按下、松开 | 按下时绿盾从落点展开。松开时看部位，面具亮金冠、左臂引雷、胸甲或右手亮星轨、袍摆展开法阵 |
| 原地按住至少 0.82 秒再松开 | 掌中黑日吸入碎片。拖动则收盾起飞 |
| 双击 | 打开 Apple「时钟」的计时器页，保留已有计时。连续多点不执行系统操作 |

## 放大看施法，自己接招

[下载整个项目](https://github.com/edendamiano/doom-cinematic/archive/refs/heads/main.zip)，解压后打开 `index.html`，保留旁边的 `release/`。选「原生尺寸」可预览客户端图集。下面的招式和快捷键只在放大预览中使用。

<table>
<tr>
<td width="50%">

**从角色身上起手**

悬停约 0.4 秒抬眼，轻点面具颔首，点画面右侧的手截雷，点袍摆召唤哨兵，点躯干轮换法术。慢拖飞行，长按约 0.76 秒请求加冕。

快划 ↑ 雷霆、↓ 魔典、← 护盾、→ 哨兵。画一整圈 ○ 触发蚀日引力。

</td>
<td width="50%">

**五秒内接第二式**

| 手势 | 连招 |
| --- | --- |
| ↓ → | 钢铁军团 |
| ← ↑ | 逆转雷霆 |
| ↑ ○ | 雷吞黑日 |
| ○ ↓ | 禁书回响 |

</td>
</tr>
</table>

按 **R** 播放「君临」，从召唤哨兵到白袍登座。**Esc** 取消连招或预留动作，**空格** 暂停，**← →** 逐帧查看。动作栏能单独回放，也可以切换自动播放和慢放。长按加冕有 45 秒冷却，动作栏可随时回看。

[![短片《碎冠》的四个镜头，面具、截雷、哨兵和王座](release/Doom.png)](release/Doom.mp4)

**[《碎冠》](release/Doom.mp4)** 是一部 20 秒的独立三维短片。雷电被锁进碎石护盾，唤醒两台哨兵。雷声停下，白袍神君已坐在王座上。桌宠本身保持静音。

在 [15 个 Blender 场景](release/Doom-Studio.zip)里，可以拆开看角色、披风、灯光和法阵是怎么配合的。飞行和施法都先在三维场景里完成，再渲染成桌宠需要的透明图集。

## 安装与启停

1. 解压 [Doom.zip](release/Doom.zip)，把整个 `doom-cinematic` 文件夹放进 `~/.codex/pets/`。自定义过 `CODEX_HOME` 时，使用对应的 `pets/`。升级前把同名旧版移到别处备份。
2. 在支持 v3 图集的桌面客户端里，打开 **设置 → Mini & Pets**，刷新并选择 **Doom · Cinematic**。现在就能看任务状态、悬停和拖动。
3. 想用绿盾、计时器和截屏，再装 **Mac 快捷操作**。它给同一个 Doom 加交互，桌面上仍然只有一个角色。

### 可选的 Mac 组件

[下载 Apple 芯片版](release/Doom-Mac.zip)，解压到 `~/Applications/`。需要 macOS 13 或更高版本。应用使用本地签名，未经 Apple 公证，也可[从源码构建](studio/desk/README.md#从源码构建)。

在终端执行一次，之后就能随客户端启动和退出。

```sh
"$HOME/Applications/Doom 快捷操作.app/Contents/MacOS/DoomActions" --enable-follow
```

正常打开会保持运行或恢复。按住 Shift 重新打开可暂停。识别依据是浮窗布局，换其他桌宠前请先暂停。组件只在本机读取最近主任务的状态和时间，不读取聊天正文或截图。[隐私、兼容性与故障检查](studio/desk/README.md)

<details>
<summary>制作思路、源码和验证</summary>

先在 Blender 里摆好骨骼、披风和光源，再把透明渲染缩到 192 × 208 像素。工作、空闲和提醒各用独立的动画行，客户端可以随时切换。原生安装包只有配置文件和一张 WebP 图集。

[15 个 Blender 场景](release/Doom-Studio.zip) · [制作流程](studio/STUDIO.md) · [文件校验值](SHA256SUMS)

```sh
python3 studio/verify.py release/Doom.zip --atlas
python3 -m unittest discover
bash tests/macos.sh
```

像素检查需要 Pillow。浏览器回归测试需要 Playwright 和 Chrome，可分别执行 `node tests/browser.cjs index.html`、`node tests/gestures.cjs index.html` 和 `node tests/desk.cjs index.html`。

</details>

## 你想让 Doom 接下来做什么？

我希望他在忙的时候让进度看得见，闲下来时能安静陪着你。哪两个状态看起来容易混淆？还有哪个日常操作值得做成魔法？欢迎[留言提建议](https://github.com/edendamiano/doom-cinematic/issues/new)。如果遇到手势没反应，附上系统版本、客户端版本和触发步骤，方便复现。

---

独立同人作品。原创代码和文档采用 MIT 许可，第三方角色、造型和商标归各自权利人所有。[许可范围](NOTICE.md)
