# 表格与分页

## 结构

```html
<section class="zt-table-card">
  <div class="zt-table-toolbar">
    <div class="zt-table-filters"><!-- 筛选、搜索 --></div>
    <div class="zt-table-actions"><!-- 新建、导出 --></div>
  </div>

  <div class="zt-table-wrap">
    <table class="zt-table">
      <thead>
        <tr>
          <th>任务</th>
          <th>仓库</th>
          <th>状态</th>
          <th>操作</th>
        </tr>
      </thead>
      <tbody id="zt-table-body"></tbody>
    </table>
    <div class="zt-table-empty" hidden>暂无数据</div>
  </div>

  <div class="zt-pagination">
    <span class="zt-pagination-total">共 128 条</span>
    <button class="zt-page-btn" data-page="prev" aria-label="上一页">‹</button>
    <button class="zt-page-btn on" data-page="1">1</button>
    <button class="zt-page-btn" data-page="2">2</button>
    <button class="zt-page-btn" data-page="next" aria-label="下一页">›</button>
    <select class="zt-page-size" aria-label="每页条数">
      <option value="10">10 条/页</option>
      <option value="20" selected>20 条/页</option>
      <option value="50">50 条/页</option>
    </select>
  </div>
</section>
```

## 手写 JS 分页状态

```js
var pager = { page: 1, size: 20, total: 0, rows: [] };

function pageRows() {
  var start = (pager.page - 1) * pager.size;
  return pager.rows.slice(start, start + pager.size);
}

function renderPager() {
  var pages = Math.max(1, Math.ceil(pager.total / pager.size));
  if (pager.page > pages) pager.page = pages;
  // 只重渲染表格和分页，不整页刷新
  renderTable(pageRows());
  renderPagerButtons(pages);
}
```

切页、切每页条数、筛选条件变化都走同一个 `renderPager()`；筛选变化时把 `pager.page` 重置为 1。

## Element Plus

```html
<el-table :data="pageRows" border>
  <el-table-column prop="title" label="任务" />
  <el-table-column prop="store" label="仓库" />
  <el-table-column prop="status" label="状态" />
</el-table>

<el-pagination
  v-model:current-page="page"
  v-model:page-size="size"
  :total="total"
  :page-sizes="[10, 20, 50]"
  layout="total, sizes, prev, pager, next"
/>
```

## 规格

| 项 | 值 |
|---|---|
| 表头 | `#FAFAFA`、14px、600 |
| 行高 | 约 40px |
| 行线 | `#EBEEF5` |
| hover | `#F3F9FE` |
| 当前页 | 品牌青 `#00BEBE` |
| 禁用 | `#C0C4CC` |
| 空态 | 「暂无数据」，`#606266` |

## 检查

- [ ] 有总数、页码、每页条数
- [ ] 切页只重渲染表格，不整页刷新
- [ ] 筛选变化后回到第 1 页
- [ ] 空数据时表头仍在，显示空态
- [ ] 分页按钮有 `aria-label`，键盘可操作
