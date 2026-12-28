# how-agentic-agent-dev

带新手从零做出一个能用的智能体（agent），也帮人修已经做好的。

这是一份给 [Claude Code](https://claude.com/claude-code) 用的 skill，讲解、流程图和代码注释都是中文。装上以后不用背文档，跟 Claude Code 说你想做什么，它就会一步一步带你做，每一步都有图、有代码、有跑出来的结果。

知识点来自 Datawhale 的 [How-Agentic](https://github.com/datawhalechina/how-agentic) 教程，十章都收了，再加上跑实验时踩过的 47 个坑。

**目录：** [适合谁](#适合谁) · [安装](#安装) · [怎么用](#怎么用) · [新手四关](#新手四关) · [只想看代码](#不装-skill只想看代码) · [里面有什么](#里面有什么) · [八个最要紧的坑](#八个最要紧的坑) · [常见问题](#常见问题) · [许可](#出处和许可)

## 适合谁

- **没做过智能体：** 第一关不用密钥、不花钱，一条命令就能看到它转起来。
- **做过一个，出了毛病：** 停不下来、忘了要求、说做好了其实没做，可以按症状找原因。
- **学过教程，想动手：** 每个知识点都配了能直接跑的小段代码。

如果你要做的事步骤能提前写死，它会直接告诉你写个普通脚本就够了。

## 安装

需要先装好 Claude Code 和 Git；要跑里面的代码，还需要 Python 3.12 以上。

Windows PowerShell：

```powershell
git clone https://github.com/Pineapple-Papaya/how-agentic-agent-dev.git "$HOME\.claude\skills\how-agentic-agent-dev"
```

macOS 或 Linux：

```bash
git clone https://github.com/Pineapple-Papaya/how-agentic-agent-dev.git ~/.claude/skills/how-agentic-agent-dev
```

重新打开 Claude Code 就能用。以后要更新，进到这个文件夹运行 `git pull`；不想要了，把这个文件夹删掉。

## 怎么用

直接用平常的话说，比如：

| 你可以这样说 | 它会怎么带你 |
| --- | --- |
| 我想做第一个智能体，没学过 | 先问你想让它做什么，再带你走新手四关 |
| 我想让它照着我的笔记回答问题 | 从现成的资料问答助手改起，回答里写出处 |
| 我的智能体一直转，停不下来 | 先看一条真实记录，再说原因和怎么改 |
| MCP 是什么意思 | 用大白话讲，配一张图和一段代码 |
| 改了提示词，不知道有没有变好 | 教你让新旧两版做同一批题来比 |
| 要不要训练一个自己的模型 | 先看有没有更便宜的改法，再决定练不练 |

没有自动用上的话，在 Claude Code 里输入 `/how-agentic-agent-dev`。

## 新手四关

```mermaid
flowchart LR
    A["① 看它转起来<br/>不用密钥"] --> B["② 接上真模型<br/>自己填密钥"]
    B --> C["③ 加一个<br/>你的工具"]
    C --> D["④ 放心让它<br/>改文件"]
    D --> E["按需要再加<br/>查资料、记忆、测评"]
```

| 关 | 做完你会 |
| --- | --- |
| ① 看它转起来 | 亲眼看到智能体转两圈，知道哪些事是模型做的、哪些是程序做的 |
| ② 接上真模型 | 让真模型自己决定先看哪份资料，再回答你 |
| ③ 加一个工具 | 给它加新本事，看它填错参数时怎么被挡下来 |
| ④ 让它改文件 | 它能改你的文件，但不会盖掉你刚改的内容 |

每一步都是图和代码对着看，像这样：

![图 1：行动循环，左边是流程图，右边是对应的代码和跑出来的结果](docs/flowcharts.png)

一共 18 张，下载以后用浏览器打开 `assets/flowcharts.html` 就能看全部，不用联网。在 GitHub 上可以先看[文字版](references/flowcharts.md)。

## 不装 skill，只想看代码

起步代码只用 Python 自带的库，不用装别的包：

```powershell
git clone https://github.com/Pineapple-Papaya/how-agentic-agent-dev.git
cd how-agentic-agent-dev/assets/starter
python -X utf8 step1.py
```

macOS 和 Linux 把 `python` 换成 `python3`。你会看到：

```text
第 1 轮 模型要用：查天气，程序查到：杭州：小雨
第 2 轮 模型回答：杭州有雨，记得带伞。
现在一共 4 条消息
```

接着照[新手四关](references/start.md)往下做。改过代码以后跑一遍 `python -X utf8 test_all.py`，不联网，全部通过才算改好。

### 接上真模型

1. 在 `assets/starter` 里把 `.env.example` 复制一份，改名叫 `.env`。
2. 打开 `.env`，填好地址、密钥和模型名。模型要选支持工具调用的，调用会按用量收费。
3. 运行 `python -X utf8 step2.py`。

**密钥只填进 `.env`**，不要贴进对话、写进代码或截图发人。`.gitignore` 已经把它排除在外，不会跟着代码一起上传。

## 里面有什么

```text
how-agentic-agent-dev/
├─ SKILL.md              主文件：怎么带新手，七步怎么走，出了毛病怎么查
├─ references/           要用到时才翻的资料
│  ├─ start.md           新手四关
│  ├─ concepts.md        21 个词，用大白话说
│  ├─ knowledge.md       知识点，按你想解决的问题找
│  ├─ flowcharts.md      18 张流程图的文字版，每张配一段能跑的代码
│  ├─ pitfalls.md        47 条踩过的坑，和 11 条没跑过的提醒
│  └─ experiments.md     实验数据，写明能说明什么、不能说明什么
└─ assets/
   ├─ flowcharts.html    18 张彩色流程图
   ├─ snippets/          每张图对应的代码，一个文件讲一件事
   └─ starter/           起步代码，复制一份就能改
```

起步代码里还有几样，用得上再加：

| 你遇到的事 | 用哪个文件 |
| --- | --- |
| 聊久了它忘了要求，或者越来越贵 | `context.py` |
| 想让它照着自己的资料回答 | `search.py` |
| 关掉再打开还要记得你 | `memory.py` |
| 改完不知道变好还是变坏 | `checker.py` |
| 想看合在一起是什么样 | `helper.py`，一个做好的资料问答助手 |

## 八个最要紧的坑

| 坑 | 怎么办 |
| --- | --- |
| 断网报成了「参数错」，它就一直改参数 | 参数错和没执行成分开报 |
| 它说查了 8 次，记录里是 4 次 | 次数、金额、文件，只认程序的记录 |
| 同一句报错，可能写了也可能没写 | 先读回来看，再决定重不重试 |
| 要求每次都送到了，方案还是没照做 | 送到以后，另外检查结果 |
| 「我没查到」说成了「资料里没有」 | 写明查过哪些文件、用了什么词 |
| 只说「错了」，改 8 遍都不对 | 附上判错的那份数据 |
| 只跑一遍看出来的差别，是碰巧 | 新旧两版各跑至少 5 遍 |
| 手册写了「不要用」，5 遍里还有 1 遍用了 | 必须做到的写进程序 |

完整的 47 条在 [pitfalls.md](references/pitfalls.md)，每条都写了看到什么、为什么、怎么办。

## 常见问题

**中文是乱码？** 命令里带上 `-X utf8`，比如 `python -X utf8 step1.py`。

**报 401？** 密钥不对，或者密钥和地址不是同一家的。

**报 404？** 地址填成了网页版，或者后面多写了 `/chat/completions`。

**一定要用 Claude Code 吗？** 讲解部分是给它读的。代码、流程图和参考资料可以单独看、单独跑。

**我的资料会被传出去吗？** 起步代码只把内容发给你在 `.env` 里填的模型服务商。用 Claude Code 时，它读到的文件会发给它背后的模型。不想让别人看到的，不要放进去。

## 哪些还没试过

- 起步代码用假模型测过，在 Linux 上全部通过；还没有接真模型长期用过，也没在 Windows 上逐项试过。
- 实验数据来自小规模的课程实验，用来帮你理解，换个模型或任务结果可能不同。

用的时候发现哪里不对，欢迎在 Issues 里说一声。贴报错之前，先看一眼里面有没有密钥。

## 出处和许可

知识点来自 Datawhale 的 [How-Agentic](https://github.com/datawhalechina/how-agentic) 教程（CC BY-NC-SA 4.0）。这里用自己的话和自己的代码重新讲，踩坑和数据来自跑它的实验。这是个人整理的学习作品，不是 Datawhale 的官方项目。

同样按 [CC BY-NC-SA 4.0](LICENSE) 分享：可以改、可以传，要注明来源，不能商用，改过的也要用同样的许可。
