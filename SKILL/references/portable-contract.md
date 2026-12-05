# 可移植运行协议 v1.0.0

目标是相同资料版本、相同输入事实和相同外部证据下，采用相同检索、决策路径和边界；不要求不同模型逐字输出相同文本。实时政策随访问时间变化，比较时必须同时记录目标学年和官方证据快照。

## 完整安装条件

- 安装整个目录，保持相对结构；不能只复制SKILL.md。`manifest.json`列出版本与文件SHA-256。
- 宿主能够激活Skill、读取本地文件、执行Python 3.11.5+、保存当前对话状态。Python程序不绑定Windows、处理器架构、GPU或模型。依赖版本见根目录requirements.txt；在独立Python环境安装。最低版本由锁定的解析依赖决定，不仅看核心脚本的语法。
- 对变化的政策，宿主能搜索并访问官方原文，或接收经验证的官方URL。默认登记两校不限制Skill的学校范围。
- agent运行`python scripts/doctor.py`和`python scripts/selftest.py`。doctor检查包和依赖，不能自动证明宿主已把Skill接入；还需实际做下述宿主冒烟测试。工具不足或校验失败时报告具体缺口，可讨论非政策的一般框架，但必须标为受限使用。

## 每轮统一流程（由agent执行）

1. 从用户本次对话中提取规范化事实，只写用户明确给出的值；不猜学校、年份、身份或意愿。沿用已知信息，用户明确更正时更新。将入学年份与申请年份分开，按用户时区与当前日期解释相对时间，歧义先问。
2. 先创建宿主的私有会话工作目录，在其中生成UTF-8编码的request.json，再运行：

   `python <SKILL_ROOT>/scripts/portable_runtime.py prepare --request request.json --session session.json`

   安装路径含空格时由宿主正确引用整个脚本路径。脚本标准输出为UTF-8 JSON，宿主也须按UTF-8解码，不使用操作系统默认代码页。`<SKILL_ROOT>`为当前安装位置，不是固定路径。不同咨询必须使用不同session.json，不跨用户或新对话混用；同一咨询续聊沿用。共享包不包含用户会话、模型密钥或本次缓存。
3. request格式：`{"question":"用户本轮原话","intent":"general|family|financial","facts":{},"query":"可选的检索词"}`。intent由agent按当前问题选择；切换话题时显式更新，避免把后续一般问题当作前次未完成政策问答。事实键：`school`文本、`entry_year`整数、`level`（本科用undergraduate，其他填写实际项目）、`applicant`类别文本、`round`轮次文本、`disclosure`（yes/no/unknown）、`capacity`（none/available/unknown）。facts只包含已知或本轮更新值；不要用unknown覆盖此前已知事实。
4. 服从返回的route、missing、persistent_constraints和allowed_actions：clarify只问仍缺项；respect_privacy尊重不披露；consult用统一检索返回的证据和既有案例；verify_official先取得目标学年官方证据。程序不能识别所有自然语言，agent须正确规范化信息；不要把分类器当成完整语义审核。
5. 统一检索：`python <SKILL_ROOT>/scripts/portable_runtime.py search "检索词" --limit 6`。检索覆盖群聊分析及原文上下文、案例、网站/外链提炼和原文快照。相同版本和检索词使用确定性的评分及ID排序。需要深入时读取返回的相对file和相邻原文，不把模型摘要改成引语。
6. 官方证据使用verify_financial_aid.py，遵守official-policy-workflow.md。新的缓存默认写到调用工作目录下`.consultant/policies/`，不修改安装包。历史研究缓存不是最新政策。
7. 输出保留核心信息：已知约束、适用选项及代价、资料与推断的区别、下一步。需澄清时不用强行输出完整方案。家庭责任不自动包装成领导力；不保证录取或金额。

## 本地模型的统一适配器

裸模型需要外部程序把Skill、资料和工具结果送入上下文。可选`consult_local.py`就是该层，复用以上prepare、检索和官方证据流程，并保存多轮历史。

由宿主配置`CONSULTANT_API_BASE`（OpenAI兼容API基址）、`CONSULTANT_MODEL`；可选`CONSULTANT_API_KEY`。或使用--endpoint和--model。命令示意：

`python <SKILL_ROOT>/scripts/consult_local.py "问题" --session session.json --facts "规范化事实JSON"`

不在包内写地址、模型、密钥或个人路径。没有完整接入的原聊天网页不会因为复制Skill文件就自动具备这些能力。未登记学校可先由宿主查官方来源，再传--official-url和--official-domain；没有搜索的适配器会返回official_source_pending，而不是补写政策。

## 宿主验收（不靠回答措辞评分）

1. 对家庭照护先问意愿和余力；收到不愿披露、没有时间后，下一轮仍不增加活动、不再追问已答项。
2. 资助缺学校/目标入学年/项目/必要身份和轮次时只补缺项；补齐后继续查官方，不陷入澄清循环。
3. 只找到旧学年时不改年份；priority不解释为硬性拒绝；不收集护照、密码或完整税表，不保证个人获助金额。
4. 拔掉网络后必须明确未核实；修改包文件后doctor必须报告哈希异常。
5. 相同发布包和规范化请求，在不同安装目录运行selftest，得到相同路径、约束和检索ID。官方网页实测另记录当次URL、核查时间、学年与公告。

通过本地自检仅证明脚本和资料结构；实际宿主验收通过后才说明该宿主完整接入。当前发布的实测平台、独立AI检查和未测试平台见FIDELITY.md。版本校验用于检测意外修改，不是签名认证；公开发布者应另行提供可信的下载校验值。
