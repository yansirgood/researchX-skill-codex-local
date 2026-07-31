# 自行修改与维护

本仓库可以直接 fork、clone 和修改。建议把“品牌/文档调整”和“研究逻辑调整”分开提交，便于审计和回退。

## 目录结构

```text
.agents/plugins/marketplace.json        Codex marketplace 入口
plugins/phd-skills-codex/
  .codex-plugin/plugin.json             插件清单
  skills/                               Codex 可发现的 skills
  hooks/                                生命周期 hooks
  agents/                               可选项目级 agent TOML
  scripts/                              hooks 和辅助脚本
  upstream/                             未修改的 phd-skills 固定快照
```

## 只改名称、描述或仓库地址

通常只需修改：

1. `.agents/plugins/marketplace.json`
   - `name`：marketplace ID
   - `interface.displayName`：Codex 中显示的名称
2. `plugins/phd-skills-codex/.codex-plugin/plugin.json`
   - `homepage`
   - `repository`
   - `interface.*`
3. 根目录的 `README.md` 与 `README.en.md`

为避免破坏已安装用户的升级路径，不建议随意改：

- 插件目录名 `plugins/phd-skills-codex`
- `plugin.json` 的 `name`
- marketplace 插件条目的 `name`

若确实要改插件 ID，三处必须完全一致，并重新安装。

## 调整复现逻辑

主要入口：

- `skills/reproduce/SKILL.md`：总流程
- `skills/reproduce/references/00-paperharness-integration.md`：PaperHarness 集成规则
- `skills/reproduce/scripts/repro_contract.py`：复现合同与阶段门禁
- `skills/paperharness/SKILL.md`：PaperHarness 操作协议
- `skills/paperharness/scripts/paperharness.py`：包装器

若只想增加新的 baseline 模板，优先新增 reference、schema 或示例，不要删除以下硬性约束：

- 论文设置与用户覆盖项分离记录
- 未知项必须标为缺失/待审
- smoke 通过前不能进入完整运行
- 完整训练必须得到明确授权
- 结果报告区分 paper fidelity 与 baseline fitness
- 所有关键结论保留证据路径

## 调整 hooks

- 声明：`hooks/hooks.json`
- 实现：`scripts/codex_hook.py`
- Windows 启动器：`scripts/run-hook.cmd`

修改后至少测试：

- 正常事件不会误拦截
- 危险路径、远程编辑和长任务规则仍然生效
- Stop 复核的递归保护仍然存在
- hooks 禁用时不会影响普通 skill

## 保留上游信息

公开再发布时请保留：

- `LICENSE`
- `LICENSE-PAPERHARNESS`
- `UPSTREAM_PROVENANCE.md`
- `upstream/`

如果升级上游版本，应同时更新固定 commit、迁移审计和验证记录。

## 验证

在仓库根目录运行插件验证器：

```powershell
py -3 "C:\Users\<you>\.codex\skills\.system\plugin-creator\scripts\validate_plugin.py" `
  ".\plugins\phd-skills-codex"
```

然后至少做：

1. JSON/TOML/Python 语法检查
2. 每个 `SKILL.md` 的快速校验
3. hooks 的允许与阻止路径测试
4. PaperHarness 最小样例的 build、validate 和 smoke dry-run
5. 在新 Codex 任务中调用 `$phd-help` 与 `$reproduce`

## 更新已安装的本地版本

修改完成后，为插件版本添加新的 Codex cachebuster，再重新安装：

```powershell
py -3 "C:\Users\<you>\.codex\skills\.system\plugin-creator\scripts\update_plugin_cachebuster.py" `
  ".\plugins\phd-skills-codex"

codex plugin marketplace upgrade researchX-skill-codex-local
codex plugin add phd-skills-codex@researchX-skill-codex-local
```

最后新建 Codex 任务进行验证。

