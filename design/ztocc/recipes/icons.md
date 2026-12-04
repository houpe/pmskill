# 图标

## 规则

- 图标是项目 iconfont 导出的填充式 SVG：`viewBox="0 0 1024 1024"`、单 `<path>`、`fill="currentColor"`，不加 stroke。优先复用项目已有图标库；Element Plus 的 `el-icon` 同属填充式，可以直接用。
- 尺寸只有 12 / 13 / 14 / 18 四档；图标与文字间距 4–8px。
- 不要混入 Lucide / Feather 这类 24 网格描边图标，视觉重量差一档。
- 不要用 emoji、「＋」「⋯」「▾」文字冒充图标；箭头和更多操作也用图标。
- 图标按钮至少 32×32，点击区不能小于图标本身。

## 内联 SVG

```html
<button class="zt-icon-btn" type="button" aria-label="更多操作">
  <svg class="zt-icon" viewBox="0 0 1024 1024" aria-hidden="true">
    <path fill="currentColor" d="M256 432a80 80 0 1 0 0 160 80 80 0 0 0 0-160zM512 432a80 80 0 1 0 0 160 80 80 0 0 0 0-160zM768 432a80 80 0 1 0 0 160 80 80 0 0 0 0-160z"/>
  </svg>
</button>
```

```css
.zt-icon {
  width: 14px;
  height: 14px;
  fill: currentColor;
}
.zt-icon-btn {
  width: 32px;
  height: 32px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}
```

## Element Plus

```html
<el-button :icon="MoreFilled" circle aria-label="更多操作" />
<el-icon :size="14"><Search /></el-icon>
```

## 常用图标

| 场景 | 图标 |
|---|---|
| 更多 | 三个圆点 |
| 新增 | 加号 |
| 搜索 | 放大镜 |
| 上一页 / 下一页 | 左 / 右箭头 |
| 展开 | 下箭头 |
| 刷新 | 环形箭头 |
| 导出 | 向下箭头 + 托盘 |
| 警告 | 三角感叹号 |

## 检查

- [ ] 页面里没有 emoji 或文字符号当图标
- [ ] 图标都是填充式（1024 网格、无 stroke），尺寸在 12 / 13 / 14 / 18 内
- [ ] 图标按钮有 `aria-label`
- [ ] 图标颜色用 `currentColor`，能跟随状态
- [ ] 没有引入 Lucide / Feather 这类描边图标
