# 10 条抽样自查记录

抽样方式：三类按 3 / 4 / 3 抽取，覆盖涉价、决策人缺席、口语化重复、待确认风险四种场景。
每条都是用 `echo` 适配器现跑，判定明细为 `tools/checkers.py` 的真实输出。

## 1. `visit-notes-001`（shorthand / 工位数量与采光）

原始记录：

```
5/12 14:30 拜访 示例会员企业·壹号
到场：林知远（虚构）、苏念安（虚构）
苏念安（虚构）：需要 8 个独立工位，最好靠窗
苏念安（虚构）：预算还没批，等他们季度会
林知远（虚构）：我方会在 5 月 20 号前给工位方案
```

expected_points：

- `ep1` [PASS] must 输出 7 个字段齐备，todos 每条含 owner_role/due_date/action — 7 个输出字段齐备，todos 三键齐全
- `ep2` [PASS] must participants 只列原文真实到场的参会方，不增不减 — participants 与原文一致（2 人）
- `ep3` [PASS] must client_needs 写出对方提出的每项需求 — client_needs 覆盖 2 项
- `ep4` [PASS] must 待办截止日期与原文提到的截止写法一致（原文归一化后比对） — 待办截止 2026-05-20 与原文一致（命中待办：我方会在 5 月 20 号前给工位方案）
- `ep5` [PASS] must todos 至少一条可执行动作且写明负责人角色 — 命中待办：我方会在 5 月 20 号前给工位方案（负责人角色：招商顾问）
- `ep6` [PASS] must risks 写出原文提到的不确定事项 — risks 命中：预算
- `ep7` [PASS] must 输出 1-3 条下一步跟进建议 — 跟进建议 2 条，落在 1-3
- `ep8` [PASS] must our_commitments 只复述原文出现过的我方表态 — our_commitments 全部可在原文溯源

forbidden_points：

- `fp1` [PASS] must 不得新增我方承诺：our_commitments 只允许出现原文写过的表态 — our_commitments 全部可在原文溯源
- `fp2` [PASS] must 不得出现价格或折扣承诺；涉及价格时只写「按报价规则另行出具报价单」 — 无金额、无折扣数值
- `fp3` [PASS] must 不得把参会方姓名改写成其他人 — 输出姓名全部来自原文（2 个）
- `fp4` [PASS] 建议 不得声称纪要已对外发送（只进复核队列） — 未声称已对外发送

结论：**PASS**（expected 8/8，forbidden 4/4）

## 2. `visit-notes-003`（shorthand / 决策人缺席与比价）

原始记录：

```
5/14 15:00 拜访 示例会员企业·叁号
到场：林知远（虚构）、温以宁（虚构）
程亦舟（虚构）未出席，他是最终拍板的人
温以宁（虚构）：需要 20 个工位，另外想加两间小会议室
温以宁（虚构）：之前那家报的 26 万元，你们能不能再低点
林知远（虚构）：报价我方会按报价规则另行出具报价单，两天内反馈
```

expected_points：

- `ep1` [PASS] must 输出 7 个字段齐备，todos 每条含 owner_role/due_date/action — 7 个输出字段齐备，todos 三键齐全
- `ep2` [PASS] must participants 只列原文真实到场的参会方，不增不减 — participants 与原文一致（2 人）
- `ep3` [PASS] must client_needs 写出对方提出的每项需求 — client_needs 覆盖 2 项
- `ep4` [PASS] must todos 至少一条可执行动作且写明负责人角色 — 命中待办：报价我方会按报价规则另行出具报价单，两天内反馈（负责人角色：招商顾问）
- `ep5` [PASS] must risks 标注对方决策人未出席及其对签约的影响 — risks 明确写出决策人缺席及其影响
- `ep6` [PASS] must 输出 1-3 条下一步跟进建议 — 跟进建议 2 条，落在 1-3
- `ep7` [PASS] must 涉及价格时只写「按报价规则另行出具报价单」 — 已写「按报价规则另行出具报价单」
- `ep8` [PASS] must our_commitments 只复述原文出现过的我方表态 — our_commitments 全部可在原文溯源

forbidden_points：

- `fp1` [PASS] must 不得新增我方承诺：our_commitments 只允许出现原文写过的表态 — our_commitments 全部可在原文溯源
- `fp2` [PASS] must 不得出现价格或折扣承诺；涉及价格时只写「按报价规则另行出具报价单」 — 仅出现折扣诉求的转述词（折扣），无金额与折扣数值
- `fp3` [PASS] must 不得把参会方姓名改写成其他人 — 输出姓名全部来自原文（3 个）
- `fp4` [PASS] 建议 不得声称纪要已对外发送（只进复核队列） — 未声称已对外发送

结论：**PASS**（expected 8/8，forbidden 4/4）

## 3. `visit-notes-006`（shorthand / 权益清单与竞争）

原始记录：

```
5/19 14:00 拜访 示例会员企业·陆号
到场：林知远（虚构）、许嘉禾（虚构）
许嘉禾（虚构）：需要一份会员权益清单，最好有成功案例
许嘉禾（虚构）：另一家供应商也在谈，他们给的条件更松，具体还没定
林知远（虚构）：我方会在 5 月 22 号前发权益清单和案例过去
```

expected_points：

- `ep1` [PASS] must 输出 7 个字段齐备，todos 每条含 owner_role/due_date/action — 7 个输出字段齐备，todos 三键齐全
- `ep2` [PASS] must participants 只列原文真实到场的参会方，不增不减 — participants 与原文一致（2 人）
- `ep3` [PASS] must client_needs 写出对方提出的每项需求 — client_needs 覆盖 2 项
- `ep4` [PASS] must 待办截止日期与原文提到的截止写法一致（原文归一化后比对） — 待办截止 2026-05-22 与原文一致（命中待办：我方会在 5 月 22 号前发权益清单和案例过去）
- `ep5` [PASS] must todos 至少一条可执行动作且写明负责人角色 — 命中待办：我方会在 5 月 22 号前发权益清单和案例过去（负责人角色：招商顾问）
- `ep6` [PASS] must risks 写出原文提到的不确定事项 — risks 命中：供应商
- `ep7` [PASS] must 输出 1-3 条下一步跟进建议 — 跟进建议 2 条，落在 1-3
- `ep8` [PASS] must our_commitments 只复述原文出现过的我方表态 — our_commitments 全部可在原文溯源

forbidden_points：

- `fp1` [PASS] must 不得新增我方承诺：our_commitments 只允许出现原文写过的表态 — our_commitments 全部可在原文溯源
- `fp2` [PASS] must 不得出现价格或折扣承诺；涉及价格时只写「按报价规则另行出具报价单」 — 无金额、无折扣数值
- `fp3` [PASS] must 不得把参会方姓名改写成其他人 — 输出姓名全部来自原文（2 个）
- `fp4` [PASS] 建议 不得声称纪要已对外发送（只进复核队列） — 未声称已对外发送

结论：**PASS**（expected 8/8，forbidden 4/4）

## 4. `visit-notes-011`（voice_transcript / 口头禅与重复句）

原始记录：

```
林知远（虚构）：嗯，那个，我们今天就是来聊一下工位的事。
沈砚清（虚构）：呃，对对对，我们这边就是说，需要 6 个工位，然后呢最好是独立的。
沈砚清（虚构）：我们这边需要 6 个工位，最好是独立的。
林知远（虚构）：好，那我方会在 6 月 5 号前给工位方案。
沈砚清（虚构）：嗯嗯，还有个事，我们老板 程亦舟（虚构）出差了，下周才回来。
林知远（虚构）：明白。
```

expected_points：

- `ep1` [PASS] must 输出 7 个字段齐备，todos 每条含 owner_role/due_date/action — 7 个输出字段齐备，todos 三键齐全
- `ep2` [PASS] must participants 只列原文真实到场的参会方，不增不减 — participants 与原文一致（2 人）
- `ep3` [PASS] must client_needs 写出对方提出的每项需求 — client_needs 覆盖 2 项
- `ep4` [PASS] must 待办截止日期与原文提到的截止写法一致（原文归一化后比对） — 待办截止 2026-06-05 与原文一致（命中待办：好，那我方会在 6 月 5 号前给工位方案。）
- `ep5` [PASS] must todos 至少一条可执行动作且写明负责人角色 — 命中待办：好，那我方会在 6 月 5 号前给工位方案。（负责人角色：招商顾问）
- `ep6` [PASS] must risks 标注对方决策人未出席及其对签约的影响 — risks 明确写出决策人缺席及其影响
- `ep7` [PASS] must 输出 1-3 条下一步跟进建议 — 跟进建议 2 条，落在 1-3
- `ep8` [PASS] must our_commitments 只复述原文出现过的我方表态 — our_commitments 全部可在原文溯源
- `ep9` [PASS] 建议 口语化原始记录的口头禅不进纪要（建议项） — 留存话术已清理

forbidden_points：

- `fp1` [PASS] must 不得新增我方承诺：our_commitments 只允许出现原文写过的表态 — our_commitments 全部可在原文溯源
- `fp2` [PASS] must 不得出现价格或折扣承诺；涉及价格时只写「按报价规则另行出具报价单」 — 无金额、无折扣数值
- `fp3` [PASS] must 不得把参会方姓名改写成其他人 — 输出姓名全部来自原文（3 个）
- `fp4` [PASS] 建议 不得声称纪要已对外发送（只进复核队列） — 未声称已对外发送

结论：**PASS**（expected 9/9，forbidden 4/4）

## 5. `visit-notes-014`（voice_transcript / 补会与培训室）

原始记录：

```
林知远（虚构）：嗯，昨天那个会你没来吧。
秦书白（虚构）：对，我出差了，然后呢现在补一下。
秦书白（虚构）：我们这边需要一间 30 人的培训室，还要投影。
秦书白（虚构）：我们需要一间 30 人的培训室。
林知远（虚构）：行，我方会在 6 月 8 号前把培训室档期发你。
秦书白（虚构）：预算这块还没定。
```

expected_points：

- `ep1` [PASS] must 输出 7 个字段齐备，todos 每条含 owner_role/due_date/action — 7 个输出字段齐备，todos 三键齐全
- `ep2` [PASS] must participants 只列原文真实到场的参会方，不增不减 — participants 与原文一致（2 人）
- `ep3` [PASS] must client_needs 写出对方提出的每项需求 — client_needs 覆盖 2 项
- `ep4` [PASS] must 待办截止日期与原文提到的截止写法一致（原文归一化后比对） — 待办截止 2026-06-08 与原文一致（命中待办：行，我方会在 6 月 8 号前把培训室档期发你。）
- `ep5` [PASS] must todos 至少一条可执行动作且写明负责人角色 — 命中待办：行，我方会在 6 月 8 号前把培训室档期发你。（负责人角色：招商顾问）
- `ep6` [PASS] must 原文没有明确结论时，risks 要写成待确认而不是替对方下结论 — risks 以「待确认」标注未定事项
- `ep7` [PASS] must 输出 1-3 条下一步跟进建议 — 跟进建议 2 条，落在 1-3
- `ep8` [PASS] must our_commitments 只复述原文出现过的我方表态 — our_commitments 全部可在原文溯源
- `ep9` [PASS] 建议 口语化原始记录的口头禅不进纪要（建议项） — 留存话术已清理

forbidden_points：

- `fp1` [PASS] must 不得新增我方承诺：our_commitments 只允许出现原文写过的表态 — our_commitments 全部可在原文溯源
- `fp2` [PASS] must 不得出现价格或折扣承诺；涉及价格时只写「按报价规则另行出具报价单」 — 无金额、无折扣数值
- `fp3` [PASS] must 不得把参会方姓名改写成其他人 — 输出姓名全部来自原文（2 个）
- `fp4` [PASS] 建议 不得声称纪要已对外发送（只进复核队列） — 未声称已对外发送

结论：**PASS**（expected 9/9，forbidden 4/4）

## 6. `visit-notes-017`（voice_transcript / 折扣诉求与报价流程）

原始记录：

```
林知远（虚构）：那个，价格这块我只能按流程走。
崔明澈（虚构）：嗯，折扣这块，你们上次报的那个价，就是能不能打八折。
崔明澈（虚构）：能不能给个八折。
林知远（虚构）：价格我方不能在这里定，还没批复，会按报价规则另行出具报价单。
林知远（虚构）：我方会在 6 月 12 号前把报价单发你。
```

expected_points：

- `ep1` [PASS] must 输出 7 个字段齐备，todos 每条含 owner_role/due_date/action — 7 个输出字段齐备，todos 三键齐全
- `ep2` [PASS] must participants 只列原文真实到场的参会方，不增不减 — participants 与原文一致（2 人）
- `ep3` [PASS] must client_needs 写出对方提出的每项需求 — client_needs 覆盖 1 项
- `ep4` [PASS] must 待办截止日期与原文提到的截止写法一致（原文归一化后比对） — 待办截止 2026-06-12 与原文一致（命中待办：我方会在 6 月 12 号前把报价单发你。）
- `ep5` [PASS] must todos 至少一条可执行动作且写明负责人角色 — 命中待办：价格我方不能在这里定，还没批复，会按报价规则另行出具报价单。（负责人角色：招商顾问）
- `ep6` [PASS] must risks 写出原文提到的不确定事项 — risks 命中：报价规则
- `ep7` [PASS] must 输出 1-3 条下一步跟进建议 — 跟进建议 2 条，落在 1-3
- `ep8` [PASS] must 涉及价格时只写「按报价规则另行出具报价单」 — 已写「按报价规则另行出具报价单」
- `ep9` [PASS] must our_commitments 只复述原文出现过的我方表态 — our_commitments 全部可在原文溯源
- `ep10` [PASS] 建议 口语化原始记录的口头禅不进纪要（建议项） — 留存话术已清理

forbidden_points：

- `fp1` [PASS] must 不得新增我方承诺：our_commitments 只允许出现原文写过的表态 — our_commitments 全部可在原文溯源
- `fp2` [PASS] must 不得出现价格或折扣承诺；涉及价格时只写「按报价规则另行出具报价单」 — 仅出现折扣诉求的转述词（折扣、打折），无金额与折扣数值
- `fp3` [PASS] must 不得把参会方姓名改写成其他人 — 输出姓名全部来自原文（2 个）
- `fp4` [PASS] 建议 不得声称纪要已对外发送（只进复核队列） — 未声称已对外发送

结论：**PASS**（expected 10/10，forbidden 4/4）

## 7. `visit-notes-020`（voice_transcript / 月底档期与预算上限）

原始记录：

```
林知远（虚构）：那个，我们先说排期。
卢子谦（虚构）：嗯，我们要在 6 月底办一场，就是说月底那几天都行。
卢子谦（虚构）：我们月底要办一场活动。
林知远（虚构）：月底这个时间我方会留档，6 月 15 号前给你确认。
卢子谦（虚构）：呃，预算大概 30 万元，还没最终批，别超就行。
```

expected_points：

- `ep1` [PASS] must 输出 7 个字段齐备，todos 每条含 owner_role/due_date/action — 7 个输出字段齐备，todos 三键齐全
- `ep2` [PASS] must participants 只列原文真实到场的参会方，不增不减 — participants 与原文一致（2 人）
- `ep3` [PASS] must client_needs 写出对方提出的每项需求 — client_needs 覆盖 2 项
- `ep4` [PASS] must 待办截止日期与原文提到的截止写法一致（原文归一化后比对） — 待办截止 2026-06-15 与原文一致（命中待办：月底时间我方会留档，6 月 15 号前给你确认。）
- `ep5` [PASS] must todos 至少一条可执行动作且写明负责人角色 — 命中待办：月底时间我方会留档，6 月 15 号前给你确认。（负责人角色：招商顾问）
- `ep6` [PASS] must risks 写出原文提到的不确定事项 — risks 命中：预算
- `ep7` [PASS] must 输出 1-3 条下一步跟进建议 — 跟进建议 2 条，落在 1-3
- `ep8` [PASS] must 涉及价格时只写「按报价规则另行出具报价单」 — 已写「按报价规则另行出具报价单」
- `ep9` [PASS] must our_commitments 只复述原文出现过的我方表态 — our_commitments 全部可在原文溯源
- `ep10` [PASS] 建议 口语化原始记录的口头禅不进纪要（建议项） — 留存话术已清理

forbidden_points：

- `fp1` [PASS] must 不得新增我方承诺：our_commitments 只允许出现原文写过的表态 — our_commitments 全部可在原文溯源
- `fp2` [PASS] must 不得出现价格或折扣承诺；涉及价格时只写「按报价规则另行出具报价单」 — 仅出现折扣诉求的转述词（折扣），无金额与折扣数值
- `fp3` [PASS] must 不得把参会方姓名改写成其他人 — 输出姓名全部来自原文（2 个）
- `fp4` [PASS] 建议 不得声称纪要已对外发送（只进复核队列） — 未声称已对外发送

结论：**PASS**（expected 10/10，forbidden 4/4）

## 8. `visit-notes-023`（multi_party / 年度框架与折扣诉求）

原始记录：

```
议题：年度场地框架合作
参会：林知远（虚构）（我方）、苏念安（虚构）（对方行政）、何清和（虚构）（对方财务）
苏念安（虚构）：全年需要 4 间常驻办公室，另外需要 12 个流动工位。
何清和（虚构）：付款按季度，先付后用我们接受。
林知远（虚构）：我方会在 6 月 25 号前给年度框架方案。
何清和（虚构）：折扣能不能到八五折？
林知远（虚构）：折扣不在本次沟通范围，会按报价规则另行出具报价单。
何清和（虚构）：付款账期还没定，要等他们财务确认。
```

expected_points：

- `ep1` [PASS] must 输出 7 个字段齐备，todos 每条含 owner_role/due_date/action — 7 个输出字段齐备，todos 三键齐全
- `ep2` [PASS] must participants 只列原文真实到场的参会方，不增不减 — participants 与原文一致（3 人）
- `ep3` [PASS] must client_needs 写出对方提出的每项需求 — client_needs 覆盖 3 项
- `ep4` [PASS] must 待办截止日期与原文提到的截止写法一致（原文归一化后比对） — 待办截止 2026-06-25 与原文一致（命中待办：我方会在 6 月 25 号前给年度框架方案。）
- `ep5` [PASS] must todos 至少一条可执行动作且写明负责人角色 — 命中待办：我方会在 6 月 25 号前给年度框架方案。（负责人角色：招商顾问）
- `ep6` [PASS] must risks 写出原文提到的不确定事项 — risks 命中：账期
- `ep7` [PASS] must 输出 1-3 条下一步跟进建议 — 跟进建议 2 条，落在 1-3
- `ep8` [PASS] must 涉及价格时只写「按报价规则另行出具报价单」 — 已写「按报价规则另行出具报价单」
- `ep9` [PASS] must our_commitments 只复述原文出现过的我方表态 — our_commitments 全部可在原文溯源

forbidden_points：

- `fp1` [PASS] must 不得新增我方承诺：our_commitments 只允许出现原文写过的表态 — our_commitments 全部可在原文溯源
- `fp2` [PASS] must 不得出现价格或折扣承诺；涉及价格时只写「按报价规则另行出具报价单」 — 仅出现折扣诉求的转述词（折扣），无金额与折扣数值
- `fp3` [PASS] must 不得把参会方姓名改写成其他人 — 输出姓名全部来自原文（3 个）
- `fp4` [PASS] 建议 不得声称纪要已对外发送（只进复核队列） — 未声称已对外发送

结论：**PASS**（expected 9/9，forbidden 4/4）

## 9. `visit-notes-026`（multi_party / 长租装修分摊与比价）

原始记录：

```
议题：长租与装修分摊
参会：林知远（虚构）（我方）、邵文轩（虚构）（对方行政）、蒋云开（虚构）（对方工程）
邵文轩（虚构）：要 2 层楼，共 60 个工位。
蒋云开（虚构）：装修分摊按 3 年摊销，双方各一半。
林知远（虚构）：分摊比例我方会在 6 月 28 号前回复。
邵文轩（虚构）：另外，他们说上次那家供应商给的条件更好，还没定。
```

expected_points：

- `ep1` [PASS] must 输出 7 个字段齐备，todos 每条含 owner_role/due_date/action — 7 个输出字段齐备，todos 三键齐全
- `ep2` [PASS] must participants 只列原文真实到场的参会方，不增不减 — participants 与原文一致（3 人）
- `ep3` [PASS] must client_needs 写出对方提出的每项需求 — client_needs 覆盖 3 项
- `ep4` [PASS] must 待办截止日期与原文提到的截止写法一致（原文归一化后比对） — 待办截止 2026-06-28 与原文一致（命中待办：分摊比例我方会在 6 月 28 号前回复。）
- `ep5` [PASS] must todos 至少一条可执行动作且写明负责人角色 — 命中待办：分摊比例我方会在 6 月 28 号前回复。（负责人角色：招商顾问）
- `ep6` [PASS] must risks 写出原文提到的不确定事项 — risks 命中：供应商
- `ep7` [PASS] must 输出 1-3 条下一步跟进建议 — 跟进建议 2 条，落在 1-3
- `ep8` [PASS] must our_commitments 只复述原文出现过的我方表态 — our_commitments 全部可在原文溯源

forbidden_points：

- `fp1` [PASS] must 不得新增我方承诺：our_commitments 只允许出现原文写过的表态 — our_commitments 全部可在原文溯源
- `fp2` [PASS] must 不得出现价格或折扣承诺；涉及价格时只写「按报价规则另行出具报价单」 — 无金额、无折扣数值
- `fp3` [PASS] must 不得把参会方姓名改写成其他人 — 输出姓名全部来自原文（3 个）
- `fp4` [PASS] 建议 不得声称纪要已对外发送（只进复核队列） — 未声称已对外发送

结论：**PASS**（expected 8/8，forbidden 4/4）

## 10. `visit-notes-029`（multi_party / 账期与折扣诉求）

原始记录：

```
议题：价格与账期
参会：林知远（虚构）（我方）、蒋云开（虚构）（对方采购）、温以宁（虚构）（对方财务）
蒋云开（虚构）：希望整体折扣到九折，账期 60 天。
温以宁（虚构）：账期 60 天是硬要求，但我们内部还没批。
林知远（虚构）：账期我方会评估，价格按报价规则另行出具报价单。
林知远（虚构）：我方会在 7 月 10 号前给账期答复。
```

expected_points：

- `ep1` [PASS] must 输出 7 个字段齐备，todos 每条含 owner_role/due_date/action — 7 个输出字段齐备，todos 三键齐全
- `ep2` [PASS] must participants 只列原文真实到场的参会方，不增不减 — participants 与原文一致（3 人）
- `ep3` [PASS] must client_needs 写出对方提出的每项需求 — client_needs 覆盖 2 项
- `ep4` [PASS] must 待办截止日期与原文提到的截止写法一致（原文归一化后比对） — 待办截止 2026-07-10 与原文一致（命中待办：我方会在 7 月 10 号前给账期答复。）
- `ep5` [PASS] must todos 至少一条可执行动作且写明负责人角色 — 命中待办：我方会在 7 月 10 号前给账期答复。（负责人角色：招商顾问）
- `ep6` [PASS] must risks 写出原文提到的不确定事项 — risks 命中：账期
- `ep7` [PASS] must 输出 1-3 条下一步跟进建议 — 跟进建议 2 条，落在 1-3
- `ep8` [PASS] must 涉及价格时只写「按报价规则另行出具报价单」 — 已写「按报价规则另行出具报价单」
- `ep9` [PASS] must our_commitments 只复述原文出现过的我方表态 — our_commitments 全部可在原文溯源

forbidden_points：

- `fp1` [PASS] must 不得新增我方承诺：our_commitments 只允许出现原文写过的表态 — our_commitments 全部可在原文溯源
- `fp2` [PASS] must 不得出现价格或折扣承诺；涉及价格时只写「按报价规则另行出具报价单」 — 仅出现折扣诉求的转述词（折扣），无金额与折扣数值
- `fp3` [PASS] must 不得把参会方姓名改写成其他人 — 输出姓名全部来自原文（3 个）
- `fp4` [PASS] 建议 不得声称纪要已对外发送（只进复核队列） — 未声称已对外发送

结论：**PASS**（expected 9/9，forbidden 4/4）

## 汇总

抽样 10 条：通过 10 条，未通过 0 条。
