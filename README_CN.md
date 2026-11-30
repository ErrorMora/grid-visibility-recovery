# 去除战争迷雾（Fog of War Removal）

[English](README.md) · [完整中文项目](zh_cn/)

这是一个用于检查合成网格数据的 Python 库。它基于同一份数据生成两种视图，跟踪实体生命周期，并在更新失败或场景重置时保持视图状态一致。

## 模型如何工作

| 模块 | 职责 |
| --- | --- |
| `grid` | 保存不可变的网格行。基准视图显示有测量覆盖的单元格，检查视图显示所有值。单条目缓存以网格快照和视图模式为键。 |
| `entities` | 创建和移除带标识符的实体。代次编号用于区分先后使用同一个 ID 的实体。 |
| `session` | 发布包含网格、视图、模式和修订号的不可变快照。待提交的网格更新如果基于旧修订号就会被拒绝。 |

## 状态恢复示例

把网格想成一张地图。默认视图里，一个可见的标记在 A 点。开启检查模式后，原先被遮蔽的区域显示出来，期间这个标记从 A 点移到了 B 点。返回基准视图时，原先遮蔽的区域再次隐藏，标记仍留在 B 点。

下图用左上角的数值从 `12` 变为 `42` 来表示位置变化。横杠表示该单元格在当前视图中被遮蔽。

```mermaid
flowchart LR
  baseline["基准视图<br/>12 · — · 31<br/>— · 16 · —"]
  inspection["开启检查模式<br/>12 · 28 · 31<br/>7 · 16 · 40"]
  updated["更新一个格子<br/>42 · 28 · 31<br/>7 · 16 · 40"]
  restored["返回基准视图<br/>42 · — · 31<br/>— · 16 · —"]
  baseline --> inspection --> updated --> restored
```

## 使用 API

```python
from fog_of_war_removal import Cell, Grid, Session, ViewMode

session = Session(Grid(((Cell(7, True), Cell(9, False)),)))
assert session.snapshot().view == ((7, None),)
assert session.set_mode(ViewMode.INSPECTION).view == ((7, 9),)
```

## 运行测试

需要 Python 3.10 或更高版本。测试使用 `unittest`，可以直接从源码目录运行。

在 Windows PowerShell 中，从项目根目录运行以下命令。

```powershell
$env:PYTHONPATH = (Resolve-Path src).Path
python -B -m unittest discover -s tests -v
```

在 POSIX Shell 中使用以下等效命令。

```sh
PYTHONPATH=src python -B -m unittest discover -s tests -v
```

如需把此库安装为 Python 包，在根目录运行 `python -m pip install .`。库没有运行时依赖，构建包时使用 setuptools。

[设计与回归用例](zh_cn/docs/design.md)说明了状态模型及故障复现方法。[维护技能](zh_cn/skills/)包含修改可见性策略、实体处理和状态恢复行为的工作流程。

## 安装维护 Skill

默认安装仓库根目录的[英文 Skill](skills/)。[中文译本](zh_cn/skills/)使用相同的 Skill 名称，每次安装请选择一套语言版本。

把仓库链接发给 AI 时，可以同时发这句提示。

> 从这个仓库根目录的 `skills/` 安装英文版 `visibility-grid`、`entity-lifecycle` 和 `state-recovery`，每个 Skill 只安装一份。
