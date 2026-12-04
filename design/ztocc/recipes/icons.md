# 图标

## 规则

- 优先复用项目已有图标库或 Element Plus 的 `el-icon`；没有才自己补。
- 统一 24×24、线性、`stroke-width: 1.8`、`stroke="currentColor"`、`fill="none"`。
- 尺寸只用 16 / 20 / 24；图标与文字间距 4–8px。
- 不要用 emoji、「＋」「⋯」「▾」文字冒充图标；箭头和更多操作也用图标。
- 图标按钮至少 32×32，点击区不能小于图标本身。

## 内联 SVG

```html
<button class="zt-icon-btn" type="button" aria-label="更多操作">
  <svg class="zt-icon" viewBox="0 0 24 24" aria-hidden="true">
    <circle cx="5" cy="12" r="1.8" fill="currentColor"/>
    <circle cx="12" cy="12" r="1.8" fill="currentColor"/>
    <circle cx="19" cy="12" r="1.8" fill="currentColor"/>
  </svg>
</button>
```

```css
.zt-icon {
  width: 24px;
  height: 24px;
  stroke: currentColor;
  stroke-width: 1.8;
  stroke-linecap: round;
  stroke-linejoin: round;
  fill: none;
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
<el-icon :size="20"><Search /></el-icon>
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
- [ ] 同一套图标的线宽、圆角、尺寸一致
- [ ] 图标按钮有 `aria-label`
- [ ] 图标颜色用 `currentColor`，能跟随状态
