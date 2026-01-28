# ANTI_PATTERNS（常见坑）

1) 越界修改非业务模块（baicai-admin/framework/system/generator 等）
2) Controller 写业务逻辑（应下沉 Service）
3) 忘记使用 AssertUtil 做空/非法校验
4) VO/DTO 字段缺少 @Schema(description)
5) 自定义 VO 返回未标注 @ApiResponses/@Schema
6) MyBatis XML 忘写 deleted 条件
7) 枚举展示字段未用 from() 组装
8) 列表缺少稳定排序（Oracle 下易出现分页不稳定）
9) 返回体绕开 AjaxResult（code/msg/data）
10) 漏写 sql/ 的 ddl/dml 或 comment
