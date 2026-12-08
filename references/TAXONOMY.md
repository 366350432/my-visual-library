# 融合分类 V2（小林审美 × awesome 场景）

这套分类**独立于** BS/FG/PP/YM 四库。四库是工作时的调用层；这套是"找参考、找灵感"的检索层。

## 分类怎么来的

- 取自小林（`yang0/handraw-style`）：9 个视觉风格族 FA～FI，5 个版式族 SC/IG/SB/IP/EC。
- 取自 awesome（EvoLinkAI 7 类 + buluslan 39 场景）：电商主图、广告创意、社媒、角色/IP、信息图/对比、海报、人像。
- 融合方式：以**视觉风格族**为骨架，把相近的**任务场景**并入同一类，形成 9 个既能按画风找、也能按用途找的类目。

## 9 个融合类目

| 码 | 类目 | 来自小林 | 来自 awesome |
| :--- | :--- | :--- | :--- |
| A | 社论幽默与讽刺 | FA 国际社论幽默 | ad-creative 中的讽刺/观点广告 |
| B | 绘本叙事与故事 | FB 经典绘本叙事 | comic storyboard、叙事分镜 |
| C | 平面海报与传播 | FC 现代平面艺术 | poster、ad-creative、social-media |
| D | 动漫角色与 IP | FD 日本当代插画、FG 动漫赛璐璐 | character、IP 角色、品牌吉祥物 |
| E | 国潮文化与传统 | FE 新国风与传统工艺 | 节庆海报、文化类广告 |
| F | 手工材质与立体 | FF 黏土毛毡纸雕、FH 综合媒介 | 材质特写、包装与手作质感 |
| G | 写实商业摄影 | FI 写实摄影、EC 电商图 | e-commerce、hero-image、portrait |
| H | 信息图与版式 | IG 信息图、SC 社媒卡 | ui、comparison、infographic |
| I | 色彩基调与配色 | COLORS 36 色 | 平台色调、品牌色应用 |

## 编号与字段

检索层目录 `GALLERY.md` / `catalog/entries.csv` 中，每条记录包含：

- `id`：新编号 `V-001` 起，稳定序号。
- `fused_category`：融合类目码 A～I。
- `style_family`：小林风格族（FA～FI），没有则为空。
- `layout_family`：小林版式族（SC/IG/SB/IP/EC），没有则为空。
- `scenario_family`：awesome 场景族，没有则为空。
- `origin`：来自哪份上游文件，原编号写进 `original_id`。

这样一套分类同时保留了两种检索入口：按类目 A～I 浏览，或按风格族/场景族交叉筛选。

## 与四库的关系

四库（BS/FG/PP/YM）是**调用层**：出图、垫图、套模板时用，数据在 `catalog/{layouts,styles,colors,templates}.csv`。
融合分类（A～I）是**检索层**：找参考、找灵感、决定用哪个风格编号时用，数据在 `catalog/entries.csv`。

两者不互相改写。四库的 `category` 仍保留小林原分类码与 awesome 场景分类，融合分类只是另加一层视图。
两套模式都写在 `SKILL.md` 里：模式 A 做专业反推，模式 B+C 做一站式策划并调用四库。
