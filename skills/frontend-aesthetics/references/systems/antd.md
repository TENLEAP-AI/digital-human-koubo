# Ant Design 设计规范事实表

来源：GitHub `ant-design/ant-design` master 分支（package.json 版本 6.7.4，token 默认值与 v5 一致）。
标签：`[xxx]` = `docs/spec/xxx.zh-CN.md`；`[seed]` = `components/theme/themes/seed.ts`；`[alias]` = `components/theme/util/alias.ts`；`[gen*]` = `themes/shared/gen*.ts`；`[default/colors]`、`[dark/colors]` = `themes/{default,dark}/colors.ts`；`[colors-gen]` = `ant-design-colors/src/generate.ts`；`[grid-demo]` = `components/grid/demo/gutter.md`；`[Layout组件]` = `components/layout/index.zh-CN.md`。
「推算」= 按已读公式手算；「（未核实，凭记忆）」= 数值只在图片里或未在已读文件中出现。

## 1. 价值观与总纲 [values]
| 价值观 | 一句话 |
|---|---|
| 自然 | 注意力有限，视觉要素汲取自然规律以降低认知成本 |
| 确定性 | 「保持克制：能做，但想清楚了不做」，用尽可能少的元素表达；跨产品一致 |
| 意义感 | 目标明确、即时反馈；「如无必要，勿增实体」，专注任务而非界面 |
| 生长性 | 提升功能与价值的可发现性 |

## 2. 布局 [layout]
- 画板统一 1440；主流分辨率 1920 / 1440 / 1366，个别 1280（理由：减少沟通成本）。
- 左右布局：左侧导航固定，右侧工作区动态缩放。上下布局：先给两侧留白定最小值，留白到限值后才缩放中间主内容区。
- 网格基数 8（偶数思维、匹配主流显示设备）。24 栅格：Column 随窗口伸缩，Gutter 定值不变；区块「从 column 开始到 column 结束」。
- Gutter 推荐 `(16+8n)px`，响应式 `{xs:8, sm:16, md:24, lg:32}` [grid-demo]。
- 常用模度：一组 8 倍数的间距/尺寸数组，「是启发，而非限制」；具体数列只在图片里（未核实，凭记忆）。
- 导航 [Layout组件]：顶部导航一级 64px、二级 48px，范围 `48+8n`；侧边导航宽 `200+8n`。
- 断点 [alias]：xs 480、sm 576、md 768、lg 992、xl 1200、xxl 1600（master 另有 xxxl 1920）。

## 3. 四个视觉原则
| 原则 | 可执行规则 | 理由 |
|---|---|---|
| 亲密性 [proximity] | 纵向三档：8（小）/ 16（中）/ 24（大）；不够用时 `y = 8 + 8n` 或加分割线；横向用栅格，组件内部元素间距也应分档 | 越相关越靠近，成为一个视觉单元，结构一目了然 |
| 对齐 [alignment] | 标题与正文左对齐，只用一个视觉起点；表单标签冒号对齐（右对齐）；数值取相同有效位数并右对齐 | 连续律，引导视线；数值便于比较大小 |
| 对比 [contrast] | 「对比必须强烈，切不可畏畏缩缩」；主次：只突出一项，可强化重点也可弱化其他；需慎重决策时保持中立（「通过」「驳回」都用次按钮）；总分：排版/字体/大小拉层次；状态：颜色点、hover 变化 | 建立层次，快速识别关键信息 |
| 重复 [repetition] | 同类元素（线、线框、颜色、格式、空间关系）全局重复一致 | 降低学习成本，暗示关联 |

必填星号的位置规则：spec 文档未提及（未核实，凭记忆）。

## 4. 色彩
- 思路 [colors]：HSB 模型；12 个主色 × 10 级 = 120 色；主色取色板第 6 级；品牌色 `#1677ff`，仅用于关键行动点、操作状态、重要信息高亮、图形化。
- 态度 [colors]：「对于色彩的态度是克制的」，色彩只为信息传递、操作引导、交互反馈；插画与展示页可例外。功能色整套产品保持一致。
- 12 主色 [seed]：blue #1677FF、purple #722ED1、cyan #13C2C2、green #52C41A、magenta #EB2F96、red #F5222D、orange #FA8C16、yellow #FADB14、volcano #FA541C、geekblue #2F54EB、gold #FAAD14、lime #A0D911。
- blue 10 级 [colors]：#E6F4FF #BAE0FF #91CAFF #69B1FF #4096FF **#1677FF** #0958D9 #003EB3 #002C8C #001D66。
- 生成算法 [colors-gen]：HSV 下主色向上 5 级（每级饱和度 −0.16、明度 +0.05）、向下 4 级（饱和度 +0.05、明度 −0.15），每级色相偏转 2°（60–240° 的色相变浅时减、其余加）；最浅一级饱和度限制在 0.06–0.1。
- 功能色 [seed]：success #52c41a、warning #faad14、error #ff4d4f、info = primary #1677ff；link 未设时取 info [genColorMapToken]。
- 语义色取级 [genColorMapToken]：Bg 1 / BgHover 2 / Border 3 / BorderHover 4 / Hover 5 / 本色 6 / Active 7。
- 中性色 [default/colors]：以透明度叠加在 #000 上。

| token | 亮色 | 暗色 [dark/colors] | 用途 [alias] |
|---|---|---|---|
| colorText | 0.88 | 0.85 | 正文、标题 colorTextHeading |
| colorTextSecondary | 0.65 | 0.65 | 标签 colorTextLabel |
| colorTextTertiary | 0.45 | 0.45 | 描述、图标 |
| colorTextQuaternary | 0.25 | 0.25 | 占位符、禁用 |
| colorFill 四档 | 0.15 / 0.06 / 0.04 / 0.02 | 0.18 / 0.12 / 0.08 / 0.04 | 填充、hover 底 |

- 背景/边框（推算，亮色）：colorBgLayout #f5f5f5、colorBgContainer #ffffff、colorBorder #d9d9d9、colorBorderSecondary #f0f0f0；遮罩 `rgba(0,0,0,0.45)` [genColorMapToken]。
- 对比度 [font]：正文、标题与背景保持 7:1 以上（WCAG AAA）；中性色定义结合 WCAG 2.0 [colors]。
- 「文本 85%」是暗色主题与旧版数值，亮色当前为 0.88。中性色板 13 色的具体色值未在已读文件出现（未核实，凭记忆）。

## 5. 字体 [font] + [genFontSizes] [genFontMapToken]
- 字体栈 [seed]：`-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, 'Noto Sans', sans-serif` + emoji 字体；代码 `'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, Courier, monospace`。优先系统字体（易读、稳定）。
- 数字纵向对比时设 `font-variant-numeric: tabular-nums`。
- 主字号 14 / 行高 22（依据：显示器阅读距离 50cm）；行高 = 字号 + 8，即 `(fontSize+8)/fontSize`。
- 字阶（推算自公式，共 10 级）：

| 字号 | 12 | 14 | 16 | 20 | 24 | 30 | 38 | 46 | 56 | 68 |
|---|---|---|---|---|---|---|---|---|---|---|
| 行高 | 20 | 22 | 24 | 28 | 32 | 38 | 46 | 54 | 64 | 76 |
| token | SM | 基准 | LG / H5 | XL / H4 | H3 | H2 | H1 | – | – | – |

- 一个系统只用 3–5 种字号（展示页除外）；拉开差距时在字阶表中「跳跃」选择。
- 字重：regular 400、medium 500；英文加粗 semibold 600；`fontWeightStrong: 600` [alias]。
- 「少即是多」：不要靠大量字阶、颜色、字重来强调。

## 6. 尺寸、圆角、线条、动效 token
| 类别 | 值 | 来源 |
|---|---|---|
| sizeUnit / sizeStep | 4 / 4 | [seed] |
| size 系列 | XXS 4、XS 8、SM 12、默认(MS) 16、MD 20、LG 24、XL 32、XXL 48 | [genSizeMapToken] |
| padding* / margin* | 同名一一对应 size（padding 到 XL，margin 到 XXL） | [alias] |
| paddingContent 横 / 纵 | SM 16 / 8、默认 16 / 12、LG 24 / 16 | [alias] |
| controlHeight | 32；SM 24（×0.75）、LG 40（×1.25）、XS 16（×0.5） | [seed] [genControlHeight] |
| controlPaddingHorizontal | 12；SM 8；controlInteractiveSize 16 | [alias] |
| borderRadius | 6；XS 2、SM 4、LG 8、Outer 4 | [seed] [genRadius] |
| lineWidth | 1 solid；Bold 2；focus 描边 3；controlOutlineWidth 2 | [seed] [genCommonMapToken] [alias] |
| motionDuration | Fast 0.1s、Mid 0.2s、Slow 0.3s | [genCommonMapToken] |
| easing | EaseOut `cubic-bezier(0.215,0.61,0.355,1)`；EaseInOut `(0.645,0.045,0.355,1)`；EaseOutCirc `(0.08,0.82,0.17,1)`；EaseOutBack `(0.12,0.4,0.29,1.46)` | [seed] |

动效三原则 [motion]：自然、高效（出场更快，整块直接消失，不排队）、克制（不做多余修饰）。

## 7. 阴影 [shadow] + [alias]
- 层级：0 层贴地无阴影（输入框）；1 层操作触发的悬浮（卡片 hover）；2 层展开并跟随（下拉面板）；3 层与其他层无关联（对话框）。越高阴影越淡、越模糊、面积越大。
- 方向：向下 = 常规；向上 = 底部导航/工具栏；向左 = 右侧抽屉/固定列；向右 = 左侧导航/抽屉。
- v5 起只分两级，每个值叠三道阴影使边缘柔和：

| 用途 | token | 值 |
|---|---|---|
| 常驻页面（无边框卡片） | boxShadowTertiary | `0 1px 2px 0 rgba(0,0,0,.05), 0 1px 6px -1px rgba(0,0,0,.03), 0 2px 4px 0 rgba(0,0,0,.03)` |
| 弹出层（下拉、对话框） | boxShadow = boxShadowSecondary | `0 6px 16px 0 rgba(0,0,0,.08), 0 3px 6px -4px rgba(0,0,0,.12), 0 9px 28px 8px rgba(0,0,0,.05)` |
| 卡片 hover | boxShadowCard | `0 1px 2px -2px rgba(0,0,0,.16), 0 3px 6px 0 rgba(0,0,0,.12), 0 5px 12px 4px rgba(0,0,0,.09)` |

- 「何时用阴影 vs 描边」文档无明文，只有「0 层不定义阴影」。

## 8. 暗黑模式 [dark] + [dark/colors]
- 原则：内容舒适性（避免对比很强的色彩或内容，久看疲劳）；信息一致性（层级关系与浅色模式一致）。
- 色彩：12 套基础色板 + 透明度规则；暗色色板 = 亮色色板各级与背景 `#141414` 按比例混合 [colors-gen]。
- 背景（推算）：colorBgLayout #000000、colorBgContainer #141414、colorBgElevated #1f1f1f、colorBorder #424242、colorBorderSecondary #303030；文字为白色 0.85 / 0.65 / 0.45 / 0.25。
- 「不要纯黑」文档未写：页面底色默认就是 #000，容器才是 #141414，靠逐层提亮区分层级。

## 9. 按钮 [buttons]
- 一个按钮区最多一个主按钮；拿不准就用次按钮；操作无主次时全部用次按钮。
- 文字按钮用于表格操作列等大面积场景；纯图标按钮必须配 Tooltip；一个按钮不放两个图标。
- 危险按钮：主要意图是删除时用红色；系统不推荐删除时，把「取消」设为主按钮。
- 位置：按钮区跟随受控内容，放在浏览路径上；工具栏按钮区靠右；页脚按钮区只用于详情页「推进」类操作（通过/驳回）和需拆成多卡片的复杂表单。
- 顺序：推荐操作在阅读起点，折叠（更多）始终在最右；先问用户可能要做的，最后才是有风险的；返回含义的按钮放左。工具栏顺序：业务逻辑 → 视图控制 → 其他 → 溢出。
- 分组优先用间距，其次分割线；无需分组不要加短竖线。
- 文案必须用动词并描述结果（发布、登录）；否定操作强调后果（删除 / 取消）。
- 「对话框按钮在右下、表单按钮左对齐」只在图里，文字未写（未核实，凭记忆）。

## 10. 数据录入 / 展示 / 格式
- 录入 [data-entry]：标签默认在输入框左侧，文案长或英文环境可放上方，同系统统一；短提示放输入框下方，长说明用信息图标；Radio 2–5 项，超过 5 项用下拉；Switch 立即生效不配提交按钮。
- 展示 [data-display]：表格的时间、状态、操作列不换行；卡片一行不超过 4 个；轮播 3–5 个。
- 格式 [data-format]：

| 项 | 规则 |
|---|---|
| 数值 | 默认千分位 `123,220`；单位小写；百分比 `12.32%`；进度 `12/30` |
| 表格数值 | 金额、数量右对齐；单位放表头，单元格内不带单位 |
| 金额 | 货币符号 + 数字：`¥123.00` 或 `CNY1,123.00`；大数用「万」「亿」，「千」不能作单位 |
| 日期 | `yyyy-mm-dd`；范围 `2018-12-08 ～ 2019-12-07`（波浪号前后空格） |
| 时间 | 默认 24 小时制 `HH:mm:ss`；日期与时间用空格隔开 |
| 相对时间 | <1 分钟「刚刚」；<1 小时「N 分钟前」；<24 小时「N 小时前」；之后 `mm-dd HH:mm`；超一年 `yyyy-mm-dd HH:mm` |
| 空 / 加载 | 无数据用 `--`（[data-display] 写的是 `-`，两处不一致）；加载用骨架屏 |

## 11. 文案 [copywriting]
- 以用户为主语，写用户能做什么，而不是「我们」提供了什么。
- 精简，不重复已知事实；用用户熟悉的词；同一事物用同一个词，操作名与目标页标题一致。
- 重要信息放最前；报错说明原因和下一步，用「无法完成」而非「失败」，不责怪用户。
- 语气：用「你」不用「您」；同一句不混用「你」「我」；避免「不能」「请勿」「绝不」等命令或绝对用语。
- 用词：其他（非其它）、登录（非登陆）。
- 标点：标签、标题、按钮、输入框下提示、表格内句子不加句号；慎用感叹号；统计数据用阿拉伯数字；中文与数字、英文之间加空格（`2 个`）；省略号用半角 `…`。

## 12. 交互原则（各一句）
| 原则 | 要点 |
|---|---|
| 直截了当 [direct] | 「需要在哪里输出，就要允许在哪里输入」，优先页内编辑；表格切换编辑态时列宽不跳动 |
| 足不出户 [stay] | 能在本页解决就不跳转；别滥用 Modal 二次确认，直接执行并给「撤销」，不可撤销的才用 Popconfirm；悬停触发覆盖层延迟约 0.5 秒，移出立刻关闭 |
| 简化交互 [lightweight] | 费茨法则：重要操作实时可见，次要操作悬停才显示；可点击热区大于可视区域（整个单元格可点） |
| 提供邀请 [invitation] | 交互之前用悬停变化、空白引导提示「这里可以操作」 |
| 巧用过渡 [transition] | 新增/变更项高亮几秒后消失，解释刚刚发生了什么 |
| 即时反应 [reaction] | 操作之后立即反馈，输入量级越大反馈越重；实时预览防错（「解决错误最好的办法，就是不让错误发生」） |

反馈选型 [feedback]：操作超过 2 秒给加载反馈，时间长要可取消；Message 顶部居中、默认 3s 自动消失，重要失败改用对话框；校验文字紧跟字段且不自动消失；弹窗只用于非常重要且可操作的信息。

## 13. 典型页面
- 表单页 [research-form]：单列自上而下最高效；一个区域内禁用多列表单（短且相关的项可同行作弱分组）；内容多用标题分组，超过两屏用卡片分组且每卡有大标题；同类内容不用不同组件；占位符不写废话（「请输入姓名」）。设置项 <7 不分组、7–15 分组、>15 用页签。
- 列表页 [research-list] [data-list]：筛选区在最上（条件多且横向充裕时放侧栏）；格式一致、突出识别对象的关键信息；默认分页，不足一页不显示分页器；新建项置顶并短暂高亮；删除可撤销或二次确认；页级批量操作放页底。
- 工作台 [research-workbench]：模块总数 5–9 个；最常用内容放首屏，按使用频次布局；按角色给差异化视图。
- 数据页 [visualization-page]：最关键指标放顶部或左上；高度概括时用指标卡 + 数值而非图表。
- 详情页 [detail-page]：信息尽量平铺少折叠；一张卡片放一个主题。
- 空状态 [research-empty]：必须有提示，说明原因 + 给出建议操作。
- 结果页 [research-result]：是最重的反馈，慎用；标题「对象 + 动作 + 结果」；操作不超过 2 项；成功可 3–5 秒后自动跳转。
- 异常页 [research-exception]：配图 + 错误码 + 简明原因 + 建议操作；每页都要设计理想、部分、加载、错误、空五种状态。
- 导航 [navigation] [research-navigation]：侧边导航适合菜单多于 6 项、1–3 层；顶部导航 2–7 项、1–2 层；面包屑少于三级不展示；步骤条不超过 5 步。
