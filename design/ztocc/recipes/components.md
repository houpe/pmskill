# 按钮、标签、弹窗、表单

## 按钮

| 类型 | 高度 | 圆角 | 用途 |
|---|---:|---:|---|
| 主按钮 | 32px | 4px | 提交、确认、主操作 |
| 次按钮 | 32px | 4px | 取消、返回、次要操作 |
| 图标按钮 | 32×32 | 4px | 工具条、行内操作 |
| 行内链接 | 32px 行高 | 0 | 表格内查看、编辑 |

- 主按钮：品牌青底、白字；hover 变浅 `#4ED5CC`，按下回 `#00BEBE`。
- 次按钮：白底、1px `#DCDFE6` 描边。
- 表格内操作只用品牌青链接，无下划线，不用浏览器默认蓝。

## 标签

- 圆角 4px，内距 `2px 8px`，字号 12–14px。
- 状态色只表达状态；不要用品牌青表达「成功/失败」。
- 标签文字不加标点，长度 2–6 字。

## 弹窗

```html
<div class="zt-modal-mask">
  <div class="zt-modal" role="dialog" aria-modal="true" aria-labelledby="zt-modal-title">
    <div class="zt-modal-title" id="zt-modal-title">新建任务</div>
    <div class="zt-modal-body"><!-- 表单 --></div>
    <div class="zt-modal-footer">
      <button class="zt-btn">取消</button>
      <button class="zt-btn zt-btn-primary">确定</button>
    </div>
  </div>
</div>
```

- 圆角 8px、双层阴影、遮罩 `rgba(0,0,0,.5)`、标题 18px/700。
- 打开后焦点进入弹窗，Esc 关闭，关闭后焦点回到触发按钮。
- 业务弹窗宽度按内容定，不要默认套 420px 的会话过期弹窗。

## 表单

- 输入高 32px、圆角 4px，描线用 `box-shadow: inset 0 0 0 1px #DCDFE6`，聚焦换品牌青。
- 标签与控件左对齐；必填项有明确标记；错误提示在控件下方，不用 toast 代替。
- 下拉、日期、多选沿用项目已有组件，不另造一套。

## 检查

- [ ] 主按钮 hover 是变浅，不是加深
- [ ] 表格内链接没有下划线、没有默认蓝
- [ ] 弹窗有 `role="dialog"`、`aria-modal`、标题关联
- [ ] Esc 能关闭，关闭后焦点回到触发元素
- [ ] 输入框错误提示在控件旁，不只靠颜色
