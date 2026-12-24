# 真实HTML→PPTX转换工作流

## 适用范围
浏览器适合预排版，不是任意CSS到PowerPoint的无损编译器。已验证的路线是：先保存已有原生内容基底的可编辑对象、图片、表格、公式、链接、备注；将对象转成等大HTML表示；调整CSS后采集浏览器实际计算值；按幻灯片数字及 cNvPr ID 把位置、尺寸、字号、已选模板样式回写原生OOXML。锁定页仅在HTML中用原渲染图做视觉镜像，PPTX原生页原样保留。复杂图件保留原对象，不依赖猜测CSS。

## HTML约定
加载 `assets/academic-slide.css`（可复制为项目CSS并调整）。每个幻灯片一个 section，`data-slide` 为1起始的页序；每个顶层 object 的 data-id 对应实际基底的原生 shape ID，按层级顺序排列。请为文本的原始run保留独立 span.run；如果复杂公式、组合图形、原生图表不能准确表示，HTML使用其真实局部预览，转换时保留原对象并只在验证后调整位置。不要对同一组图片散射重复内容或改变顺序。典型HTML：

```html
<link rel="stylesheet" href="academic-slide.css">
<section class="slide" data-slide="3">
  <div class="obj text" data-id="6" style="--x:90px;--y:70px;--w:1650px;--h:96px">
    <p><span class="run" style="font-size:56px;font-weight:700">具体问题与关键结果</span></p>
  </div>
  <div class="obj image" data-id="10" style="--x:90px;--y:190px;--w:1000px;--h:620px">
    <img src="assets/verified-figure.png" alt="论文原图">
  </div>
</section>
```

浏览器渲染（使用已有可信的Playwright和Chromium，不盲目安装依赖）：

```sh
python scripts/render_html.py --html index.html --out html-preview --browser /path/to/chromium
python scripts/native_layout.py inspect base.pptx --out objects.json
```

读取 `html-preview/dom.json` 和 `objects.json`。精确关联原生顶层对象。不要根据HTML顺序猜测 shape ID。把确认需要变更的ID/坐标选入 edits.json：

```json
{"canvas":[1920,1080],"slides":{"3":{"6":{"xy":[90,70,1650,96]},"10":{"xy":[90,190,1000,620]}}}}
```

`python scripts/native_layout.py apply base.pptx edits.json out.pptx --locked 1 2`

该安全脚本只写回显式指定的对象几何，支持原生简单形状、图片和表格；拒绝改变图片显示比例，表格尺寸变化时等比更新网格列宽和行高。不反推任意网页、不自动实现新文本、不擅自改 group、AlternateContent公式、母版/跨页关系；按源XML分别处理复杂对象或用环境原生工具。

## 物理单位
从 ppt/presentation.xml 获取实际 EMU 画布 W/H；16:9示例 W=12192000, H=6858000，与 1920×1080 对应每像素6350 EMU。不假定所有PPT是这一尺寸。字形：示例 1920 宽渲染中，14pt字号约28px，需按实际画布/渲染字体核查，不能把HTML像素直接当作 PowerPoint pt。HTML中 `getBoundingClientRect` 相对页起点；若缩放或CSS transform，则需要明确反变换。不要因浏览器小数舍入反复写无意义的亚像素变动。

## 技术实现与来源
在真实一次24页模板化课程汇报中，逐页Chromium测量1192个对象，选择性更新几何和模板框样式；PPTX结果保留7张原生表、83个单元格、16幅原图、1个公式和20个链接。锁定前两页原生XML和渲染像素均保持不变。这个实践支持“HTML视觉设计+原生对象回写”，不证明任意HTML都可无损转换。匿名化目录仅附视觉资产，不包含该课程的作者信息或素材。

模板线型可以从实际模板确认后的原生形状复制 `p:spPr` 的 `a:ln`、fill、geom等需要的节点。不要复制未知关系ID、用户图片和备注。颜色若使用主题的 schemeClr，解析至源主题的真实RGB后再迁入；否则会改变颜色。尽量不迁入继承外影。表格、公式和文字超链接保留用户原对象。

完整PPTX用环境提供的PowerPoint/WPS或可靠渲染能力进行实际导入和导出；若有artifact-tool，可通过 `scripts/render_pptx.mjs final.pptx preview 1 2 3` 调用已安装的依赖环境；从实际导出图与HTML对照。缺失字体或不支持复杂对象时查日志、使用其他已授权渲染工具或标出局限，切勿伪造成功。 
