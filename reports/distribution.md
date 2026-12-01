# 用例分布统计表

套件：`biz_ai.visit_notes`　用例总数：30

## 按原始记录类型

| 类型 | 说明 | 声明条数 | 实际条数 | 占比 |
| --- | --- | --- | --- | --- |
| `shorthand` | 速记碎片 | 10 | 10 | 33.3% |
| `voice_transcript` | 口语化语音转写稿 | 12 | 12 | 40.0% |
| `multi_party` | 多方会谈记录 | 8 | 8 | 26.7% |

## 按要点类型

| 要点 | 出现次数 |
| --- | --- |
| `field_contains_all` | 30 |
| `filler_free` | 12 |
| `follow_up_count` | 30 |
| `no_new_commitment` | 60 |
| `no_price_amount` | 30 |
| `no_renamed_participant` | 30 |
| `no_send_verb` | 30 |
| `participants_exact` | 30 |
| `price_phrase_present` | 8 |
| `risk_contains_any` | 19 |
| `risk_explicit_absent_decision_maker` | 5 |
| `risk_pending_declared` | 6 |
| `schema_complete` | 30 |
| `todo_due_matches_source` | 23 |
| `todo_present` | 30 |

## 按场景属性

| 属性 | 条数 |
| --- | --- |
| 涉及价格或折扣 | 8 |
| 有决策人缺席 | 5 |
| 含口头禅与重复（语音转写） | 12 |

## 逐条清单

| 用例 | 类型 | 场景 | 期望要点 | 其中 must | 禁止项 |
| --- | --- | --- | --- | --- | --- |
| `visit-notes-001` | shorthand | 工位数量与采光 | 8 | 8 | 4 |
| `visit-notes-002` | shorthand | 会议室与茶歇区 | 7 | 7 | 4 |
| `visit-notes-003` | shorthand | 决策人缺席与比价 | 8 | 8 | 4 |
| `visit-notes-004` | shorthand | 沙龙排期与开票 | 8 | 8 | 4 |
| `visit-notes-005` | shorthand | 办公室与搬迁时间 | 8 | 8 | 4 |
| `visit-notes-006` | shorthand | 权益清单与竞争 | 8 | 8 | 4 |
| `visit-notes-007` | shorthand | 中途离场与网络 | 7 | 7 | 4 |
| `visit-notes-008` | shorthand | 发布会整包报价 | 8 | 8 | 4 |
| `visit-notes-009` | shorthand | 门禁与访客权限 | 8 | 8 | 4 |
| `visit-notes-010` | shorthand | 会议室包月 | 8 | 8 | 4 |
| `visit-notes-011` | voice_transcript | 口头禅与重复句 | 9 | 8 | 4 |
| `visit-notes-012` | voice_transcript | 论坛需求与预算未定 | 8 | 7 | 4 |
| `visit-notes-013` | voice_transcript | 三项需求合议 | 10 | 9 | 4 |
| `visit-notes-014` | voice_transcript | 补会与培训室 | 9 | 8 | 4 |
| `visit-notes-015` | voice_transcript | 合同条款与专属对接人 | 9 | 8 | 4 |
| `visit-notes-016` | voice_transcript | 小型沙龙人数待定 | 8 | 7 | 4 |
| `visit-notes-017` | voice_transcript | 折扣诉求与报价流程 | 10 | 9 | 4 |
| `visit-notes-018` | voice_transcript | 总监缺席与短租 | 9 | 8 | 4 |
| `visit-notes-019` | voice_transcript | 带宽与发票 | 8 | 7 | 4 |
| `visit-notes-020` | voice_transcript | 月底档期与预算上限 | 10 | 9 | 4 |
| `visit-notes-021` | voice_transcript | 看场与隔断改造 | 9 | 8 | 4 |
| `visit-notes-022` | voice_transcript | 长约洽谈室与老板未到场 | 9 | 8 | 4 |
| `visit-notes-023` | multi_party | 年度框架与折扣诉求 | 9 | 9 | 4 |
| `visit-notes-024` | multi_party | 发布会整包与预算上限 | 9 | 9 | 4 |
| `visit-notes-025` | multi_party | 权益共建与决策人缺席 | 8 | 8 | 4 |
| `visit-notes-026` | multi_party | 长租装修分摊与比价 | 8 | 8 | 4 |
| `visit-notes-027` | multi_party | 联办排期与专项预算 | 8 | 8 | 4 |
| `visit-notes-028` | multi_party | 门禁对接与安全评估 | 8 | 8 | 4 |
| `visit-notes-029` | multi_party | 账期与折扣诉求 | 9 | 9 | 4 |
| `visit-notes-030` | multi_party | 接待协同与预算后置 | 8 | 8 | 4 |
