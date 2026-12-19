# QuantDash · AKShare 迁移工具

<!-- profile-summary: 扫描 AKShare 调用、迁移多市场行情并对照前复权价格与成交量 -->
<!-- 项目功能变更时，同步核对并更新上方的主页简介。 -->

[兼容矩阵](docs/matrix.md) · [使用个人 Key](https://quantdash.net/auth/register/?utm_source=github&utm_campaign=adapter) · [数据权限](https://quantdash.net/pricing/)

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/quantdash-net/quantdash-akshare-adapter/blob/main/examples/akshare-scan.ipynb)

[浏览扫描示例](examples/akshare-scan.ipynb) · 在 Colab 顺序运行两格，查看三处 AKShare 调用中哪些可以对照迁移、哪些应保留。无需行情 Key。示例只处理内置代码，私有项目请在本机扫描。

## 在原项目里试扫一次

本机安装 [uv](https://docs.astral.sh/uv/) 后，进入自己的 Python 项目目录运行。首次联网下载工具及依赖，扫描无需 API Key，源码保留在本地。

```bash
uvx --from git+https://github.com/quantdash-net/quantdash-akshare-adapter.git@b35e6b4955c37e14be130a5cbf691cd20d7e1abb quantdash-migrate scan .
```

看到 `stock_zh_a_hist_em → history` 时，先比对相同日期的复权口径、列名和成交量单位。零输出仅代表未命中已支持的调用。需要辅助核对，可安装 [AKShare 迁移 Skill](https://github.com/quantdash-net/quantdash-skills/tree/main/skills/akshare-migration)，再让 Agent 整理迁移清单。

## 本地开发与真实取数

先在仓库根目录安装，再检查哪些调用值得迁移。扫描只解析本机 Python 文件，不执行项目或上传源码。输出 JSON 行，涵盖常见别名和直接导入，不解析动态调用。未识别接口请保留原实现。

```bash
python -m pip install '.[live]'
quantdash-migrate scan ./examples
python -m unittest discover -s tests
```

扩展接口示例，需在进程环境配置自己的 QUANTDASH_API_KEY。旧版六列接口继续严格拒绝复权，请按需改用 history。

```python
from datetime import date, timedelta
import quantdash_akshare as q
end = date.today() - timedelta(days=2)
period = dict(start_date=end-timedelta(days=30), end_date=end)
bars = q.history("600519", adjust="qfq", **period)
print(bars.tail(), bars.attrs)
hk = q.stock_hk_hist("00700", **period)
us = q.stock_us_hist("AAPL", **period)
etf = q.fund_etf_hist_em("510300", **period)
minutes = q.stock_zh_a_hist_min_em("600519", period="5", **period)
snapshot = q.stock_zh_a_spot_em()
```

版本 0.2.0.dev0，提供源码安装，未在 PyPI 发布。跨市场需相应权限。新功能的单位、覆盖和等价性需用自己的获权样本核验。下文保留原始严格入口的验证步骤。

## 原始日线接口

原始严格入口只验证把一处 AKShare A 股取数调用迁到 QuantDash，保留消费「日期、股票代码、开盘、收盘、最高、最低」的 pandas 逻辑。不替代完整 AKShare，也不是 AKShare 官方仓库。[样本验证报告](docs/validation.md)区分已验证与未验证范围。

## 从干净环境开始

新环境推荐 Python 3.12。包要求 Python 3.9 或以上；[离线矩阵](docs/compatibility.md)覆盖 Ubuntu 24.04 和 Windows Server 2025 上的 3.9、3.12。3.9 仅保留给旧脚本。在本项目目录运行：

```bash
python -m pip install .
python examples/offline_demo.py
```

离线例子使用合成数据，没有 API Key，也不调用网络；终端不能显示中文时会打印同样数据的英文摘要。安装依赖本身可需要联网。

## 迁移一处调用

安装在线依赖：`python -m pip install '.[live]'`。从自己的密钥管理器仅注入 `QUANTDASH_API_KEY` 到测试或运行进程，不要写到代码、仓库、示例或 Issue。

```python
import quantdash_akshare as qak
from datetime import date, timedelta
end = date.today() - timedelta(days=2)
period = dict(start_date=end-timedelta(days=60))

df = qak.stock_zh_a_hist_em(
    "600519", period="daily", start_date=period["start_date"].strftime("%Y%m%d"),
    end_date=end.strftime("%Y%m%d"), adjust="",
)
moving_average = df["收盘"].rolling(20).mean()
```

已有代码仅因 `stock_zh_a_hist` 改名而报错，先按 [AKShare 官方更新日志](https://akshare.akfamily.xyz/changelog.html) 改用 `ak.stock_zh_a_hist_em`，不需要更换数据源。需要迁移时只改目标调用；其余 `ak` 调用不变。适配器兼容这两个函数名。回滚是切回原 `ak` 调用和原锁定依赖，兼容层不会写入数据库。

## 验证

- 当前仅支持指定日期范围内的单只 A 股不复权日线；最宽 366 自然日，不含上海时区当日或未来。不保证业务上存在每一天的 K 线。
- 代码必须是字符串，可加符合代码段的沪深京后缀；未验证的代码段、其他市场、周/月线、复权、分钟、快照、双源、成交量/额、换手率等都不在合同内。
- 离线回归：`python -m unittest discover -s tests -v`。
- 实盘数据验证（不下单）：安装 `.[compare]`，从密钥管理器注入 Key，再运行 `python examples/validate_live.py`。只有成功退出才算实测通过；只打印汇总。免费套餐和历史窗口须用真实账户核验。
- `python examples/daily_free.py` 是成功取数的最小验证。没有 Key、套餐权限不足、或返回空表，均不会报成功。

## 可选验收

在可信环境运行 python examples/verify_markets.py，或由维护者在 main 手动触发 Read-only market verification。仅使用 QUANTDASH_API_KEY 消耗极小样本及一次标的池调用额度，日志只含标签、计数或错误类型。不要把 Key 写入配置文件或发到 Issue。检查返回结构并不证明两家单位一致。

## 迁移前先核对成交量和复权口径

安装 `python -m pip install '.[compare]'`，设置个人 Key 后运行

```sh
python examples/check_qfq.py 2026-12-11 2026-12-17 --source tx
```

2026-12-18 实测（AKShare 1.20.81，项目 compare 依赖锁定 1.20.78）。600519 的 `stock_zh_a_hist_tx` 与 QuantDash 适配器 `history(adjust="qfq")` 共有 5 个交易日，双方均无独有日期。开、高、低、收最大绝对价差依次为 0.451725、0.791196、0.355725、0.507936 元。腾讯源 volume 每天均为适配器成交量的 100 倍，与股、手换算相符。只对本样本成立，切换来源时先核对单位和复权算法，再重算阈值。前复权结果可能随除权和数据修订变化。

可另选 `--source em` 对照东方财富源。本轮该源多次返回非 JSON，未完成全量对照。脚本只打印差异摘要，退出码 0 表示所选来源完成比较，仍需判断差异是否可接受。

## 许可与数据权限

本仓库的代码和配套文档采用 [MIT 许可证](LICENSE)。允许商用、修改和再分发，复制全部或实质部分时请保留版权和许可声明。第三方依赖遵循各自许可。

行情、API 访问权限和品牌使用权不在代码授权范围内。使用个人凭据并遵守数据提供方的条款。向第三方展示、转发或销售行情前，请单独确认相应数据授权。
