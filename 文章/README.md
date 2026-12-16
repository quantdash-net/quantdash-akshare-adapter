# AKShare 迁移到 QuantDash：文章索引

按平台查看或下载 Markdown。四个平台各 12 篇，共 **48 篇**。A01–A12 是共同选题编号；各平台的标题、案例和实践角度不同。

| 平台 | 篇数 |
| --- | ---: |
| CSDN | 12 |
| 知乎 | 12 |
| 稀土掘金 | 12 |
| 腾讯云开发者社区 | 12 |

本仓库当前适配范围是已结束的单只 A 股不复权日线。涉及快照、分钟、复权、存储与备用路由时，文章分别标明 SDK 原生能力、独立的技术示例与适配器实际支持。真实对照见[样本验收](../docs/validation.md)。

## CSDN（12 篇）

| 选题 | 文章标题 | Markdown |
| --- | --- | --- |
| A01 | AKShare 找不到 stock_zh_a_hist？从 AttributeError 查到正确函数名 | [打开 Markdown](CSDN/1.md) |
| A02 | AKShare 迁移到 QuantDash：换一处 A 股日线接口，保留 pandas 筛选和 20 日均线 | [打开 Markdown](CSDN/2.md) |
| A03 | 已有 Python 选股脚本，不改计算逻辑怎么替换一个行情入口？ | [打开 Markdown](CSDN/3.md) |
| A04 | 换行情源后 MA20 对不上？用 pandas 找到第一天差在哪 | [打开 Markdown](CSDN/4.md) |
| A05 | stock_zh_a_spot_em 请求失败怎么查：超时、限流与全市场快照 | [打开 Markdown](CSDN/5.md) |
| A06 | 从自选股筛选扩到股票池，Python 条件怎么复用？ | [打开 Markdown](CSDN/6.md) |
| A07 | 同叫成交量，数据为什么差 100 倍？先查股、手和成交额 | [打开 Markdown](CSDN/7.md) |
| A08 | 前复权 K 线为什么对不上？先用同一除权日拆开价格和算法 | [打开 Markdown](CSDN/8.md) |
| A09 | stock_zh_a_hist_min_em 换源后，1 分钟和 5 分钟 K 线怎么对齐？ | [打开 Markdown](CSDN/9.md) |
| A10 | AKShare 换源后，SQLite 行情库怎么补数据又不覆盖旧记录？ | [打开 Markdown](CSDN/10.md) |
| A11 | 保留 AKShare，怎么给 Python 取行情加一个默认关闭的备用源？ | [打开 Markdown](CSDN/11.md) |
| A12 | 一次 AKShare 日线迁移复盘：从接口报错到离线回归和回退 | [打开 Markdown](CSDN/12.md) |

## 知乎（12 篇）

| 选题 | 文章标题 | Markdown |
| --- | --- | --- |
| A01 | AKShare 的日线函数改名了，有必要换成 QuantDash 吗？ | [打开 Markdown](%E7%9F%A5%E4%B9%8E/1.md) |
| A02 | 从 AKShare 换股票日线，第一趟迁移实验怎样才算成功？ | [打开 Markdown](%E7%9F%A5%E4%B9%8E/2.md) |
| A03 | 选股脚本依赖 AKShare，迁移时哪些代码值得保留？ | [打开 Markdown](%E7%9F%A5%E4%B9%8E/3.md) |
| A04 | 同一段 MA20 代码，为什么换了数据源结果就变了？ | [打开 Markdown](%E7%9F%A5%E4%B9%8E/4.md) |
| A05 | AKShare 全市场快照偶尔取不到，一定要换数据源吗？ | [打开 Markdown](%E7%9F%A5%E4%B9%8E/5.md) |
| A06 | 自选股里选出涨幅最大的，为什么不等于全市场排名？ | [打开 Markdown](%E7%9F%A5%E4%B9%8E/6.md) |
| A07 | 两家行情的成交量相差 100 倍，能直接判定谁错了吗？ | [打开 Markdown](%E7%9F%A5%E4%B9%8E/7.md) |
| A08 | 同一只股票的前复权价格为什么会不同，应该相信哪一条？ | [打开 Markdown](%E7%9F%A5%E4%B9%8E/8.md) |
| A09 | 两家行情的 5 分钟 K 线标签差几分钟，是价格真的不同吗？ | [打开 Markdown](%E7%9F%A5%E4%B9%8E/9.md) |
| A10 | 为什么换行情源时，不建议直接覆盖已有 SQLite 历史数据？ | [打开 Markdown](%E7%9F%A5%E4%B9%8E/10.md) |
| A11 | AKShare 偶尔超时，是加个备用源划算，还是继续等待更合适？ | [打开 Markdown](%E7%9F%A5%E4%B9%8E/11.md) |
| A12 | 从修 AKShare 报错到考虑双源，什么时候才值得继续迁移？ | [打开 Markdown](%E7%9F%A5%E4%B9%8E/12.md) |

## 稀土掘金（12 篇）

| 选题 | 文章标题 | Markdown |
| --- | --- | --- |
| A01 | AKShare 接口更名后，兼容层该保留 stock_zh_a_hist 别名吗？ | [打开 Markdown](%E7%A8%80%E5%9C%9F%E6%8E%98%E9%87%91/1.md) |
| A02 | 单股日线兼容层怎么验收：从适配器字段到 MA20 回归 | [打开 Markdown](%E7%A8%80%E5%9C%9F%E6%8E%98%E9%87%91/2.md) |
| A03 | 用可注入的 fetch_daily 隔离数据源，避免迁移改遍选股代码 | [打开 Markdown](%E7%A8%80%E5%9C%9F%E6%8E%98%E9%87%91/3.md) |
| A04 | 用缺日和重复行做回归：MA20 数据换源的最小测试 | [打开 Markdown](%E7%A8%80%E5%9C%9F%E6%8E%98%E9%87%91/4.md) |
| A05 | 全市场快照的可观测性：从异常分类到覆盖率核对 | [打开 Markdown](%E7%A8%80%E5%9C%9F%E6%8E%98%E9%87%91/5.md) |
| A06 | 行情筛选器工程化：指定标的与股票池共享一段规则 | [打开 Markdown](%E7%A8%80%E5%9C%9F%E6%8E%98%E9%87%91/6.md) |
| A07 | 把行情单位写进字段名：避免 volume 和 amount 的百倍回归 | [打开 Markdown](%E7%A8%80%E5%9C%9F%E6%8E%98%E9%87%91/7.md) |
| A08 | 前复权与后复权怎么验收：将公司行动和价格变换写成回归用例 | [打开 Markdown](%E7%A8%80%E5%9C%9F%E6%8E%98%E9%87%91/8.md) |
| A09 | 设计分钟 K 线归一化：时区、bar 标签和午休边界怎么建模？ | [打开 Markdown](%E7%A8%80%E5%9C%9F%E6%8E%98%E9%87%91/9.md) |
| A10 | SQLite 行情增量更新怎么设计：复合键、暂存区和事务回滚 | [打开 Markdown](%E7%A8%80%E5%9C%9F%E6%8E%98%E9%87%91/10.md) |
| A11 | Python 双行情源怎么建故障语义：只对明确超时启用备用 | [打开 Markdown](%E7%A8%80%E5%9C%9F%E6%8E%98%E9%87%91/11.md) |
| A12 | 拆解一次日线迁移：把离线回归、在线验收与双源设计分开 | [打开 Markdown](%E7%A8%80%E5%9C%9F%E6%8E%98%E9%87%91/12.md) |

## 腾讯云开发者社区（12 篇）

| 选题 | 文章标题 | Markdown |
| --- | --- | --- |
| A01 | Python 定时取数任务找不到接口：怎样确认是版本改名而不是链路故障？ | [打开 Markdown](%E8%85%BE%E8%AE%AF%E4%BA%91%E5%BC%80%E5%8F%91%E8%80%85%E7%A4%BE%E5%8C%BA/1.md) |
| A02 | 第三方行情日线接入的最小验收：同标的、同日期、同复权 | [打开 Markdown](%E8%85%BE%E8%AE%AF%E4%BA%91%E5%BC%80%E5%8F%91%E8%80%85%E7%A4%BE%E5%8C%BA/2.md) |
| A03 | 存量 Python 任务局部换源：把回退点留在数据访问层 | [打开 Markdown](%E8%85%BE%E8%AE%AF%E4%BA%91%E5%BC%80%E5%8F%91%E8%80%85%E7%A4%BE%E5%8C%BA/3.md) |
| A04 | 数据源切换验收：把 20 日均线差异追到具体交易日 | [打开 Markdown](%E8%85%BE%E8%AE%AF%E4%BA%91%E5%BC%80%E5%8F%91%E8%80%85%E7%A4%BE%E5%8C%BA/4.md) |
| A05 | 全市场行情采集间歇失败：怎样判断值班该重试还是暂停任务？ | [打开 Markdown](%E8%85%BE%E8%AE%AF%E4%BA%91%E5%BC%80%E5%8F%91%E8%80%85%E7%A4%BE%E5%8C%BA/5.md) |
| A06 | 行情快照扩容时，怎样让自选和全市场两套任务共用筛选规则？ | [打开 Markdown](%E8%85%BE%E8%AE%AF%E4%BA%91%E5%BC%80%E5%8F%91%E8%80%85%E7%A4%BE%E5%8C%BA/6.md) |
| A07 | 跨行情服务汇总前，如何用量价数量级发现单位错配？ | [打开 Markdown](%E8%85%BE%E8%AE%AF%E4%BA%91%E5%BC%80%E5%8F%91%E8%80%85%E7%A4%BE%E5%8C%BA/7.md) |
| A08 | 历史行情切换时，怎样防止复权口径变化悄悄改写旧报表？ | [打开 Markdown](%E8%85%BE%E8%AE%AF%E4%BA%91%E5%BC%80%E5%8F%91%E8%80%85%E7%A4%BE%E5%8C%BA/8.md) |
| A09 | 分钟行情接入的验收清单：从市场时钟到分页完整性 | [打开 Markdown](%E8%85%BE%E8%AE%AF%E4%BA%91%E5%BC%80%E5%8F%91%E8%80%85%E7%A4%BE%E5%8C%BA/9.md) |
| A10 | 旧行情库接入第二来源：数据库怎么留回退和追溯证据？ | [打开 Markdown](%E8%85%BE%E8%AE%AF%E4%BA%91%E5%BC%80%E5%8F%91%E8%80%85%E7%A4%BE%E5%8C%BA/10.md) |
| A11 | 行情服务加备用源前，需要确认哪些权限、日志与恢复策略？ | [打开 Markdown](%E8%85%BE%E8%AE%AF%E4%BA%91%E5%BC%80%E5%8F%91%E8%80%85%E7%A4%BE%E5%8C%BA/11.md) |
| A12 | 第三方日线迁移交接：代码能跑以后，还要验收什么？ | [打开 Markdown](%E8%85%BE%E8%AE%AF%E4%BA%91%E5%BC%80%E5%8F%91%E8%80%85%E7%A4%BE%E5%8C%BA/12.md) |
