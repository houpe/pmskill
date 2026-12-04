# ZTOCC 界面实现配方

规则在 [`../DESIGN.md`](../DESIGN.md)，这里给可直接落地的结构。先判断项目栈：

| 项目 | 用什么 |
|---|---|
| Vue + Element Plus | `el-table`、`el-pagination`、`el-icon`，不要再手写一套 |
| 手写 HTML/JS | 保留现有类名和数据逻辑，按本目录补结构 |
| uni-app 小程序 | 用 [`../mobile/DESIGN.mobile.md`](../mobile/DESIGN.mobile.md)，不看本目录的桌面尺寸 |

## 文件

| 文件 | 内容 |
|---|---|
| [table-pagination.md](table-pagination.md) | 表格、工具条、空态、分页 |
| [icons.md](icons.md) | 图标尺寸、填充式 SVG 用法 |
| [components.md](components.md) | 按钮、标签、弹窗、表单 |

## 底线

- 不要只覆盖颜色。用户要「换组件」时，必须动 DOM/模板或组件调用。
- 分页不是 CSS：要有总数、页码、每页条数、切页事件和空态。
- 图标不要用 emoji、「＋」「⋯」文字凑；统一用项目 iconfont 的填充式图标。
- 组件库只用本端这套（Element Plus / `el-table-v2` / uni-ui）；别的组件库和手写仿制都换成它。
- 改完必须打开真实浏览器，量表头、行高、分页、图标、弹窗和窄屏。
