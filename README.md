# Academic PPT HTML Refine（学术PPT制作与逐页精修）

面向高校课程汇报、科研汇报、论文答辩与工程技术演示。以真实证据、优秀模板继承、可编辑性和逐页渲染验收为主线。

## 功能

- 学术蓝白匿名模板：8种可编辑布局，包含封面、目录、图文组合、对照图、技术流程、三线表、关键数据和参考文献。
- 等大 HTML/CSS 视觉设计：本地浏览器逐页渲染，记录原生对象对应的 DOM 布局。
- 安全原生对象回写：指定页及对象几何，保护不修改的页、原始照片、表格、备注与链接。
- 逐页精修规范：模板框型、虚实线、对齐、科学图件、重点标红、减少重复卡片与多余阴影。
- PDF 预览：已渲染变更页的高分辨率更新，核验未修改页及外部超链接。

## 目录

| 路径 | 用途 |
| --- | --- |
| `SKILL.md` | 代理工作规范与入口 |
| `agents/` | Skill界面描述 |
| `assets/` | 匿名模板、CSS、样式和配色 |
| `references/` | HTML到原生对象工作流、精修验收 |
| `scripts/` | 几何回写、实际渲染、模板生成和PDF预览检查 |

## 快速使用

对于支持 Skills 的代理，使用 `academic-ppt-html-refine`，提供内容底稿、参考模板和修改范围。对于常规本地工作，可直接使用 `assets/academic-blue-white.pptx` 作为通用起点；阅读 [SKILL.md](SKILL.md) 和 [转换说明](references/html-native.md)。

示例（已经安装对应依赖的环境）：

```sh
python scripts/native_layout.py inspect input.pptx --out objects.json
python scripts/native_layout.py apply input.pptx edits.json refined.pptx --locked 1 2
python scripts/native_layout.py verify input.pptx refined.pptx --allowed-slides 3 --locked 1 2
```

需要 Python 及 lxml；HTML 渲染另需 Playwright 与可用 Chromium；生成模板使用 python-pptx，PDF 预览使用 PyMuPDF。PPTX 渲染脚本依赖环境已支持的 @oai/artifact-tool。各脚本的功能边界见参考文档。任意 HTML 不能保证无损转换为 PowerPoint；本工作流将布局回写到现有原生对象，并保留其关系与媒体。

## 隐私与验证

提供的模板为重新构造的通用匿名版式，不包含原始案例的个人姓名、照片、科研原件、未发表数据或凭据。8页模板、原生几何回写、ZIP与PDF增量核验已经实测；HTML渲染依赖实际可用的Chromium环境。请遵守素材来源和使用许可，不将待核验的示意图或模拟结果写成实测结果。
