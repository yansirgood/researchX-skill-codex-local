# ResearchX Skill for Codex：安装与使用

本仓库是一个可直接添加到 Codex 的 GitHub marketplace。PaperHarness 源码已经内置，不需要单独 clone。

## 从 GitHub 安装

```powershell
codex plugin marketplace add yansirgood/researchX-skill-codex-local
codex plugin add phd-skills-codex@researchX-skill-codex-local
```

安装后：

1. 新建一个 Codex 任务，让 skills 和 hooks 重新加载。
2. 第一次触发 hooks 时审阅定义并选择信任。
3. 输入 `$phd-help` 检查插件是否可用。

## 从本地源码安装

先 clone：

```powershell
git clone https://github.com/yansirgood/researchX-skill-codex-local.git
Set-Location .\researchX-skill-codex-local
```

再添加本地 marketplace：

```powershell
codex plugin marketplace add (Get-Location).Path
codex plugin add phd-skills-codex@researchX-skill-codex-local
```

本地方式适合你自行修改和调试；GitHub 方式适合普通安装与分享。

## 启用、停用与卸载

在 Codex 中：

- `/plugins`：选择 `phd-skills-codex`，按空格启用或停用
- `/hooks`：审阅、启用或停用单个 hook

停用不会删除插件，可随时重新启用。切换后建议新建任务。

CLI 卸载：

```powershell
codex plugin remove phd-skills-codex@researchX-skill-codex-local
```

若不再需要 marketplace：

```powershell
codex plugin marketplace remove researchX-skill-codex-local
```

## 更新

```powershell
codex plugin marketplace upgrade researchX-skill-codex-local
codex plugin add phd-skills-codex@researchX-skill-codex-local
```

更新后新建任务。

## PaperHarness 依赖

只有在实际生成 PaperHarness kit 时才需要 Python 依赖。建议使用独立虚拟环境：

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
py -3 -m pip install -r ".\plugins\phd-skills-codex\skills\paperharness\vendor\requirements.txt"
```

依赖安装在你的研究环境中，不会自动写入全局 Python。

## 可选自定义 agents

Codex 插件不会自动全局注册仓库内的自定义 agent TOML。进入目标论文/代码项目后调用：

```text
$phd-setup
```

选择 Project custom agents。Codex 会先展示变更，再将以下文件复制到当前项目：

```text
.codex/agents/paper-auditor.toml
.codex/agents/experiment-analyzer.toml
```

完成后新建任务。

## 常用调用

```text
$phd-help
```

```text
$reproduce
请基于论文 <URL/PDF> 和代码仓库 <URL/本地路径>，
在我的实验设置下复现 <baseline 名称>。
先生成和验证 PaperHarness kit，只做环境检查与 smoke，
不要启动完整训练。
```

```text
$phd-xray
审计当前论文中的数字、术语、代码对齐、引用和评估实现。
```

## 开始复现时需要提供

最低输入：

1. 论文 URL、PDF 或正文
2. 官方代码 URL 或本地路径；没有官方代码也可明确说明
3. baseline、论文表格行或目标指标

自定义设置建议补充：

- 数据集、版本、split、预处理
- 模型、初始化、checkpoint
- batch size、梯度累积、优化器、学习率、scheduler、epoch/steps
- 数据增强、损失权重、seed
- GPU、显存、时间和费用上限
- 评估脚本、指标、容差、聚合方式
- smoke-only 或完整训练授权

未知字段可留空，会被记录为缺失或待审。

## 常见问题

### 是否必须单独安装 PaperHarness？

不需要。源码已内置，只需在真正使用时安装它的 Python 依赖。

### 能否只启用 skills，不启用 hooks？

可以。插件保持启用，在 `/hooks` 中停用不需要的 hook。

### 为什么启用后当前任务没有变化？

Codex 在任务开始时发现 skills、agents 和部分运行时能力。安装、更新或启停后，请新建任务。

### 完整训练会自动启动吗？

不会。复现合同默认不授权完整训练；需要用户明确授权，并且前置阶段与 smoke test 必须通过。

### 能否修改后上传到自己的 GitHub？

可以。请保留上游许可证、来源记录与原始快照。修改说明见 [docs/CUSTOMIZATION.zh-CN.md](docs/CUSTOMIZATION.zh-CN.md)。

