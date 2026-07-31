# ResearchX Skill for Codex

[English](README.en.md) | 简体中文

ResearchX Skill for Codex 是一个面向科研与论文复现的 Codex 插件包。它在不改动 `phd-skills` 核心研究流程的前提下，将原本针对 Claude Code 的命令、agents 与 hooks 迁移到 Codex，并内置 PaperHarness，用证据账本和阶段门禁管理论文/代码对齐、用户自定义实验设置、smoke test 与完整训练授权。

> 仓库名与 marketplace 名为 `researchX-skill-codex-local`；为保持兼容，插件内部 ID 仍为 `phd-skills-codex`。

## 能做什么

- 论文与代码仓库结构化审计
- 按论文原设置或用户自定义设置复现 baseline
- 将论文、代码、配置和证据编译成可审计的 PaperHarness kit
- 实验设计、消融设计、结果比较和失败诊断
- 文献检索、引用核验、论文写作与投稿前检查
- 通过 hooks 提醒引用、远程修改、长任务、破坏性路径、LaTeX、图片检查等风险
- 可选安装 `paper_auditor` 与 `experiment_analyzer` 两个 Codex 自定义 agent

插件包含 19 个可用 skill：12 个上游研究 skill、6 个由 Claude Code command 转换而来的 skill，以及内置的 `paperharness`。

## 安装

要求：

- Codex Desktop 或支持 `codex plugin` 的 Codex CLI
- Git
- Python 3.10+（只在实际使用 PaperHarness 时需要）

从 GitHub 添加 marketplace 并安装：

```powershell
codex plugin marketplace add yansirgood/researchX-skill-codex-local
codex plugin add phd-skills-codex@researchX-skill-codex-local
```

安装后新建一个 Codex 任务，让 skills 和 hooks 重新发现。第一次运行 hooks 时，请在 Codex 中审阅并信任它们；可使用 `/hooks` 查看或单独禁用。

本地源码安装、更新和卸载说明见 [INSTALL.zh-CN.md](INSTALL.zh-CN.md)。

## 启用与停用

- 在 Codex 的 `/plugins` 中选中插件并按空格，可启用或停用。
- 停用不会卸载，之后可以再次启用。
- `/hooks` 可单独管理 hooks 的信任和启停。
- 切换后建议新建任务，确保运行时状态完全刷新。

## 快速开始

查看所有能力：

```text
$phd-help
```

先生成复现计划和 smoke test，不启动完整训练：

```text
$reproduce
请基于论文 <URL/PDF> 和代码仓库 <URL/本地路径>，
在我的实验设置下复现 <baseline 名称>。
先生成并验证 PaperHarness kit，只做环境检查和 smoke test，
不要启动完整训练。
```

审计论文、代码和结果是否对齐：

```text
$phd-xray
审计当前论文中的数字、术语、代码对齐、引用和评估实现。
```

## 自定义 baseline 复现需要提供什么

最少需要：

1. 论文 URL、PDF 或提取后的正文
2. 官方代码仓库 URL 或本地代码路径；若没有官方代码，请明确说明
3. 要复现的 baseline、表格行或指标

为了按你自己的设置运行，建议再提供：

- 数据集版本、路径、split 与预处理
- 模型或骨干网络、初始化或 checkpoint
- batch size、梯度累积、优化器、学习率、scheduler、epoch/steps
- 数据增强、损失与权重
- seed 列表
- GPU 型号/数量、显存、时间或费用上限
- 评估脚本、指标、比较 checkpoint、容差和聚合方式
- 是否只允许 dry-run/smoke，或明确允许完整训练

未知项可以留空。流程会把它们记录为缺失或待审，不会擅自填入“常见默认值”。

## 复现流程与安全边界

`$reproduce` 使用阶段门禁：

```text
论文获取 → 仓库清点 → Harness 验证 → 缺口解决 → 环境就绪
→ 数据就绪 → smoke 通过 → 完整运行授权 → 完整运行 → 评估 → 报告
```

完整训练默认未授权。用户自定义设置会与论文原始设置分开记录，并分别报告：

- Paper fidelity：与论文原实验有多一致
- Baseline fitness：在用户声明的设置下，baseline 是否实现和评估正确

## PaperHarness

PaperHarness 源码已内置，无需另行 clone。首次真正生成 kit 时，如果提示缺少 Python 依赖，请在研究环境或独立虚拟环境中运行：

```powershell
py -3 -m pip install -r ".\plugins\phd-skills-codex\skills\paperharness\vendor\requirements.txt"
```

## 文档

- [安装与使用](INSTALL.zh-CN.md)
- [自行修改与维护](docs/CUSTOMIZATION.zh-CN.md)
- [验证记录](VERIFICATION.md)
- [Codex 迁移审计](plugins/phd-skills-codex/MIGRATION_AUDIT.md)
- [上游来源与固定版本](plugins/phd-skills-codex/UPSTREAM_PROVENANCE.md)
- [贡献指南](CONTRIBUTING.md)
- [安全说明](SECURITY.md)

## 已知限制

- 独立 Stop 复核需要 shell 可调用 `codex exec`；部分 Codex Desktop 安装环境无法调用时，会回退为一次带递归保护的父代理自检。
- Claude Code 的 `Notification` 没有完全等价的 Codex 事件，目前映射为 `SessionEnd`。
- 插件不会自动全局注册自定义 agent；使用 `$phd-setup` 可把 agent TOML 复制到当前项目的 `.codex/agents/`。

## 修改与再发布

你可以直接 fork 或 clone 后修改。建议先阅读 [docs/CUSTOMIZATION.zh-CN.md](docs/CUSTOMIZATION.zh-CN.md)，尤其不要删除：

- `LICENSE`
- `LICENSE-PAPERHARNESS`
- `UPSTREAM_PROVENANCE.md`
- `upstream/` 原始快照

## 来源与许可证

本项目基于以下 MIT 项目：

- [fcakyon/phd-skills](https://github.com/fcakyon/phd-skills)
- [plll4zzx/paper-harness](https://github.com/plll4zzx/paper-harness)

## 致谢

衷心感谢 [fcakyon/phd-skills](https://github.com/fcakyon/phd-skills) 的作者与所有贡献者，为科研工作流、论文写作、实验设计、复现方法和研究完整性守护提供了系统而扎实的基础。

衷心感谢 [plll4zzx/paper-harness](https://github.com/plll4zzx/paper-harness) 的作者与所有贡献者，为论文与代码映射、复现 kit 生成和可审计实验执行提供了关键实现。

ResearchX Skill for Codex 的适配与整合建立在这两个项目的工作之上。感谢他们选择开放源码，使这些研究工具能够被继续扩展并服务更多使用者。

详细 commit 固定信息见 [UPSTREAM_PROVENANCE.md](plugins/phd-skills-codex/UPSTREAM_PROVENANCE.md)。许可证文本保留在仓库根目录和插件目录中。
