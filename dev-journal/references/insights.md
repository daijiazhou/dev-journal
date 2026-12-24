# 从产物提炼个人收获

示例均为虚构。AI 在当前上下文中分析，脚本只校验和保存结构化摘要。不要复制完整对话、真实客户数据或密钥。

## 同一产物，针对不同问题选择重点

假设用户要求断网不丢订单。最初只保存了草稿，用户又追问服务端保存后丢失响应怎么办，最终加入了重试标识。以下 JSON 作为一次 add 的标准输入，实际使用时生成新的随机 key。

```json
{
  "key":"example-order-1",
  "what":"订单提交支持断网重试",
  "why":"本地草稿只能防止输入丢失，用户指出响应丢失后可能重复下单",
  "expect":"重试同一笔只生成一条，主动新建另一笔仍能成功",
  "check":"模拟响应丢失后重试，再用相同内容新建订单",
  "actual":"重试用例只生成一条，新建场景尚未测试",
  "state":"部分符合",
  "evidence":"模拟用例 R1 及订单列表",
  "open":"验证相同内容的两笔独立订单",
  "insights":[{
    "topic":"幂等性",
    "basis":"R1 中重试沿用请求标识，服务端识别后只创建了一笔订单",
    "learn":"没收到响应时服务端可能已经成功，按操作标识识别重试可以避免重复写入",
    "caution":"仅按订单内容去重可能误拦两笔相同的真实订单",
    "next":"给 AI 两组验收用例，同标识重试应留一笔，不同标识同内容应留两笔"
  }]
}
```

若用户关注需求设计，优先提炼“把没有收到结果与操作失败分开验收”，肯定用户追问带来的新用例。若关注技术实现，再解释服务端如何区分两次操作，未检查并发机制时不要断言并发安全。若只有原型，明确是设计意图。单纯改色且没有新取舍时无需收获。

## 后续更新

- `insights` 只读返回当前项目有效结果。按 `insights 幂等性` 或 `insights '#12'` 过滤，ref 为原事项，source 为提供依据的日志编号。用 search 查历史转折。familiar 只读查看需要少讲的主题。
- verify 的 insights 替换该事项的整组收获。普通复验未传则沿用，验证不符时旧建议失效，可同时写入依据新证据提炼的教训。日报保留当时的记录。周报以该周截止日为准。
- 用户在另一项工作主动应用时，可在对应收获对象里加 `"reuse":12,"application":"用户主动要求退款重试沿用同一请求标识，用例 R2 仅产生一次退款"`。12 必须是当前项目另一条有效同主题收获的原事项编号。仅 AI 复用了代码时不能写作用户已应用。
- 适合提问时，先展示产物中的收获，再问“如果退款请求超时，你会用哪两条测试来区分重试和再次退款？”尊重跳过与三问上限，用户已经解释过就别再问。

<a id="feedback"></a>
## 收获反馈 / Feedback

先运行 `insights '#12'` 找到当前项目的具体收获。假设原事项 ref 为 12，复验后有效收获的 source 为 17、topic 为“幂等性”。绑定 17 和完整主题原文。若当前项目缺少有效收获，或用户所说内容无法唯一定位，不补造。用户明确评价后用 `feedback` 从标准输入提交一个对象。每条用独立 UUID 作为 key，重试保持不变。

| 本人表达 | dimension | value | 核对方式 |
|---|---|---|---|
| 以前没想到 / 本来就知道 | novelty | new / known | 只描述这条内容 |
| 这次提醒让我提前发现了问题 / 没有帮我发现问题 | risk | caught / none | caught 必须有本人指出的具体问题，存入 note |
| 我后来用在了退款 / 暂时还没用 | reuse | applied / not_yet | applied 必须关联有效 target |
| 针对某项明确表示无法判断 | 上述一项 | unclear | 无回应时不写 |
| 撤回其中一项反馈 | 原 dimension | withdraw | 更新当前汇总，保留历史，不作物理删除 |

三种不同表达的输入示例，每次只写用户确实表达的部分。

```json
{"key":"example-a","source":17,"topic":"幂等性","dimension":"novelty","value":"known"}
```

```json
{"key":"example-b","source":17,"topic":"幂等性","dimension":"risk","value":"caught","note":"补测相同商品的新购后，发现按内容去重会误拦第二笔订单。"}
```

```json
{"key":"example-c","source":17,"topic":"幂等性","dimension":"reuse","value":"applied","target":24}
```

最后一例要求另一事项的有效收获 source 为 24、reuse 为 12、reuse_source 为 17，且有同主题的 application。只说“下次想试试”、仅由 AI 应用、或无法核实的跨项目引用都不足以确认。已有真实复用产物而缺少日志时，在获准记录的工作流里先按实际情况用 add 或 verify 记录该成果，避免重复创建事项。没有依据时不补写。

note 仅存脱敏摘要，最多 240 字，不存整段对话。更正时用新 key 重新提交对应维度。写入失败时不要声称已记录。单条反馈不会修改长期偏好或问答草稿。

`impact --days 28` 聚合区间内新增的有效收获，以及区间内收到新反馈的更早收获。每条收获在每个维度只看截至截止日的最后一项反馈。原收获被替换或推翻后旧反馈不继承，目标复用失效后撤下相关确认。多次应用的不同目标请看 dashboard 的实际复用明细。用 `impact --history` 核对区间内的原始反馈版本，不把历史版本当有效结果。跨项目需明确要求后加 `--all-projects`。

In English, distinguish novelty, a risk the user spotted thanks to a warning, and confirmed reuse. Record only explicit feedback with an unambiguous source. Ask at most one grounded question at a time during an existing reflection. Use the same three-question limit. No response means unknown.
