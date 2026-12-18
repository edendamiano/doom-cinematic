# DOOM · Cinematic

绿袍常驻，抬眼回应。等待时，Doom 会从身后唤醒两台哨兵。施法时，他让碎石升起，在掌前结成双盾。白金色从兜帽扫到衣摆，王座随之升起。

[桌宠安装包](release/Doom.zip)  ·  [互动预览](index.html)  ·  [短片《碎冠》](release/Doom.mp4)  ·  [12 个 Blender 场景](release/Doom-Studio.zip)  ·  [构建指南](studio/STUDIO.md)

![《碎冠》短片中的绿袍、截雷、哨兵与神君王座](release/Doom.png)

## 原生桌宠

安装包包含 `pet.json` 和一张 1536 × 3536 的透明 WebP 动画图集。角色保持静音，使用客户端自带的桌宠交互。

| 触发时机 | 对应动作 |
| --- | --- |
| 悬停 | 抬眼后保持绿袍。客户端重复播放该行时，四格显示同一姿势 |
| 待机 | 约 155 秒一轮。敕令、召唤哨兵、掌中碎冠、截雷、幽影、碎石护盾与神君升格依次出现，间隔约 14–26 秒 |
| 拖动与追视 | 八个移动方向，十六个视线方向 |
| 唤醒 | 双指截雷 |
| 工作 | 掌心维持碎冠，降低频繁切换时的视觉干扰 |
| 等待 | 张开传送门，唤醒两台哨兵 |
| 失败 | 幽影与红色裂隙 |
| 审阅 | 白袍神君在王座上抬手 |

客户端决定事件顺序、播放次数和恢复待机的时间。悬停结束后会恢复待机时间线。完整的待机轮换需要客户端播放 WebP 动画。只解码首帧的环境会显示绿袍常态和对应的原生事件动作。

### 安装与检查

1. 解压 [Doom.zip](release/Doom.zip)，将整个 `doom-cinematic` 文件夹放在 `~/.codex/pets/` 下。设置过 `CODEX_HOME` 的用户请使用对应目录下的 `pets/`。已有同名目录时，先将旧版移出安装目录并保留。
2. 在支持 v3 图集的桌面客户端中选择 **Doom · Cinematic**。若客户端仍显示旧图，切换一次桌宠或重新打开客户端。

也可在本地仓库根目录运行以下命令。安装程序遇到同名且内容不同的目录会停止。像素检查需要 Pillow。

```sh
python3 studio/verify.py release/Doom.zip --atlas
python3 -m unittest discover
python3 studio/verify.py release/Doom.zip --install
```

## 放大预览

下载并解压整个项目，将 `release` 文件夹保留在 `index.html` 旁边，再用浏览器打开 `index.html`。单文件版 `Doom.html` 已内嵌短片。

- 轻点轮换绿袍法术，快速连点会合并。施法中最多预留一个后续动作。长按约 0.76 秒请求加冕，当前施法结束后再播放。白袍动作有 45 秒冷却，点选动作栏可随时回看。拖动时会暂时切到移动动作，松开后接着播放。
- 指针在角色身上停留约 0.41 秒，会触发一次抬眼。短时间内反复经过不会连播抬眼。悬停最多推迟自动施法 6.5 秒。
- 可单独点选任意动作。选择追视后移动指针。空格暂停或播放，左右方向键逐帧查看。
- 选择「原生尺寸」可直接查看安装包中的动画图集，并按客户端的动作时序预演九种状态。轻点换法术、长按加冕、慢放和逐帧控制属于放大预览。

<p align="center"><img src="release/Doom.gif" width="288" alt="掌中碎冠、敕令、截雷、护盾、哨兵、幽影与加冕"></p>

## 《碎冠》 · Crownfall

雷电击中指尖。Doom 把它锁进碎石围成的盾里，用这股力量唤醒两台哨兵。幽影扑向碎冠的瞬间，雷声突然止住。白光退去，他已在王座上。

这部 20 秒的独立三维短片采用 1440 × 612 画幅、24 fps 与立体声配乐。互动预览内可单独回看八个段落。短片保留了最初的镜头和造型。

## Development

The native archive has no executable code. Its v3 grid contains 77 occupied cells and 59 transparent cells. A standard animated WebP updates only four synchronized idle cells. The browser viewer uses a separate high-resolution timeline. See [the studio guide](studio/STUDIO.md) for builds and [SHA256SUMS](SHA256SUMS) for digests. An optional offline Chromium regression test lives in `tests/browser.cjs` and accepts the viewer path as its first argument. It requires Playwright and Chrome.

这是独立创作的非官方同人项目。MIT 许可仅适用于原创软件和技术文档。角色造型及相关标识归各自权利人所有。详见 [NOTICE.md](NOTICE.md)。
