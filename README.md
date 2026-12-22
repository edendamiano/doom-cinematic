# Doom · Cinematic

写代码时，我总忍不住切回 Codex，看任务跑完没、是不是在等我回复。于是我把毁灭博士做成原生桌宠，让他用动作告诉我。

[下载桌宠](https://github.com/edendamiano/doom-cinematic/raw/refs/heads/main/release/Doom.zip)　·　[Mac 快捷操作](https://github.com/edendamiano/doom-cinematic/raw/refs/heads/main/release/Doom-Mac.zip)　·　[安装](#安装)

![绿袍静候表示空闲，施法表示工作中，双哨兵表示等你回复，白袍王座表示待审阅](release/Doom-States.png)

## 任务状态

<table>
<tr>
<td width="44%" align="center"><img src="release/Doom.gif" width="288" alt="Mac 上的七种法术与十四段动作"></td>
<td>

**只要还在施法，任务就还在跑。**

装上 Mac 快捷操作后，七种法术各有两套动作。下令时，他先抬眼，再向前伸出一只手。截雷时，他仰头接住闪电，收拳抵住胸甲，转肩把雷打回去。蚀日时，双臂托起黑日，猛然压下。

每轮七招各出一次，下一轮换动作、换顺序。空闲时，他才收手，披风随呼吸轻动。

[去掉特效，看七种法术的十四套动作](release/Doom-Poses.png)

双哨兵出现，轮到你回复。白袍登座，可以看结果了。红色幽影出现，任务失败。

</td>
</tr>
<tr>
<td>

**拖动他，往哪儿拖就往哪儿飞。**

横飞时身体前倾，双脚向后收。上升时掌心泛蓝，下降时转成金色，披风和光尾跟着八个方向转动。

唤醒时他会抬头。鼠标停在身上，掌心浮出符印，兜帽旁的光点会追着指针走。

</td>
<td align="center"><img src="release/Doom-Flight.gif" width="410" alt="Doom 向八个方向飞行"></td>
</tr>
</table>

## Mac 手势

悬停片刻，掌心送出一道微光。按下鼠标，绿盾从指尖展开。拖动就收盾起飞，在他身上松手，脚下亮起光环。

**想截当前页面，别点鼠标。** 把指针停在 Doom 身上，按住 **⌥ Option 约半秒**。看到十字光标就松开按键，拖选范围。双击 Doom 可以打开苹果计时器。

![九个手势，包括绿盾、计时器、选区截屏、飞行、黑日、金冠、引雷、星轨和法阵](release/Doom-Mac.png)

## 放大看施法

[下载整个项目](https://github.com/edendamiano/doom-cinematic/archive/refs/heads/main.zip)，解压后打开 `index.html`。点面具让他颔首，点右手截雷，点袍摆召唤哨兵，点躯干换招。慢拖飞行，长按加冕。

**快划出招**　↑ 雷霆　↓ 魔典　← 护盾　→ 哨兵　○ 蚀日

**五秒内接招**　↓ → 钢铁军团　← ↑ 逆转雷霆　↑ ○ 雷吞黑日　○ ↓ 禁书回响

按 **R** 看「君临」，**Esc** 取消连招，**空格** 暂停，**← →** 逐帧看。还可以单独回放一招、自动播放、慢放或切回原生尺寸。

[![短片《碎冠》中的面具、截雷、哨兵与王座](release/Doom.png)](release/Doom.mp4)

[看 20 秒短片《碎冠》](release/Doom.mp4)　·　[下载 15 个 Blender 场景](https://github.com/edendamiano/doom-cinematic/raw/refs/heads/main/release/Doom-Studio.zip)　·　[制作过程](studio/STUDIO.md)

## 安装

1. 解压 [Doom.zip](https://github.com/edendamiano/doom-cinematic/raw/refs/heads/main/release/Doom.zip)，把 `doom-cinematic` 文件夹放进 `~/.codex/pets/`。
2. 在客户端的 **设置 → Mini & Pets** 里选中 **Doom · Cinematic**，用 **Pet size** 调整大小。
3. 想用连续施法、绿盾、计时器和截屏，按 [Mac 安装说明](studio/desk/README.md#安装) 启用快捷操作。它会跟随客户端启动和退出。

## 下一招

你最想让 Doom 学会哪个动作，或者顺手帮你做哪件事？[告诉我](https://github.com/edendamiano/doom-cinematic/issues/new)。
