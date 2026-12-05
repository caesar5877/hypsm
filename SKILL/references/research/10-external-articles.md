# 外链文字资料采集与选读笔记

日期：2026-12-02。按网站直接链接采集一层公开文字网页，不递归爬外站；未调用本机模型。本笔记是对8份选定正文的来源核对，不是对全部29份正文的逐条精读。全部可获取正文已交主流水线作分段提炼。

## 范围和结果

链接盘点94项中，51项属于非媒体、非PDF、非Google Drive的一层外链。取得29份正文（575,845字符）；12项正常公开请求未能获取；9项排除（网站模板、测速、零售购书页及Nuwa明确不作为来源的微信公众号文章）；1项为学校首页导航，未取得足够正文。

完整逐条结果在 `articles-manifest.json`，含原网址、最终跳转网址、标题、来源网站、时间、状态、正文路径、内容哈希和失败/排除原因。`articles-complete.json` 是最终清单发布标记；媒体及PDF由主代理另行处理。

没有绕过登录、付费、验证码或反爬门槛。HTTP旧链接仅正常改用同站HTTPS；403、连接失败和超时均保留为不可获取项。没有购买书籍或把零售页当成书的正文。

## 选读后的可执行检查点

### 1. 先分清学校教育宗旨和招生规则

A012（Harvard Mission, Vision, & History）讨论博雅教育、智识与社会转化、个人价值和服务社会。可以用于理解学校教育取向，不能据此还原招生打分、预测录取概率或推断必须拥有某类头衔。

### 2. 比较项目训练过程，而非只比较名气

A013 RSI 说明学生经历文献阅读、研究计划、研究执行以及口头和书面报告；A016 Garcia 描述正式教学与独立研究，并可在学年继续导师项目。对照学生能力和时间安排时，应问能否完成具体研究流程、是否有导师支持、是否需要后续投入。项目对过往成果的介绍不是参加者必然取得成果的证明。

A013页面抓取时含2027届报名信息，A016未见清楚届次。资格、期限、费用等必须按届次再核实。

### 3. 讨论数学营时，同时检查准备程度、学习方式和冲突承诺

A014 SUMaC 说明纯数学拓展、证明和课外问题集等较高负荷，以及线上和住宿的不同活动方式。该页明说课程不授学分或成绩，并有全程出席要求；不应将它表述为一个拿分、补课或“入大学敲门砖”的服务。

可执行比较：学生是否真正愿意学习抽象数学；能否承担课外习题负荷；线上或住宿方式是否合适；已有活动是否与强制出席冲突。页面有2027日期，未来必须重核。

### 4. 研究实习不等于学科补课

A015 UCSD REHS 将项目描述为参与既有研究、提出假设、计算实验、组会与科学海报。页面明确不是AP生物或化学补习。应先核对年龄、地区、项目先修、出勤与海报展示要求，再看是否符合学生兴趣。

该页写的是2026项目且申请已关闭，不能将其日期和价格当作下一届现行要求。页面给出的校友专业/大学去向统计是项目的观察数据，不证明项目导致录取，也未在本次核验样本定义和反事实。

### 5. 领导力项目要看学习产出和选择性，不等同本科录取捷径

A019 Wharton LBW 的可比较项目产出包括案例分析、商业框架、小组合作、公司分析报告和展示。项目页面明确说参加不保证获Penn录取。

时间一致性警示：主文列2027日期和申请信息，但底部仍有“Summer 2024 applications are now closed”的残留。不要把网页所有段落自动当作同一届准确政策；应在实际申请前核实对应届次。

### 6. 首页只是入口，不能替代完整资格与费用页

A020 YYGS 首页说明两周跨学科与国际同伴学习，并列2027日程；A021 SSP 首页说明密集研究、科学好奇心、合作和住宿体验。它们能帮助比较教育模式，但当前单页正文不足以确认完整资格、费用、资助或录取细节。此任务按一层外链采集，不为补足资料无限递归外站。

## 已读原文的短摘录（逐字校验）

- A012：`educate the citizens and citizen-leaders for our society` — [保存正文](../external/sources/A012.txt)，来源 https://college.harvard.edu/about/mission-vision-history
- A013：`Participants experience the entire research cycle from start to finish.` — [保存正文](../external/sources/A013.txt)，来源 https://www.cee.org/programs/research-science-institute
- A014：`SUMaC courses are not for credit or grade` — [保存正文](../external/sources/A014.txt)，来源 https://sumac.spcs.stanford.edu/
- A015：`The REHS program is not a tutoring program.` — [保存正文](../external/sources/A015.txt)，来源 https://education.sdsc.edu/studenttech/rehs/
- A016：`formal instruction with independent research` — [保存正文](../external/sources/A016.txt)，来源 https://www.stonybrook.edu/garcia/summer-program/program-description.html
- A019：`participation in LBW does not guarantee admission into Penn` — [保存正文](../external/sources/A019.txt)，来源 https://globalyouth.wharton.upenn.edu/programs-courses/leadership-in-the-business-world/
- A020：`one interdisciplinary, two-week session` — [保存正文](../external/sources/A020.txt)，来源 https://globalscholars.yale.edu/
- A021：`learning, doing, and belonging in science` — [保存正文](../external/sources/A021.txt)，来源 https://ssp.org/

## 来源等级与时效边界

- 项目或学校官方页面可说明该页面公布的宗旨、内容与当时规则；仍不是学生个体录取概率或因果依据。
- 第三方榜单和升学文章用于发现项目及观点，不能替代对应大学/项目的当年说明。
- 历史媒体报道、旧招生统计及科研综述要保留发表时间；不得把旧制度或旧数据套到现行申请。
- Wikipedia背景页只作机构背景；不据此生成教育效果结论。
- 抓取成功仅证明取得正文，不证明正文准确、完整、最新版或已经过独立研究验证。
