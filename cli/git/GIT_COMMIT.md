# Git 提交规范

## 格式

```
<type>(<scope>): <subject>
```

## Type 类型

| Type | 说明 |
|------|------|
| feat | 新功能 |
| fix | Bug 修复 |
| docs | 文档更新 |
| refactor | 重构 |
| test | 测试相关 |
| chore | 构建/工具/依赖 |

## 示例

```
feat(用户): 新增登录功能
fix(订单): 修复金额计算错误
refactor(支付): 重构回调逻辑
```

## 可选：配置 commitlint

如需自动校验 commit 格式，安装 commitlint 并使用以下配置：

```javascript
// commitlint.config.js
module.exports = {
  extends: ['@commitlint/config-conventional'],
  rules: {
    'type-enum': [2, 'always', ['feat', 'fix', 'docs', 'refactor', 'test', 'chore']],
  },
};
```

```bash
npm install -D @commitlint/cli @commitlint/config-conventional
```
