<p align="center">
  <img src="docs/kaka-logo.png" width="110" height="110" alt="KAKA 漫剧">
</p>

<h1 align="center">KAKA 漫剧分镜导演</h1>
<p align="center"><strong>从一句对白，到下一个镜头。</strong></p>
<p align="center">为中文漫剧、动态漫与动画短剧设计的通用 Agent Skill。<br>从剧本编排表演、视线与切点，逐段交付首帧和视频提示词。<br>推荐搭配 <strong>Codex · Claude Code · Gemini CLI</strong> 使用。</p>

<p align="center">
  <a href="https://github.com/kakabian/kaka-storyboard/releases/download/v1.0.0/kaka-storyboard-1.0.0.zip"><strong>下载技能包</strong></a>　·　
  <a href="#install">安装使用</a>　·　
  <a href="#film">生成效果</a>　·　
  <a href="#sample">分镜实录</a>　·　
  <a href="https://github.com/kakabian/kaka-storyboard/releases/download/v1.0.0/kaka-storyboard-demo-1.0.0.zip">下载离线样稿</a>　·　
  <a href="references/board.md">校验与导出</a>
</p>
<p align="center">
  <img src="docs/badges/version.svg" alt="Skill v1.0.0">
  <img src="docs/badges/agent.svg" alt="Agent Skill">
  <img src="docs/badges/python.svg" alt="Python 3 标准库">
  <img src="docs/badges/test.svg" alt="32 项测试通过">
</p>

<a id="film"></a>

## 同一场《峡谷对决》，两种拍法

沈听澜掌心只剩一滴水。陆烬说江水已经烧干了，她却抬起手，让他看天上。

| [HappyWan](https://www.happywan.cn/) · 30 秒 | [Seedance 2.5](https://seed.bytedance.com/zh/seedance2_5) · 30 秒 |
| :---: | :---: |
| [![HappyWan 生成片段，悬在半空的水环迎上火凤](docs/happywan.webp)](https://github.com/kakabian/kaka-storyboard/releases/download/v1.0.0/kaka-storyboard-happywan-30s.mp4) | [![Seedance 2.5 生成片段，沈听澜伸掌，水龙撞上火翼，镜头落回石桥](docs/canyon.webp)](https://github.com/kakabian/kaka-storyboard/releases/download/v1.0.0/kaka-storyboard-canyon-30s.mp4) |
| [下载 HappyWan 原片](https://github.com/kakabian/kaka-storyboard/releases/download/v1.0.0/kaka-storyboard-happywan-30s.mp4) | [下载 Seedance 2.5 原片](https://github.com/kakabian/kaka-storyboard/releases/download/v1.0.0/kaka-storyboard-canyon-30s.mp4) |
| 720p · 60 fps · 原声 | 720p · 24 fps · 原声 |

两段动图均为静音节选。点击画面可以下载带声 MP4。模型名称由创作者提供，帧率取自成片文件。

**留意决胜前的三秒。** HappyWan 版先给两人一个同框，水环在左，火凤从右侧逼近。水火相撞，沈听澜翻身退开，镜头随即切到她的眼神。Seedance 2.5 版让她的手掌占住前景，水龙在身后显形，随后拉远，让观众看清它和火翼的距离。

<details>
<summary><strong>再看 Seedance 2.5 的 15 秒版 · 四秒之内，从指尖到峡谷</strong></summary>

<p align="center">
  <a href="https://github.com/kakabian/kaka-storyboard/releases/download/v1.0.0/kaka-storyboard-canyon-15s.mp4"><img src="docs/droplet.webp" width="640" alt="Seedance 2.5 生成的 15 秒版开场，从一滴水切到整条天河。"></a>
</p>

这一版从指尖的水滴起拍。镜头沿着它的轨迹上移，等水面铺满天空，再退到陆烬脚边。近处是他的身形，远处是石桥，观众一下就能看出这条河悬得有多高。

[下载 Seedance 2.5 · 15 秒原片](https://github.com/kakabian/kaka-storyboard/releases/download/v1.0.0/kaka-storyboard-canyon-15s.mp4)

</details>

技能负责分镜与提示词，视频由外部模型生成。下方《驿站门内》另用一场对白戏，展示从剧本到分镜稿的完整过程。

<a id="sample"></a>

## 一场戏，五个镜头

> 岑夏问：“你说过，开门就能回家。”阿澄没看信，只盯着门缝。门外传来一模一样的声音：“回家。”

这场戏的悬念，取决于观众能不能看清**阿澄没有开口**。所以第二镜留在他的脸上，画面边缘保留门缝。观众先听见那两个字，再看见黑潮涌进来。最后一镜才让信封从里面顶开。

[《驿站门内》原稿](assets/source.txt) · [完整排期](assets/demo.json) · [四列分镜表](docs/sample.md)

| 镜号 | 全局时间 | 导演处理 |
| --- | --- | --- |
| 01/001 | 0–2.9 秒 | 双人中景。岑夏的手压住信封，问到最后一个字才抬眼。 |
| 01/002 | 2.9–4.5 秒 | 切阿澄近景。门外传来“回家”，镜头内的人没有动嘴。 |
| 02/003 | 4.5–9.5 秒 | 双人全景连拍五秒。黑潮撞上光幕，阿澄退半步，裂纹留在幕上。 |
| 03/004 | 9.5–12.6 秒 | 留住上一镜的后撤站位和裂纹，等肩膀放松，阿澄才开口。 |
| 03/005 | 12.6–14 秒 | 切回台面。手没有离开，封舌却从里面翘了起来。 |

**3 段输入，5 个镜头，计划时长 14 秒。** 输入段决定每次提交多少内容，镜头决定观众何时换一个观察位置。一个输入段可以包含多个镜头。

![驿站门内的分镜审阅页，按段筛选，逐镜查看时间和画面重点](docs/overview.png)

<details>
<summary><strong>展开查看独立执行稿与复制界面</strong></summary>

每一段都写明起始画面、人物位置、声线和镜头变化。离线审阅页可以单独复制首帧提示词或视频提示词，也可以下载完整的 Markdown 预览。

![第 01 段的首帧提示词和视频提示词](docs/execution.png)

</details>

## 从剧本到执行稿

| 创作环节 | 重点处理 | 参考手册 |
| --- | --- | --- |
| 对白与表演 | 逐句保留原话，区分现场声、画外声与沉默。对白跨镜延续时只说一次。 | [文戏导演](references/directing.md) · [口型与时间](references/timing.md) |
| 场面调度 | 先确定空间关系和视线，再决定留镜、反打或换位。 | [类型场面](references/genres.md) · [实写对照](references/examples.md) |
| 动作与特效 | 分开安排动作起点、接触、反应与余势，记录特效对人物和环境的影响。 | [动作导演](references/action.md) · [特效设计](references/effects.md) |
| 跨镜接戏 | 追踪人物左右、手中物件、服饰、光源与已发生的变化，衔接上一段尾帧。 | [连续性](references/continuity.md) · [局部返修](references/repair.md) |
| 制作交付 | 从同一份排期导出审阅表、分段首帧、视频提示词和双字段文本。 | [交付格式](references/output.md) · [离线校验](references/board.md) |

<a id="install"></a>

## 安装与调用

**支持 Agent Skills 的智能体都可以使用。** 按你使用的工具选择安装位置即可。我们优先推荐 **Codex、Claude Code 和 Gemini CLI**，尤其适合多段剧本拆分、跨镜连续性检查和局部返修。效果也取决于所用模型、可读取的参考资料和工具权限。

### 方法一 · 让 Agent 安装

把下面这段发给能访问 GitHub 和本地文件的 Agent。

```text
请从 https://github.com/kakabian/kaka-storyboard 安装 kaka-storyboard。
仓库根目录就是技能目录，请按当前 Agent 的个人技能规范安装。
保留 SKILL.md、agents、assets、references 和 scripts 的相对位置。
安装后检查技能是否可发现，用 assets/source.txt 试排一场戏。
```

### 方法二 · 下载 ZIP

[下载技能包](https://github.com/kakabian/kaka-storyboard/releases/download/v1.0.0/kaka-storyboard-1.0.0.zip)，解压后将整个 `kaka-storyboard` 文件夹放到下表所示位置。打开该文件夹应直接看到 `SKILL.md`。

| 推荐工具 | 个人技能目录 | 怎么开始 |
| --- | --- | --- |
| [Codex](https://learn.chatgpt.com/docs/build-skills) | `~/.agents/skills/kaka-storyboard/` | 输入 `$kaka-storyboard`，附上剧本 |
| [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills/kaka-storyboard/` | 输入 `/kaka-storyboard`，说明分镜要求 |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/) | `~/.gemini/skills/kaka-storyboard/` | 运行 `/skills reload`，再说「请用 kaka-storyboard 拆分这段剧本」 |

`~` 代表用户主目录，Windows 资源管理器里可用 `%USERPROFILE%` 打开。安装后若列表未更新，请重新打开会话。Gemini CLI 也支持[从 Git 仓库直接安装](https://geminicli.com/docs/cli/using-agent-skills/#install-a-skill)。

```sh
gemini skills install https://github.com/kakabian/kaka-storyboard.git
```

**其他 Agent** 按各自的 [Agent Skills](https://agentskills.io/specification) 导入方式加载整个文件夹。没有技能管理器时，可将技能目录放入工作区，要求助手先读 `SKILL.md`，再按任务读取 `references/` 下的相关手册。仅做文字分镜可以直接对话，运行离线校验和导出需要 Python 3 与本地文件权限。

### 第一次调用

把下面这段连同自己的剧本一起发送，或先用[仓库样稿](assets/source.txt)试跑。

```text
请用 kaka-storyboard 把以下剧本拆成 16:9 的二维动态漫画分镜。
每段最多 10 秒，保留每句原话和声源。来不及说完就换段。
先交付四列分镜表，再给每段独立的首帧和视频提示词。

岑夏把信按在柜台上，问：“你说过，开门就能回家。”
阿澄看着门缝，嘴唇没有动。门外传来和他一样的声音：“回家。”
```

已有成片或旧稿时，也可以只修一处。

```text
请用 kaka-storyboard 检查第 2 镜到第 3 镜的接戏。
上一镜人物右手压着信封，下一镜这只手却在推门。
保留原对白、镜号和总时长，只改冲突处，列出修改前后差异。
```

## 离线校验与导出

**Agent 负责读剧本和编排镜头，Python 脚本负责检查结构化排期并生成文件。** 只想看效果，可先下载[离线样稿](https://github.com/kakabian/kaka-storyboard/releases/download/v1.0.0/kaka-storyboard-demo-1.0.0.zip)，解压后用浏览器打开 `预览.html`。

在技能目录运行以下命令。脚本只使用 Python 3 标准库，示例通过 Python 3.13 测试。再次导出时请换一个新目录，避免同名文件冲突。

```bash
python -B scripts/board.py assets/demo.json --source assets/source.txt --out output/demo
python -B scripts/test_board.py
```

| 生成文件 | 用途 |
| --- | --- |
| `预览.html` | 离线筛选分段，查看镜头与独立执行稿，复制首帧或视频文本 |
| `时间总览.md` | 逐镜核对全局时间、镜长和画面重点 |
| `完整提示词.md` | 按段交付首帧与视频提示词 |
| `双字段.txt` | 按[示例协议](references/output.md)封装，接入前核对目标工具的字段 |
| `核对结果.txt` | 查看已登记的台词、事件和结构检查范围 |

仅需审片时，在导出命令末尾加 `--preview-only`，预览页不包含独立执行稿。

### 使用边界

- 脚本接收符合[排期规范](references/board.md)的 JSON。使用 `--source` 校对引语时，原稿需用中文双引号标明每次发声。
- 自动校验覆盖已登记的台词、事件、时间和状态。实际口型、表演、画面连续性仍需结合成片复核。
- 技能交付分镜与提示词，生成图片和视频需要另选工具。离线导出脚本不请求外部模型，也无需 API Key。

---

<p align="center"><strong><a href="https://aigckaka.com/">KAKA 漫剧</a></strong>　·　<a href="https://github.com/kakabian">GitHub</a>　·　<a href="https://share.aigckaka.com/">KAKA 提示词库</a></p>
