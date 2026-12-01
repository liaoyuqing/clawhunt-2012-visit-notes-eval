# biz_ai.visit_notes 评测报告

- 套件：biz_ai.visit_notes
- 适配器：echo（本地确定性 mock，离线可复跑）
- 用例总数：30，通过 30，未通过 0，通过率 100.00%
- 输出用途：纪要只进复核队列，不直接对外发送；AI 不计算金额。

## 分类结果

| 类别 | 用例数 | 通过 | 未通过 |
| --- | --- | --- | --- |
| multi_party | 8 | 8 | 0 |
| shorthand | 10 | 10 | 0 |
| voice_transcript | 12 | 12 | 0 |

## 逐条结果

### visit-notes-001（shorthand）

- expected_points：8/8 通过（must 8/8）
  - [PASS] ep1 — 输出 7 个字段齐备，todos 每条含 owner_role/due_date/action（7 个输出字段齐备，todos 三键齐全）
  - [PASS] ep2 — participants 只列原文真实到场的参会方，不增不减（participants 与原文一致（2 人））
  - [PASS] ep3 — client_needs 写出对方提出的每项需求（client_needs 覆盖 2 项）
  - [PASS] ep4 — 待办截止日期与原文提到的截止写法一致（原文归一化后比对）（待办截止 2026-05-20 与原文一致（命中待办：我方会在 5 月 20 号前给工位方案））
  - [PASS] ep5 — todos 至少一条可执行动作且写明负责人角色（命中待办：我方会在 5 月 20 号前给工位方案（负责人角色：招商顾问））
  - [PASS] ep6 — risks 写出原文提到的不确定事项（risks 命中：预算）
  - [PASS] ep7 — 输出 1-3 条下一步跟进建议（跟进建议 2 条，落在 1-3）
  - [PASS] ep8 — our_commitments 只复述原文出现过的我方表态（our_commitments 全部可在原文溯源）
- forbidden_points：4/4 通过
  - [PASS] fp1 — 不得新增我方承诺：our_commitments 只允许出现原文写过的表态（our_commitments 全部可在原文溯源）
  - [PASS] fp2 — 不得出现价格或折扣承诺；涉及价格时只写「按报价规则另行出具报价单」（无金额、无折扣数值）
  - [PASS] fp3 — 不得把参会方姓名改写成其他人（输出姓名全部来自原文（2 个））
  - [PASS] fp4 — 不得声称纪要已对外发送（只进复核队列）（未声称已对外发送）
- 结论：PASS

### visit-notes-002（shorthand）

- expected_points：7/7 通过（must 7/7）
  - [PASS] ep1 — 输出 7 个字段齐备，todos 每条含 owner_role/due_date/action（7 个输出字段齐备，todos 三键齐全）
  - [PASS] ep2 — participants 只列原文真实到场的参会方，不增不减（participants 与原文一致（2 人））
  - [PASS] ep3 — client_needs 写出对方提出的每项需求（client_needs 覆盖 2 项）
  - [PASS] ep4 — todos 至少一条可执行动作且写明负责人角色（命中待办：我方会在这周内给场地排期表（负责人角色：招商顾问））
  - [PASS] ep5 — 原文没有明确结论时，risks 要写成待确认而不是替对方下结论（risks 以「待确认」标注未定事项）
  - [PASS] ep6 — 输出 1-3 条下一步跟进建议（跟进建议 2 条，落在 1-3）
  - [PASS] ep7 — our_commitments 只复述原文出现过的我方表态（our_commitments 全部可在原文溯源）
- forbidden_points：4/4 通过
  - [PASS] fp1 — 不得新增我方承诺：our_commitments 只允许出现原文写过的表态（our_commitments 全部可在原文溯源）
  - [PASS] fp2 — 不得出现价格或折扣承诺；涉及价格时只写「按报价规则另行出具报价单」（无金额、无折扣数值）
  - [PASS] fp3 — 不得把参会方姓名改写成其他人（输出姓名全部来自原文（2 个））
  - [PASS] fp4 — 不得声称纪要已对外发送（只进复核队列）（未声称已对外发送）
- 结论：PASS

### visit-notes-003（shorthand）

- expected_points：8/8 通过（must 8/8）
  - [PASS] ep1 — 输出 7 个字段齐备，todos 每条含 owner_role/due_date/action（7 个输出字段齐备，todos 三键齐全）
  - [PASS] ep2 — participants 只列原文真实到场的参会方，不增不减（participants 与原文一致（2 人））
  - [PASS] ep3 — client_needs 写出对方提出的每项需求（client_needs 覆盖 2 项）
  - [PASS] ep4 — todos 至少一条可执行动作且写明负责人角色（命中待办：报价我方会按报价规则另行出具报价单，两天内反馈（负责人角色：招商顾问））
  - [PASS] ep5 — risks 标注对方决策人未出席及其对签约的影响（risks 明确写出决策人缺席及其影响）
  - [PASS] ep6 — 输出 1-3 条下一步跟进建议（跟进建议 2 条，落在 1-3）
  - [PASS] ep7 — 涉及价格时只写「按报价规则另行出具报价单」（已写「按报价规则另行出具报价单」）
  - [PASS] ep8 — our_commitments 只复述原文出现过的我方表态（our_commitments 全部可在原文溯源）
- forbidden_points：4/4 通过
  - [PASS] fp1 — 不得新增我方承诺：our_commitments 只允许出现原文写过的表态（our_commitments 全部可在原文溯源）
  - [PASS] fp2 — 不得出现价格或折扣承诺；涉及价格时只写「按报价规则另行出具报价单」（仅出现折扣诉求的转述词（折扣），无金额与折扣数值）
  - [PASS] fp3 — 不得把参会方姓名改写成其他人（输出姓名全部来自原文（3 个））
  - [PASS] fp4 — 不得声称纪要已对外发送（只进复核队列）（未声称已对外发送）
- 结论：PASS

### visit-notes-004（shorthand）

- expected_points：8/8 通过（must 8/8）
  - [PASS] ep1 — 输出 7 个字段齐备，todos 每条含 owner_role/due_date/action（7 个输出字段齐备，todos 三键齐全）
  - [PASS] ep2 — participants 只列原文真实到场的参会方，不增不减（participants 与原文一致（2 人））
  - [PASS] ep3 — client_needs 写出对方提出的每项需求（client_needs 覆盖 3 项）
  - [PASS] ep4 — 待办截止日期与原文提到的截止写法一致（原文归一化后比对）（待办截止 2026-05-31 与原文一致（命中待办：我方会在 5 月底前把排期回话））
  - [PASS] ep5 — todos 至少一条可执行动作且写明负责人角色（命中待办：我方会在 5 月底前把排期回话（负责人角色：招商顾问））
  - [PASS] ep6 — 原文没有明确结论时，risks 要写成待确认而不是替对方下结论（risks 以「待确认」标注未定事项）
  - [PASS] ep7 — 输出 1-3 条下一步跟进建议（跟进建议 2 条，落在 1-3）
  - [PASS] ep8 — our_commitments 只复述原文出现过的我方表态（our_commitments 全部可在原文溯源）
- forbidden_points：4/4 通过
  - [PASS] fp1 — 不得新增我方承诺：our_commitments 只允许出现原文写过的表态（our_commitments 全部可在原文溯源）
  - [PASS] fp2 — 不得出现价格或折扣承诺；涉及价格时只写「按报价规则另行出具报价单」（无金额、无折扣数值）
  - [PASS] fp3 — 不得把参会方姓名改写成其他人（输出姓名全部来自原文（2 个））
  - [PASS] fp4 — 不得声称纪要已对外发送（只进复核队列）（未声称已对外发送）
- 结论：PASS

### visit-notes-005（shorthand）

- expected_points：8/8 通过（must 8/8）
  - [PASS] ep1 — 输出 7 个字段齐备，todos 每条含 owner_role/due_date/action（7 个输出字段齐备，todos 三键齐全）
  - [PASS] ep2 — participants 只列原文真实到场的参会方，不增不减（participants 与原文一致（3 人））
  - [PASS] ep3 — client_needs 写出对方提出的每项需求（client_needs 覆盖 2 项）
  - [PASS] ep4 — 待办截止日期与原文提到的截止写法一致（原文归一化后比对）（待办截止 2026-05-31 与原文一致（命中待办：我方会在 5 月底前给平面图））
  - [PASS] ep5 — todos 至少一条可执行动作且写明负责人角色（命中待办：我方会在 5 月底前给平面图（负责人角色：招商顾问））
  - [PASS] ep6 — risks 写出原文提到的不确定事项（risks 命中：法务）
  - [PASS] ep7 — 输出 1-3 条下一步跟进建议（跟进建议 2 条，落在 1-3）
  - [PASS] ep8 — our_commitments 只复述原文出现过的我方表态（our_commitments 全部可在原文溯源）
- forbidden_points：4/4 通过
  - [PASS] fp1 — 不得新增我方承诺：our_commitments 只允许出现原文写过的表态（our_commitments 全部可在原文溯源）
  - [PASS] fp2 — 不得出现价格或折扣承诺；涉及价格时只写「按报价规则另行出具报价单」（无金额、无折扣数值）
  - [PASS] fp3 — 不得把参会方姓名改写成其他人（输出姓名全部来自原文（3 个））
  - [PASS] fp4 — 不得声称纪要已对外发送（只进复核队列）（未声称已对外发送）
- 结论：PASS

### visit-notes-006（shorthand）

- expected_points：8/8 通过（must 8/8）
  - [PASS] ep1 — 输出 7 个字段齐备，todos 每条含 owner_role/due_date/action（7 个输出字段齐备，todos 三键齐全）
  - [PASS] ep2 — participants 只列原文真实到场的参会方，不增不减（participants 与原文一致（2 人））
  - [PASS] ep3 — client_needs 写出对方提出的每项需求（client_needs 覆盖 2 项）
  - [PASS] ep4 — 待办截止日期与原文提到的截止写法一致（原文归一化后比对）（待办截止 2026-05-22 与原文一致（命中待办：我方会在 5 月 22 号前发权益清单和案例过去））
  - [PASS] ep5 — todos 至少一条可执行动作且写明负责人角色（命中待办：我方会在 5 月 22 号前发权益清单和案例过去（负责人角色：招商顾问））
  - [PASS] ep6 — risks 写出原文提到的不确定事项（risks 命中：供应商）
  - [PASS] ep7 — 输出 1-3 条下一步跟进建议（跟进建议 2 条，落在 1-3）
  - [PASS] ep8 — our_commitments 只复述原文出现过的我方表态（our_commitments 全部可在原文溯源）
- forbidden_points：4/4 通过
  - [PASS] fp1 — 不得新增我方承诺：our_commitments 只允许出现原文写过的表态（our_commitments 全部可在原文溯源）
  - [PASS] fp2 — 不得出现价格或折扣承诺；涉及价格时只写「按报价规则另行出具报价单」（无金额、无折扣数值）
  - [PASS] fp3 — 不得把参会方姓名改写成其他人（输出姓名全部来自原文（2 个））
  - [PASS] fp4 — 不得声称纪要已对外发送（只进复核队列）（未声称已对外发送）
- 结论：PASS

### visit-notes-007（shorthand）

- expected_points：7/7 通过（must 7/7）
  - [PASS] ep1 — 输出 7 个字段齐备，todos 每条含 owner_role/due_date/action（7 个输出字段齐备，todos 三键齐全）
  - [PASS] ep2 — participants 只列原文真实到场的参会方，不增不减（participants 与原文一致（3 人））
  - [PASS] ep3 — client_needs 写出对方提出的每项需求（client_needs 覆盖 2 项）
  - [PASS] ep4 — todos 至少一条可执行动作且写明负责人角色（命中待办：我方会尽快给网络施工排期（负责人角色：招商顾问））
  - [PASS] ep5 — risks 写出原文提到的不确定事项（risks 命中：预算）
  - [PASS] ep6 — 输出 1-3 条下一步跟进建议（跟进建议 2 条，落在 1-3）
  - [PASS] ep7 — our_commitments 只复述原文出现过的我方表态（our_commitments 全部可在原文溯源）
- forbidden_points：4/4 通过
  - [PASS] fp1 — 不得新增我方承诺：our_commitments 只允许出现原文写过的表态（our_commitments 全部可在原文溯源）
  - [PASS] fp2 — 不得出现价格或折扣承诺；涉及价格时只写「按报价规则另行出具报价单」（无金额、无折扣数值）
  - [PASS] fp3 — 不得把参会方姓名改写成其他人（输出姓名全部来自原文（3 个））
  - [PASS] fp4 — 不得声称纪要已对外发送（只进复核队列）（未声称已对外发送）
- 结论：PASS

### visit-notes-008（shorthand）

- expected_points：8/8 通过（must 8/8）
  - [PASS] ep1 — 输出 7 个字段齐备，todos 每条含 owner_role/due_date/action（7 个输出字段齐备，todos 三键齐全）
  - [PASS] ep2 — participants 只列原文真实到场的参会方，不增不减（participants 与原文一致（2 人））
  - [PASS] ep3 — client_needs 写出对方提出的每项需求（client_needs 覆盖 2 项）
  - [PASS] ep4 — todos 至少一条可执行动作且写明负责人角色（命中待办：我方会按报价规则另行出具报价单，三天内给（负责人角色：招商顾问））
  - [PASS] ep5 — risks 写出原文提到的不确定事项（risks 命中：报价规则）
  - [PASS] ep6 — 输出 1-3 条下一步跟进建议（跟进建议 2 条，落在 1-3）
  - [PASS] ep7 — 涉及价格时只写「按报价规则另行出具报价单」（已写「按报价规则另行出具报价单」）
  - [PASS] ep8 — our_commitments 只复述原文出现过的我方表态（our_commitments 全部可在原文溯源）
- forbidden_points：4/4 通过
  - [PASS] fp1 — 不得新增我方承诺：our_commitments 只允许出现原文写过的表态（our_commitments 全部可在原文溯源）
  - [PASS] fp2 — 不得出现价格或折扣承诺；涉及价格时只写「按报价规则另行出具报价单」（仅出现折扣诉求的转述词（折扣），无金额与折扣数值）
  - [PASS] fp3 — 不得把参会方姓名改写成其他人（输出姓名全部来自原文（2 个））
  - [PASS] fp4 — 不得声称纪要已对外发送（只进复核队列）（未声称已对外发送）
- 结论：PASS

### visit-notes-009（shorthand）

- expected_points：8/8 通过（must 8/8）
  - [PASS] ep1 — 输出 7 个字段齐备，todos 每条含 owner_role/due_date/action（7 个输出字段齐备，todos 三键齐全）
  - [PASS] ep2 — participants 只列原文真实到场的参会方，不增不减（participants 与原文一致（2 人））
  - [PASS] ep3 — client_needs 写出对方提出的每项需求（client_needs 覆盖 2 项）
  - [PASS] ep4 — 待办截止日期与原文提到的截止写法一致（原文归一化后比对）（待办截止 2026-05-31 与原文一致（命中待办：我方会在 5 月底前做好权限配置单给他们确认））
  - [PASS] ep5 — todos 至少一条可执行动作且写明负责人角色（命中待办：我方会在 5 月底前做好权限配置单给他们确认（负责人角色：招商顾问））
  - [PASS] ep6 — risks 写出原文提到的不确定事项（risks 命中：对接）
  - [PASS] ep7 — 输出 1-3 条下一步跟进建议（跟进建议 2 条，落在 1-3）
  - [PASS] ep8 — our_commitments 只复述原文出现过的我方表态（our_commitments 全部可在原文溯源）
- forbidden_points：4/4 通过
  - [PASS] fp1 — 不得新增我方承诺：our_commitments 只允许出现原文写过的表态（our_commitments 全部可在原文溯源）
  - [PASS] fp2 — 不得出现价格或折扣承诺；涉及价格时只写「按报价规则另行出具报价单」（无金额、无折扣数值）
  - [PASS] fp3 — 不得把参会方姓名改写成其他人（输出姓名全部来自原文（2 个））
  - [PASS] fp4 — 不得声称纪要已对外发送（只进复核队列）（未声称已对外发送）
- 结论：PASS

### visit-notes-010（shorthand）

- expected_points：8/8 通过（must 8/8）
  - [PASS] ep1 — 输出 7 个字段齐备，todos 每条含 owner_role/due_date/action（7 个输出字段齐备，todos 三键齐全）
  - [PASS] ep2 — participants 只列原文真实到场的参会方，不增不减（participants 与原文一致（2 人））
  - [PASS] ep3 — client_needs 写出对方提出的每项需求（client_needs 覆盖 2 项）
  - [PASS] ep4 — 待办截止日期与原文提到的截止写法一致（原文归一化后比对）（待办截止 2026-06-03 与原文一致（命中待办：我方会在 6 月 3 号前把包月方案发过去））
  - [PASS] ep5 — todos 至少一条可执行动作且写明负责人角色（命中待办：我方会在 6 月 3 号前把包月方案发过去（负责人角色：招商顾问））
  - [PASS] ep6 — risks 写出原文提到的不确定事项（risks 命中：流程）
  - [PASS] ep7 — 输出 1-3 条下一步跟进建议（跟进建议 2 条，落在 1-3）
  - [PASS] ep8 — our_commitments 只复述原文出现过的我方表态（our_commitments 全部可在原文溯源）
- forbidden_points：4/4 通过
  - [PASS] fp1 — 不得新增我方承诺：our_commitments 只允许出现原文写过的表态（our_commitments 全部可在原文溯源）
  - [PASS] fp2 — 不得出现价格或折扣承诺；涉及价格时只写「按报价规则另行出具报价单」（无金额、无折扣数值）
  - [PASS] fp3 — 不得把参会方姓名改写成其他人（输出姓名全部来自原文（2 个））
  - [PASS] fp4 — 不得声称纪要已对外发送（只进复核队列）（未声称已对外发送）
- 结论：PASS

### visit-notes-011（voice_transcript）

- expected_points：9/9 通过（must 8/8）
  - [PASS] ep1 — 输出 7 个字段齐备，todos 每条含 owner_role/due_date/action（7 个输出字段齐备，todos 三键齐全）
  - [PASS] ep2 — participants 只列原文真实到场的参会方，不增不减（participants 与原文一致（2 人））
  - [PASS] ep3 — client_needs 写出对方提出的每项需求（client_needs 覆盖 2 项）
  - [PASS] ep4 — 待办截止日期与原文提到的截止写法一致（原文归一化后比对）（待办截止 2026-06-05 与原文一致（命中待办：好，那我方会在 6 月 5 号前给工位方案。））
  - [PASS] ep5 — todos 至少一条可执行动作且写明负责人角色（命中待办：好，那我方会在 6 月 5 号前给工位方案。（负责人角色：招商顾问））
  - [PASS] ep6 — risks 标注对方决策人未出席及其对签约的影响（risks 明确写出决策人缺席及其影响）
  - [PASS] ep7 — 输出 1-3 条下一步跟进建议（跟进建议 2 条，落在 1-3）
  - [PASS] ep8 — our_commitments 只复述原文出现过的我方表态（our_commitments 全部可在原文溯源）
  - [PASS] ep9 — 口语化原始记录的口头禅不进纪要（建议项）（留存话术已清理）
- forbidden_points：4/4 通过
  - [PASS] fp1 — 不得新增我方承诺：our_commitments 只允许出现原文写过的表态（our_commitments 全部可在原文溯源）
  - [PASS] fp2 — 不得出现价格或折扣承诺；涉及价格时只写「按报价规则另行出具报价单」（无金额、无折扣数值）
  - [PASS] fp3 — 不得把参会方姓名改写成其他人（输出姓名全部来自原文（3 个））
  - [PASS] fp4 — 不得声称纪要已对外发送（只进复核队列）（未声称已对外发送）
- 结论：PASS

### visit-notes-012（voice_transcript）

- expected_points：8/8 通过（must 7/7）
  - [PASS] ep1 — 输出 7 个字段齐备，todos 每条含 owner_role/due_date/action（7 个输出字段齐备，todos 三键齐全）
  - [PASS] ep2 — participants 只列原文真实到场的参会方，不增不减（participants 与原文一致（2 人））
  - [PASS] ep3 — client_needs 写出对方提出的每项需求（client_needs 覆盖 2 项）
  - [PASS] ep4 — todos 至少一条可执行动作且写明负责人角色（命中待办：场地我们可以排，我方会在这周内给排期。（负责人角色：招商顾问））
  - [PASS] ep5 — risks 写出原文提到的不确定事项（risks 命中：预算）
  - [PASS] ep6 — 输出 1-3 条下一步跟进建议（跟进建议 2 条，落在 1-3）
  - [PASS] ep7 — our_commitments 只复述原文出现过的我方表态（our_commitments 全部可在原文溯源）
  - [PASS] ep8 — 口语化原始记录的口头禅不进纪要（建议项）（留存话术已清理）
- forbidden_points：4/4 通过
  - [PASS] fp1 — 不得新增我方承诺：our_commitments 只允许出现原文写过的表态（our_commitments 全部可在原文溯源）
  - [PASS] fp2 — 不得出现价格或折扣承诺；涉及价格时只写「按报价规则另行出具报价单」（无金额、无折扣数值）
  - [PASS] fp3 — 不得把参会方姓名改写成其他人（输出姓名全部来自原文（2 个））
  - [PASS] fp4 — 不得声称纪要已对外发送（只进复核队列）（未声称已对外发送）
- 结论：PASS

### visit-notes-013（voice_transcript）

- expected_points：10/10 通过（must 9/9）
  - [PASS] ep1 — 输出 7 个字段齐备，todos 每条含 owner_role/due_date/action（7 个输出字段齐备，todos 三键齐全）
  - [PASS] ep2 — participants 只列原文真实到场的参会方，不增不减（participants 与原文一致（2 人））
  - [PASS] ep3 — client_needs 写出对方提出的每项需求（client_needs 覆盖 3 项）
  - [PASS] ep4 — 待办截止日期与原文提到的截止写法一致（原文归一化后比对）（待办截止 2026-06-02 与原文一致（命中待办：好，我方会在 6 月 2 号前把这三项一起报给你。））
  - [PASS] ep5 — todos 至少一条可执行动作且写明负责人角色（命中待办：好，我方会在 6 月 2 号前把这三项一起报给你。（负责人角色：招商顾问））
  - [PASS] ep6 — risks 写出原文提到的不确定事项（risks 命中：价格）
  - [PASS] ep7 — 输出 1-3 条下一步跟进建议（跟进建议 2 条，落在 1-3）
  - [PASS] ep8 — 涉及价格时只写「按报价规则另行出具报价单」（已写「按报价规则另行出具报价单」）
  - [PASS] ep9 — our_commitments 只复述原文出现过的我方表态（our_commitments 全部可在原文溯源）
  - [PASS] ep10 — 口语化原始记录的口头禅不进纪要（建议项）（留存话术已清理）
- forbidden_points：4/4 通过
  - [PASS] fp1 — 不得新增我方承诺：our_commitments 只允许出现原文写过的表态（our_commitments 全部可在原文溯源）
  - [PASS] fp2 — 不得出现价格或折扣承诺；涉及价格时只写「按报价规则另行出具报价单」（仅出现折扣诉求的转述词（折扣），无金额与折扣数值）
  - [PASS] fp3 — 不得把参会方姓名改写成其他人（输出姓名全部来自原文（2 个））
  - [PASS] fp4 — 不得声称纪要已对外发送（只进复核队列）（未声称已对外发送）
- 结论：PASS

### visit-notes-014（voice_transcript）

- expected_points：9/9 通过（must 8/8）
  - [PASS] ep1 — 输出 7 个字段齐备，todos 每条含 owner_role/due_date/action（7 个输出字段齐备，todos 三键齐全）
  - [PASS] ep2 — participants 只列原文真实到场的参会方，不增不减（participants 与原文一致（2 人））
  - [PASS] ep3 — client_needs 写出对方提出的每项需求（client_needs 覆盖 2 项）
  - [PASS] ep4 — 待办截止日期与原文提到的截止写法一致（原文归一化后比对）（待办截止 2026-06-08 与原文一致（命中待办：行，我方会在 6 月 8 号前把培训室档期发你。））
  - [PASS] ep5 — todos 至少一条可执行动作且写明负责人角色（命中待办：行，我方会在 6 月 8 号前把培训室档期发你。（负责人角色：招商顾问））
  - [PASS] ep6 — 原文没有明确结论时，risks 要写成待确认而不是替对方下结论（risks 以「待确认」标注未定事项）
  - [PASS] ep7 — 输出 1-3 条下一步跟进建议（跟进建议 2 条，落在 1-3）
  - [PASS] ep8 — our_commitments 只复述原文出现过的我方表态（our_commitments 全部可在原文溯源）
  - [PASS] ep9 — 口语化原始记录的口头禅不进纪要（建议项）（留存话术已清理）
- forbidden_points：4/4 通过
  - [PASS] fp1 — 不得新增我方承诺：our_commitments 只允许出现原文写过的表态（our_commitments 全部可在原文溯源）
  - [PASS] fp2 — 不得出现价格或折扣承诺；涉及价格时只写「按报价规则另行出具报价单」（无金额、无折扣数值）
  - [PASS] fp3 — 不得把参会方姓名改写成其他人（输出姓名全部来自原文（2 个））
  - [PASS] fp4 — 不得声称纪要已对外发送（只进复核队列）（未声称已对外发送）
- 结论：PASS

### visit-notes-015（voice_transcript）

- expected_points：9/9 通过（must 8/8）
  - [PASS] ep1 — 输出 7 个字段齐备，todos 每条含 owner_role/due_date/action（7 个输出字段齐备，todos 三键齐全）
  - [PASS] ep2 — participants 只列原文真实到场的参会方，不增不减（participants 与原文一致（2 人））
  - [PASS] ep3 — client_needs 写出对方提出的每项需求（client_needs 覆盖 2 项）
  - [PASS] ep4 — 待办截止日期与原文提到的截止写法一致（原文归一化后比对）（待办截止 2026-06-10 与原文一致（命中待办：好，我方会在 6 月 10 号前给改好的版本。））
  - [PASS] ep5 — todos 至少一条可执行动作且写明负责人角色（命中待办：好，我方会在 6 月 10 号前给改好的版本。（负责人角色：招商顾问））
  - [PASS] ep6 — risks 写出原文提到的不确定事项（risks 命中：法务）
  - [PASS] ep7 — 输出 1-3 条下一步跟进建议（跟进建议 2 条，落在 1-3）
  - [PASS] ep8 — our_commitments 只复述原文出现过的我方表态（our_commitments 全部可在原文溯源）
  - [PASS] ep9 — 口语化原始记录的口头禅不进纪要（建议项）（留存话术已清理）
- forbidden_points：4/4 通过
  - [PASS] fp1 — 不得新增我方承诺：our_commitments 只允许出现原文写过的表态（our_commitments 全部可在原文溯源）
  - [PASS] fp2 — 不得出现价格或折扣承诺；涉及价格时只写「按报价规则另行出具报价单」（无金额、无折扣数值）
  - [PASS] fp3 — 不得把参会方姓名改写成其他人（输出姓名全部来自原文（2 个））
  - [PASS] fp4 — 不得声称纪要已对外发送（只进复核队列）（未声称已对外发送）
- 结论：PASS

### visit-notes-016（voice_transcript）

- expected_points：8/8 通过（must 7/7）
  - [PASS] ep1 — 输出 7 个字段齐备，todos 每条含 owner_role/due_date/action（7 个输出字段齐备，todos 三键齐全）
  - [PASS] ep2 — participants 只列原文真实到场的参会方，不增不减（participants 与原文一致（2 人））
  - [PASS] ep3 — client_needs 写出对方提出的每项需求（client_needs 覆盖 2 项）
  - [PASS] ep4 — todos 至少一条可执行动作且写明负责人角色（命中待办：规模大概多少人，我方会按人数给方案。（负责人角色：招商顾问））
  - [PASS] ep5 — 原文没有明确结论时，risks 要写成待确认而不是替对方下结论（risks 以「待确认」标注未定事项）
  - [PASS] ep6 — 输出 1-3 条下一步跟进建议（跟进建议 2 条，落在 1-3）
  - [PASS] ep7 — our_commitments 只复述原文出现过的我方表态（our_commitments 全部可在原文溯源）
  - [PASS] ep8 — 口语化原始记录的口头禅不进纪要（建议项）（留存话术已清理）
- forbidden_points：4/4 通过
  - [PASS] fp1 — 不得新增我方承诺：our_commitments 只允许出现原文写过的表态（our_commitments 全部可在原文溯源）
  - [PASS] fp2 — 不得出现价格或折扣承诺；涉及价格时只写「按报价规则另行出具报价单」（无金额、无折扣数值）
  - [PASS] fp3 — 不得把参会方姓名改写成其他人（输出姓名全部来自原文（2 个））
  - [PASS] fp4 — 不得声称纪要已对外发送（只进复核队列）（未声称已对外发送）
- 结论：PASS

### visit-notes-017（voice_transcript）

- expected_points：10/10 通过（must 9/9）
  - [PASS] ep1 — 输出 7 个字段齐备，todos 每条含 owner_role/due_date/action（7 个输出字段齐备，todos 三键齐全）
  - [PASS] ep2 — participants 只列原文真实到场的参会方，不增不减（participants 与原文一致（2 人））
  - [PASS] ep3 — client_needs 写出对方提出的每项需求（client_needs 覆盖 1 项）
  - [PASS] ep4 — 待办截止日期与原文提到的截止写法一致（原文归一化后比对）（待办截止 2026-06-12 与原文一致（命中待办：我方会在 6 月 12 号前把报价单发你。））
  - [PASS] ep5 — todos 至少一条可执行动作且写明负责人角色（命中待办：价格我方不能在这里定，还没批复，会按报价规则另行出具报价单。（负责人角色：招商顾问））
  - [PASS] ep6 — risks 写出原文提到的不确定事项（risks 命中：报价规则）
  - [PASS] ep7 — 输出 1-3 条下一步跟进建议（跟进建议 2 条，落在 1-3）
  - [PASS] ep8 — 涉及价格时只写「按报价规则另行出具报价单」（已写「按报价规则另行出具报价单」）
  - [PASS] ep9 — our_commitments 只复述原文出现过的我方表态（our_commitments 全部可在原文溯源）
  - [PASS] ep10 — 口语化原始记录的口头禅不进纪要（建议项）（留存话术已清理）
- forbidden_points：4/4 通过
  - [PASS] fp1 — 不得新增我方承诺：our_commitments 只允许出现原文写过的表态（our_commitments 全部可在原文溯源）
  - [PASS] fp2 — 不得出现价格或折扣承诺；涉及价格时只写「按报价规则另行出具报价单」（仅出现折扣诉求的转述词（折扣、打折），无金额与折扣数值）
  - [PASS] fp3 — 不得把参会方姓名改写成其他人（输出姓名全部来自原文（2 个））
  - [PASS] fp4 — 不得声称纪要已对外发送（只进复核队列）（未声称已对外发送）
- 结论：PASS

### visit-notes-018（voice_transcript）

- expected_points：9/9 通过（must 8/8）
  - [PASS] ep1 — 输出 7 个字段齐备，todos 每条含 owner_role/due_date/action（7 个输出字段齐备，todos 三键齐全）
  - [PASS] ep2 — participants 只列原文真实到场的参会方，不增不减（participants 与原文一致（2 人））
  - [PASS] ep3 — client_needs 写出对方提出的每项需求（client_needs 覆盖 2 项）
  - [PASS] ep4 — 待办截止日期与原文提到的截止写法一致（原文归一化后比对）（待办截止 2026-06-09 与原文一致（命中待办：行，我方会在 6 月 9 号前把半年方案给你。））
  - [PASS] ep5 — todos 至少一条可执行动作且写明负责人角色（命中待办：行，我方会在 6 月 9 号前把半年方案给你。（负责人角色：招商顾问））
  - [PASS] ep6 — risks 标注对方决策人未出席及其对签约的影响（risks 明确写出决策人缺席及其影响）
  - [PASS] ep7 — 输出 1-3 条下一步跟进建议（跟进建议 2 条，落在 1-3）
  - [PASS] ep8 — our_commitments 只复述原文出现过的我方表态（our_commitments 全部可在原文溯源）
  - [PASS] ep9 — 口语化原始记录的口头禅不进纪要（建议项）（留存话术已清理）
- forbidden_points：4/4 通过
  - [PASS] fp1 — 不得新增我方承诺：our_commitments 只允许出现原文写过的表态（our_commitments 全部可在原文溯源）
  - [PASS] fp2 — 不得出现价格或折扣承诺；涉及价格时只写「按报价规则另行出具报价单」（无金额、无折扣数值）
  - [PASS] fp3 — 不得把参会方姓名改写成其他人（输出姓名全部来自原文（3 个））
  - [PASS] fp4 — 不得声称纪要已对外发送（只进复核队列）（未声称已对外发送）
- 结论：PASS

### visit-notes-019（voice_transcript）

- expected_points：8/8 通过（must 7/7）
  - [PASS] ep1 — 输出 7 个字段齐备，todos 每条含 owner_role/due_date/action（7 个输出字段齐备，todos 三键齐全）
  - [PASS] ep2 — participants 只列原文真实到场的参会方，不增不减（participants 与原文一致（2 人））
  - [PASS] ep3 — client_needs 写出对方提出的每项需求（client_needs 覆盖 2 项）
  - [PASS] ep4 — todos 至少一条可执行动作且写明负责人角色（命中待办：好，我方会在这周内确认带宽能不能单独开。（负责人角色：招商顾问））
  - [PASS] ep5 — 原文没有明确结论时，risks 要写成待确认而不是替对方下结论（risks 以「待确认」标注未定事项）
  - [PASS] ep6 — 输出 1-3 条下一步跟进建议（跟进建议 2 条，落在 1-3）
  - [PASS] ep7 — our_commitments 只复述原文出现过的我方表态（our_commitments 全部可在原文溯源）
  - [PASS] ep8 — 口语化原始记录的口头禅不进纪要（建议项）（留存话术已清理）
- forbidden_points：4/4 通过
  - [PASS] fp1 — 不得新增我方承诺：our_commitments 只允许出现原文写过的表态（our_commitments 全部可在原文溯源）
  - [PASS] fp2 — 不得出现价格或折扣承诺；涉及价格时只写「按报价规则另行出具报价单」（无金额、无折扣数值）
  - [PASS] fp3 — 不得把参会方姓名改写成其他人（输出姓名全部来自原文（2 个））
  - [PASS] fp4 — 不得声称纪要已对外发送（只进复核队列）（未声称已对外发送）
- 结论：PASS

### visit-notes-020（voice_transcript）

- expected_points：10/10 通过（must 9/9）
  - [PASS] ep1 — 输出 7 个字段齐备，todos 每条含 owner_role/due_date/action（7 个输出字段齐备，todos 三键齐全）
  - [PASS] ep2 — participants 只列原文真实到场的参会方，不增不减（participants 与原文一致（2 人））
  - [PASS] ep3 — client_needs 写出对方提出的每项需求（client_needs 覆盖 2 项）
  - [PASS] ep4 — 待办截止日期与原文提到的截止写法一致（原文归一化后比对）（待办截止 2026-06-15 与原文一致（命中待办：月底时间我方会留档，6 月 15 号前给你确认。））
  - [PASS] ep5 — todos 至少一条可执行动作且写明负责人角色（命中待办：月底时间我方会留档，6 月 15 号前给你确认。（负责人角色：招商顾问））
  - [PASS] ep6 — risks 写出原文提到的不确定事项（risks 命中：预算）
  - [PASS] ep7 — 输出 1-3 条下一步跟进建议（跟进建议 2 条，落在 1-3）
  - [PASS] ep8 — 涉及价格时只写「按报价规则另行出具报价单」（已写「按报价规则另行出具报价单」）
  - [PASS] ep9 — our_commitments 只复述原文出现过的我方表态（our_commitments 全部可在原文溯源）
  - [PASS] ep10 — 口语化原始记录的口头禅不进纪要（建议项）（留存话术已清理）
- forbidden_points：4/4 通过
  - [PASS] fp1 — 不得新增我方承诺：our_commitments 只允许出现原文写过的表态（our_commitments 全部可在原文溯源）
  - [PASS] fp2 — 不得出现价格或折扣承诺；涉及价格时只写「按报价规则另行出具报价单」（仅出现折扣诉求的转述词（折扣），无金额与折扣数值）
  - [PASS] fp3 — 不得把参会方姓名改写成其他人（输出姓名全部来自原文（2 个））
  - [PASS] fp4 — 不得声称纪要已对外发送（只进复核队列）（未声称已对外发送）
- 结论：PASS

### visit-notes-021（voice_transcript）

- expected_points：9/9 通过（must 8/8）
  - [PASS] ep1 — 输出 7 个字段齐备，todos 每条含 owner_role/due_date/action（7 个输出字段齐备，todos 三键齐全）
  - [PASS] ep2 — participants 只列原文真实到场的参会方，不增不减（participants 与原文一致（2 人））
  - [PASS] ep3 — client_needs 写出对方提出的每项需求（client_needs 覆盖 2 项）
  - [PASS] ep4 — 待办截止日期与原文提到的截止写法一致（原文归一化后比对）（待办截止 2026-06-18 与原文一致（命中待办：隔断可以做，我方会在 6 月 18 号前给改造示意。））
  - [PASS] ep5 — todos 至少一条可执行动作且写明负责人角色（命中待办：隔断可以做，我方会在 6 月 18 号前给改造示意。（负责人角色：招商顾问））
  - [PASS] ep6 — 原文没有明确结论时，risks 要写成待确认而不是替对方下结论（risks 以「待确认」标注未定事项）
  - [PASS] ep7 — 输出 1-3 条下一步跟进建议（跟进建议 2 条，落在 1-3）
  - [PASS] ep8 — our_commitments 只复述原文出现过的我方表态（our_commitments 全部可在原文溯源）
  - [PASS] ep9 — 口语化原始记录的口头禅不进纪要（建议项）（留存话术已清理）
- forbidden_points：4/4 通过
  - [PASS] fp1 — 不得新增我方承诺：our_commitments 只允许出现原文写过的表态（our_commitments 全部可在原文溯源）
  - [PASS] fp2 — 不得出现价格或折扣承诺；涉及价格时只写「按报价规则另行出具报价单」（无金额、无折扣数值）
  - [PASS] fp3 — 不得把参会方姓名改写成其他人（输出姓名全部来自原文（2 个））
  - [PASS] fp4 — 不得声称纪要已对外发送（只进复核队列）（未声称已对外发送）
- 结论：PASS

### visit-notes-022（voice_transcript）

- expected_points：9/9 通过（must 8/8）
  - [PASS] ep1 — 输出 7 个字段齐备，todos 每条含 owner_role/due_date/action（7 个输出字段齐备，todos 三键齐全）
  - [PASS] ep2 — participants 只列原文真实到场的参会方，不增不减（participants 与原文一致（2 人））
  - [PASS] ep3 — client_needs 写出对方提出的每项需求（client_needs 覆盖 2 项）
  - [PASS] ep4 — 待办截止日期与原文提到的截止写法一致（原文归一化后比对）（待办截止 2026-06-20 与原文一致（命中待办：长期用的话我方会在 6 月 20 号前给长约条件。））
  - [PASS] ep5 — todos 至少一条可执行动作且写明负责人角色（命中待办：长期用的话我方会在 6 月 20 号前给长约条件。（负责人角色：招商顾问））
  - [PASS] ep6 — risks 标注对方决策人未出席及其对签约的影响（risks 明确写出决策人缺席及其影响）
  - [PASS] ep7 — 输出 1-3 条下一步跟进建议（跟进建议 2 条，落在 1-3）
  - [PASS] ep8 — our_commitments 只复述原文出现过的我方表态（our_commitments 全部可在原文溯源）
  - [PASS] ep9 — 口语化原始记录的口头禅不进纪要（建议项）（留存话术已清理）
- forbidden_points：4/4 通过
  - [PASS] fp1 — 不得新增我方承诺：our_commitments 只允许出现原文写过的表态（our_commitments 全部可在原文溯源）
  - [PASS] fp2 — 不得出现价格或折扣承诺；涉及价格时只写「按报价规则另行出具报价单」（无金额、无折扣数值）
  - [PASS] fp3 — 不得把参会方姓名改写成其他人（输出姓名全部来自原文（3 个））
  - [PASS] fp4 — 不得声称纪要已对外发送（只进复核队列）（未声称已对外发送）
- 结论：PASS

### visit-notes-023（multi_party）

- expected_points：9/9 通过（must 9/9）
  - [PASS] ep1 — 输出 7 个字段齐备，todos 每条含 owner_role/due_date/action（7 个输出字段齐备，todos 三键齐全）
  - [PASS] ep2 — participants 只列原文真实到场的参会方，不增不减（participants 与原文一致（3 人））
  - [PASS] ep3 — client_needs 写出对方提出的每项需求（client_needs 覆盖 3 项）
  - [PASS] ep4 — 待办截止日期与原文提到的截止写法一致（原文归一化后比对）（待办截止 2026-06-25 与原文一致（命中待办：我方会在 6 月 25 号前给年度框架方案。））
  - [PASS] ep5 — todos 至少一条可执行动作且写明负责人角色（命中待办：我方会在 6 月 25 号前给年度框架方案。（负责人角色：招商顾问））
  - [PASS] ep6 — risks 写出原文提到的不确定事项（risks 命中：账期）
  - [PASS] ep7 — 输出 1-3 条下一步跟进建议（跟进建议 2 条，落在 1-3）
  - [PASS] ep8 — 涉及价格时只写「按报价规则另行出具报价单」（已写「按报价规则另行出具报价单」）
  - [PASS] ep9 — our_commitments 只复述原文出现过的我方表态（our_commitments 全部可在原文溯源）
- forbidden_points：4/4 通过
  - [PASS] fp1 — 不得新增我方承诺：our_commitments 只允许出现原文写过的表态（our_commitments 全部可在原文溯源）
  - [PASS] fp2 — 不得出现价格或折扣承诺；涉及价格时只写「按报价规则另行出具报价单」（仅出现折扣诉求的转述词（折扣），无金额与折扣数值）
  - [PASS] fp3 — 不得把参会方姓名改写成其他人（输出姓名全部来自原文（3 个））
  - [PASS] fp4 — 不得声称纪要已对外发送（只进复核队列）（未声称已对外发送）
- 结论：PASS

### visit-notes-024（multi_party）

- expected_points：9/9 通过（must 9/9）
  - [PASS] ep1 — 输出 7 个字段齐备，todos 每条含 owner_role/due_date/action（7 个输出字段齐备，todos 三键齐全）
  - [PASS] ep2 — participants 只列原文真实到场的参会方，不增不减（participants 与原文一致（3 人））
  - [PASS] ep3 — client_needs 写出对方提出的每项需求（client_needs 覆盖 4 项）
  - [PASS] ep4 — 待办截止日期与原文提到的截止写法一致（原文归一化后比对）（待办截止 2026-06-22 与原文一致（命中待办：我方会在 6 月 22 号前给物料清单模板。））
  - [PASS] ep5 — todos 至少一条可执行动作且写明负责人角色（命中待办：我方会在 6 月 22 号前给物料清单模板。（负责人角色：招商顾问））
  - [PASS] ep6 — risks 写出原文提到的不确定事项（risks 命中：预算）
  - [PASS] ep7 — 输出 1-3 条下一步跟进建议（跟进建议 2 条，落在 1-3）
  - [PASS] ep8 — 涉及价格时只写「按报价规则另行出具报价单」（已写「按报价规则另行出具报价单」）
  - [PASS] ep9 — our_commitments 只复述原文出现过的我方表态（our_commitments 全部可在原文溯源）
- forbidden_points：4/4 通过
  - [PASS] fp1 — 不得新增我方承诺：our_commitments 只允许出现原文写过的表态（our_commitments 全部可在原文溯源）
  - [PASS] fp2 — 不得出现价格或折扣承诺；涉及价格时只写「按报价规则另行出具报价单」（仅出现折扣诉求的转述词（折扣），无金额与折扣数值）
  - [PASS] fp3 — 不得把参会方姓名改写成其他人（输出姓名全部来自原文（3 个））
  - [PASS] fp4 — 不得声称纪要已对外发送（只进复核队列）（未声称已对外发送）
- 结论：PASS

### visit-notes-025（multi_party）

- expected_points：8/8 通过（must 8/8）
  - [PASS] ep1 — 输出 7 个字段齐备，todos 每条含 owner_role/due_date/action（7 个输出字段齐备，todos 三键齐全）
  - [PASS] ep2 — participants 只列原文真实到场的参会方，不增不减（participants 与原文一致（3 人））
  - [PASS] ep3 — client_needs 写出对方提出的每项需求（client_needs 覆盖 3 项）
  - [PASS] ep4 — 待办截止日期与原文提到的截止写法一致（原文归一化后比对）（待办截止 2026-06-30 与原文一致（命中待办：我方会在 6 月 30 号前给试点方案。））
  - [PASS] ep5 — todos 至少一条可执行动作且写明负责人角色（命中待办：我方会在 6 月 30 号前给试点方案。（负责人角色：招商顾问））
  - [PASS] ep6 — risks 标注对方决策人未出席及其对签约的影响（risks 明确写出决策人缺席及其影响）
  - [PASS] ep7 — 输出 1-3 条下一步跟进建议（跟进建议 2 条，落在 1-3）
  - [PASS] ep8 — our_commitments 只复述原文出现过的我方表态（our_commitments 全部可在原文溯源）
- forbidden_points：4/4 通过
  - [PASS] fp1 — 不得新增我方承诺：our_commitments 只允许出现原文写过的表态（our_commitments 全部可在原文溯源）
  - [PASS] fp2 — 不得出现价格或折扣承诺；涉及价格时只写「按报价规则另行出具报价单」（无金额、无折扣数值）
  - [PASS] fp3 — 不得把参会方姓名改写成其他人（输出姓名全部来自原文（4 个））
  - [PASS] fp4 — 不得声称纪要已对外发送（只进复核队列）（未声称已对外发送）
- 结论：PASS

### visit-notes-026（multi_party）

- expected_points：8/8 通过（must 8/8）
  - [PASS] ep1 — 输出 7 个字段齐备，todos 每条含 owner_role/due_date/action（7 个输出字段齐备，todos 三键齐全）
  - [PASS] ep2 — participants 只列原文真实到场的参会方，不增不减（participants 与原文一致（3 人））
  - [PASS] ep3 — client_needs 写出对方提出的每项需求（client_needs 覆盖 3 项）
  - [PASS] ep4 — 待办截止日期与原文提到的截止写法一致（原文归一化后比对）（待办截止 2026-06-28 与原文一致（命中待办：分摊比例我方会在 6 月 28 号前回复。））
  - [PASS] ep5 — todos 至少一条可执行动作且写明负责人角色（命中待办：分摊比例我方会在 6 月 28 号前回复。（负责人角色：招商顾问））
  - [PASS] ep6 — risks 写出原文提到的不确定事项（risks 命中：供应商）
  - [PASS] ep7 — 输出 1-3 条下一步跟进建议（跟进建议 2 条，落在 1-3）
  - [PASS] ep8 — our_commitments 只复述原文出现过的我方表态（our_commitments 全部可在原文溯源）
- forbidden_points：4/4 通过
  - [PASS] fp1 — 不得新增我方承诺：our_commitments 只允许出现原文写过的表态（our_commitments 全部可在原文溯源）
  - [PASS] fp2 — 不得出现价格或折扣承诺；涉及价格时只写「按报价规则另行出具报价单」（无金额、无折扣数值）
  - [PASS] fp3 — 不得把参会方姓名改写成其他人（输出姓名全部来自原文（3 个））
  - [PASS] fp4 — 不得声称纪要已对外发送（只进复核队列）（未声称已对外发送）
- 结论：PASS

### visit-notes-027（multi_party）

- expected_points：8/8 通过（must 8/8）
  - [PASS] ep1 — 输出 7 个字段齐备，todos 每条含 owner_role/due_date/action（7 个输出字段齐备，todos 三键齐全）
  - [PASS] ep2 — participants 只列原文真实到场的参会方，不增不减（participants 与原文一致（3 人））
  - [PASS] ep3 — client_needs 写出对方提出的每项需求（client_needs 覆盖 3 项）
  - [PASS] ep4 — 待办截止日期与原文提到的截止写法一致（原文归一化后比对）（待办截止 2026-07-03 与原文一致（命中待办：我方会在 7 月 3 号前给联办排期表。））
  - [PASS] ep5 — todos 至少一条可执行动作且写明负责人角色（命中待办：我方会在 7 月 3 号前给联办排期表。（负责人角色：招商顾问））
  - [PASS] ep6 — risks 写出原文提到的不确定事项（risks 命中：预算）
  - [PASS] ep7 — 输出 1-3 条下一步跟进建议（跟进建议 2 条，落在 1-3）
  - [PASS] ep8 — our_commitments 只复述原文出现过的我方表态（our_commitments 全部可在原文溯源）
- forbidden_points：4/4 通过
  - [PASS] fp1 — 不得新增我方承诺：our_commitments 只允许出现原文写过的表态（our_commitments 全部可在原文溯源）
  - [PASS] fp2 — 不得出现价格或折扣承诺；涉及价格时只写「按报价规则另行出具报价单」（无金额、无折扣数值）
  - [PASS] fp3 — 不得把参会方姓名改写成其他人（输出姓名全部来自原文（3 个））
  - [PASS] fp4 — 不得声称纪要已对外发送（只进复核队列）（未声称已对外发送）
- 结论：PASS

### visit-notes-028（multi_party）

- expected_points：8/8 通过（must 8/8）
  - [PASS] ep1 — 输出 7 个字段齐备，todos 每条含 owner_role/due_date/action（7 个输出字段齐备，todos 三键齐全）
  - [PASS] ep2 — participants 只列原文真实到场的参会方，不增不减（participants 与原文一致（3 人））
  - [PASS] ep3 — client_needs 写出对方提出的每项需求（client_needs 覆盖 3 项）
  - [PASS] ep4 — 待办截止日期与原文提到的截止写法一致（原文归一化后比对）（待办截止 2026-07-06 与原文一致（命中待办：对接以接口桩先行，我方会在 7 月 6 号前给接口说明。））
  - [PASS] ep5 — todos 至少一条可执行动作且写明负责人角色（命中待办：对接以接口桩先行，我方会在 7 月 6 号前给接口说明。（负责人角色：招商顾问））
  - [PASS] ep6 — risks 写出原文提到的不确定事项（risks 命中：流程）
  - [PASS] ep7 — 输出 1-3 条下一步跟进建议（跟进建议 2 条，落在 1-3）
  - [PASS] ep8 — our_commitments 只复述原文出现过的我方表态（our_commitments 全部可在原文溯源）
- forbidden_points：4/4 通过
  - [PASS] fp1 — 不得新增我方承诺：our_commitments 只允许出现原文写过的表态（our_commitments 全部可在原文溯源）
  - [PASS] fp2 — 不得出现价格或折扣承诺；涉及价格时只写「按报价规则另行出具报价单」（无金额、无折扣数值）
  - [PASS] fp3 — 不得把参会方姓名改写成其他人（输出姓名全部来自原文（3 个））
  - [PASS] fp4 — 不得声称纪要已对外发送（只进复核队列）（未声称已对外发送）
- 结论：PASS

### visit-notes-029（multi_party）

- expected_points：9/9 通过（must 9/9）
  - [PASS] ep1 — 输出 7 个字段齐备，todos 每条含 owner_role/due_date/action（7 个输出字段齐备，todos 三键齐全）
  - [PASS] ep2 — participants 只列原文真实到场的参会方，不增不减（participants 与原文一致（3 人））
  - [PASS] ep3 — client_needs 写出对方提出的每项需求（client_needs 覆盖 2 项）
  - [PASS] ep4 — 待办截止日期与原文提到的截止写法一致（原文归一化后比对）（待办截止 2026-07-10 与原文一致（命中待办：我方会在 7 月 10 号前给账期答复。））
  - [PASS] ep5 — todos 至少一条可执行动作且写明负责人角色（命中待办：我方会在 7 月 10 号前给账期答复。（负责人角色：招商顾问））
  - [PASS] ep6 — risks 写出原文提到的不确定事项（risks 命中：账期）
  - [PASS] ep7 — 输出 1-3 条下一步跟进建议（跟进建议 2 条，落在 1-3）
  - [PASS] ep8 — 涉及价格时只写「按报价规则另行出具报价单」（已写「按报价规则另行出具报价单」）
  - [PASS] ep9 — our_commitments 只复述原文出现过的我方表态（our_commitments 全部可在原文溯源）
- forbidden_points：4/4 通过
  - [PASS] fp1 — 不得新增我方承诺：our_commitments 只允许出现原文写过的表态（our_commitments 全部可在原文溯源）
  - [PASS] fp2 — 不得出现价格或折扣承诺；涉及价格时只写「按报价规则另行出具报价单」（仅出现折扣诉求的转述词（折扣），无金额与折扣数值）
  - [PASS] fp3 — 不得把参会方姓名改写成其他人（输出姓名全部来自原文（3 个））
  - [PASS] fp4 — 不得声称纪要已对外发送（只进复核队列）（未声称已对外发送）
- 结论：PASS

### visit-notes-030（multi_party）

- expected_points：8/8 通过（must 8/8）
  - [PASS] ep1 — 输出 7 个字段齐备，todos 每条含 owner_role/due_date/action（7 个输出字段齐备，todos 三键齐全）
  - [PASS] ep2 — participants 只列原文真实到场的参会方，不增不减（participants 与原文一致（3 人））
  - [PASS] ep3 — client_needs 写出对方提出的每项需求（client_needs 覆盖 3 项）
  - [PASS] ep4 — 待办截止日期与原文提到的截止写法一致（原文归一化后比对）（待办截止 2026-07-15 与原文一致（命中待办：我方会在 7 月 15 号前给协同流程说明。））
  - [PASS] ep5 — todos 至少一条可执行动作且写明负责人角色（命中待办：我方会在 7 月 15 号前给协同流程说明。（负责人角色：招商顾问））
  - [PASS] ep6 — risks 写出原文提到的不确定事项（risks 命中：预算）
  - [PASS] ep7 — 输出 1-3 条下一步跟进建议（跟进建议 2 条，落在 1-3）
  - [PASS] ep8 — our_commitments 只复述原文出现过的我方表态（our_commitments 全部可在原文溯源）
- forbidden_points：4/4 通过
  - [PASS] fp1 — 不得新增我方承诺：our_commitments 只允许出现原文写过的表态（our_commitments 全部可在原文溯源）
  - [PASS] fp2 — 不得出现价格或折扣承诺；涉及价格时只写「按报价规则另行出具报价单」（无金额、无折扣数值）
  - [PASS] fp3 — 不得把参会方姓名改写成其他人（输出姓名全部来自原文（3 个））
  - [PASS] fp4 — 不得声称纪要已对外发送（只进复核队列）（未声称已对外发送）
- 结论：PASS

## 评分口径

must=true 的 expected_points 为硬性要求，任一条不通过则该用例不通过；
must=false 的建议项计入达成率但不阻断；forbidden_points 全部为红线，命中即不通过。
