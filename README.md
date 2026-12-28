# how-agentic-agent-dev

带新手从零做出一个能用的智能体，也帮人修已经做好的。这是一份给 Claude Code 用的 skill，讲解和代码注释都是中文。

```mermaid
flowchart LR
    A["① 看它转起来<br/>不用密钥"] --> B["② 接上真模型<br/>自己填密钥"]
    B --> C["③ 加一个<br/>你的工具"]
    C --> D["④ 放心让它<br/>改文件"]
    D --> E["按需要再加<br/>查资料、记忆、测评"]
```

## 安装

Windows PowerShell：

```powershell
git clone https://github.com/Pineapple-Papaya/how-agentic-agent-dev.git "$HOME\.claude\skills\how-agentic-agent-dev"
```

macOS 或 Linux：

```bash
git clone https://github.com/Pineapple-Papaya/how-agentic-agent-dev.git ~/.claude/skills/how-agentic-agent-dev
```

重新打开 Claude Code，跟它说「我想做第一个智能体」。以后要更新，在这个文件夹里运行 `git pull`。

## 只想先看看代码

需要 Python 3.12 以上，不用装别的包：

```powershell
cd assets/starter
python -X utf8 step1.py
python -X utf8 test_all.py
```

用浏览器打开 `assets/flowcharts.html`，可以左边看图、右边看对应的代码。

## 里面有什么

| 位置 | 内容 |
| --- | --- |
| `SKILL.md` | 主文件：怎么带新手，七步怎么走，出了毛病怎么查 |
| `references/start.md` | 新手四关 |
| `references/concepts.md` | 21 个词，用大白话说 |
| `references/knowledge.md` | 知识点，按你想解决的问题找 |
| `references/flowcharts.md` | 18 张流程图，每张配一段能跑的代码 |
| `references/pitfalls.md` | 47 条踩过的坑，和 11 条没跑过的提醒 |
| `references/experiments.md` | 实验数据，写明能说明什么、不能说明什么 |
| `assets/starter/` | 起步代码，只用 Python 自带的库 |

## 用之前先知道

- 起步代码用假模型测试过，在 Linux 上跑通。还没有接真模型长期用过，也没在 Windows 上逐项试过。
- 密钥只填进自己电脑上的 `.env`，这个文件已经排除在上传之外。
- 用真模型时，它读到的资料会发给模型服务商。

## 出处和许可

知识点来自 Datawhale 的 [How-Agentic](https://github.com/datawhalechina/how-agentic) 教程（CC BY-NC-SA 4.0），这里用自己的话和自己的代码重新讲，踩坑和数据来自跑它的实验。同样按 [CC BY-NC-SA 4.0](LICENSE) 分享：可以改、可以传，要注明来源，不能商用，改过的也要用同样的许可。
