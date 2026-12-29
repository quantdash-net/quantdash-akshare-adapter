# QuantDash AKShare Adapter · 迁移检查

<!-- profile-summary: 在本地扫描 AKShare 调用，生成 HTML 报告并核对行情差异 -->
<!-- 项目功能变更时，同步核对并更新上方的主页简介。 -->

想把选股脚本里的行情源换成 QuantDash？在本机扫描 Python 项目，生成一份可按文件、接口和结论筛选的 **HTML 迁移报告**。无需 API Key，不执行脚本、不上传源码、不改写项目代码。

**[在线体验 AKShare Adapter](https://quantdash-akshare.caiqing020824.chatgpt.site/?from=adapter)** · [打开交互式报告](https://quantdash-akshare.caiqing020824.chatgpt.site/report/?from=adapter) · [兼容矩阵](docs/matrix.md) · [注册获取 Key](https://quantdash.net/auth/register/?utm_source=github&utm_medium=readme&utm_campaign=akshare_migration&utm_content=adapter_register)

无需登录或安装，直接在浏览器里筛选示例调用、查看行情差异、生成单股核对脚本。想试跑扫描器，也可以[在 Colab 扫描内置示例](https://colab.research.google.com/github/quantdash-net/quantdash-akshare-adapter/blob/main/examples/akshare-scan.ipynb)。

## 在原项目里试扫一次

**第一步，生成报告。** 安装 [uv](https://docs.astral.sh/uv/) 和 Git，在自己的 Python 项目根目录运行下面的命令。首次运行会联网下载工具和依赖。

```bash
uvx --from git+https://github.com/quantdash-net/quantdash-akshare-adapter.git@3b9ccddb0b2bb1bb44836c8be3aae171ee0e86b9 quantdash-migrate scan . --html
```

用浏览器打开当前目录下的 `quantdash-migration-report.html`。如果文件已存在，换个名字，例如把命令末尾改成 `--html review-2.html`。工具不会覆盖旧报告。去掉 `--html` 可在终端逐行读取 JSON。

**第二步，按报告核对参数。** [示例脚本](examples/scan_demo.py)中的三处调用都查 600519，处理方式各不相同。

| 报告标记 | 原脚本里的调用 | 建议 |
| --- | --- | --- |
| 可先对照 | `stock_zh_a_hist`，指定日期的不复权日线 | 选同一段日期，先比交易日、开高低收和 20 日均线。 |
| 需核对 | `stock_zh_a_hist`，`period="weekly"` | 适配器的日线入口不接收周线，保留原来的周期和计算逻辑。 |
| 保留原调用 | `stock_zh_a_hist_tx`，`symbol="sh600519"` | 没有可直接替换的同名入口。可用下方的腾讯源样本核对价差。 |

![AKShare 扫描示例报告，按文件与行号列出三处调用和核对建议](docs/report-preview.png)

扫描能识别常见导入别名和直接导入。示例使用固定日期，日线可对照较早的历史区间。[Colab 示例](examples/akshare-scan.ipynb)自动选择近期日期。动态调用可能漏检，零命中也要检查封装函数。无法解析的文件会单独列出。报告含相对路径与函数名，分享前请检查内容。私有代码留在本机，Colab 仅用内置示例。也可用 [AKShare 迁移 Skill](https://github.com/quantdash-net/quantdash-skills/tree/main/skills/akshare-migration) 整理清单。

## 迁移前先核对成交量和复权口径

**两边都叫前复权，结果也可能不同。** 2026 年 12 月 11 日至 17 日，600519 的腾讯源与 QuantDash 共有 5 个交易日，收盘价最大绝对差为 **0.507936 元**。这 5 天腾讯源的成交量数值每天都是 QuantDash 的 **100 倍**。若脚本按成交量筛选，先查清双方用的是股还是手，再决定阈值是否要换算。

另一组[不复权日线样本](docs/validation.md)中，沪、深、京各一只股票分别对齐了 44 根日线和 25 个 MA20 点，开高低收和 MA20 的最大绝对差均为 0。两组结果只说明各自的标的、区间和接口。换源时请用自己的样本复核。

想核对自己的股票？[在线生成单股核对脚本](https://quantdash-akshare.caiqing020824.chatgpt.site/?from=adapter#verify)，输入六位代码，选择不复权或前复权，即可下载 Python 脚本。也可在本机打开 [docs/index.html](docs/index.html)。网页不接收 Key。实际查询行情时，在本机配置个人 Key，可用同一股票的旧日线 CSV 对照交易日、价格与 MA20。

## 注册并验证一只股票

**第三步，用真实行情验证。** [注册获取个人 API Key](https://quantdash.net/auth/register/?utm_source=github&utm_medium=readme&utm_campaign=akshare_migration&utm_content=adapter_register)，已有 Key 可直接使用。请通过本机密钥管理器把 `QUANTDASH_API_KEY` 注入运行进程，不要写进脚本、Notebook、仓库或 Issue。

适配器 `0.2.0.dev0` **尚未发布到 PyPI**。在单独的 Python 环境中从源码安装，保留原项目及锁定依赖以便回滚。已下载仓库可从仓库根目录执行最后两行。

```bash
git clone https://github.com/quantdash-net/quantdash-akshare-adapter.git
cd quantdash-akshare-adapter
python -m pip install ".[live]"
python examples/daily_free.py --symbol 600519
```

成功时会看到日线条数、首尾日期和可计算的 MA20 点数。没有 Key、权限不足或数据为空时，脚本会报错。先跑通单只 A 股日线，再按需求[查看市场、分钟线和标的池权限](https://quantdash.net/pricing/?utm_source=github&utm_medium=readme&utm_campaign=akshare_migration&utm_content=adapter_pricing)。真实请求消耗账户额度，回溯范围和频率以账户为准。

### 迁移一处调用

如果只是 `stock_zh_a_hist` 函数更名导致报错，可先按 [AKShare 更新日志](https://akshare.akfamily.xyz/changelog.html) 核对版本并改用 `ak.stock_zh_a_hist_em`。要对照数据源，可用下面的调用单独生成一张表，保留原来的 pandas 计算。

```python
from datetime import date, timedelta
import quantdash_akshare as qak

end = date.today() - timedelta(days=2)
df = qak.stock_zh_a_hist_em(
    symbol="600519",
    period="daily",
    start_date=(end - timedelta(days=60)).strftime("%Y%m%d"),
    end_date=end.strftime("%Y%m%d"),
    adjust="",
)
moving_average = df["收盘"].rolling(20).mean()
```

先查两张表各自缺失的交易日，再按日期比较价格。均线要在各自的原表上计算，避免只取共同日期后掩盖缺口。核对通过后只替换目标调用，其他 `ak` 调用照旧。回滚时恢复原函数和依赖版本。适配器不会写入数据库。

### 原始日线接口

`stock_zh_a_hist_em` 和 `stock_zh_a_hist` 指向同一接口，仅输出日期、股票代码、开盘、收盘、最高、最低六列。[首版兼容范围](docs/compatibility.md)包括以下限制。

- 只查单只沪深京 A 股，代码用六位字符串，可带匹配的交易所后缀。仅接受已列出的代码段。
- 显式传入 `YYYYMMDD` 起止日期，上海时区，含首尾，最多 366 个自然日，排除当日及未来日期。实际可查区间受上游限制，可能缺少交易日。
- 仅接受 `period="daily"` 和 `adjust=""` 或 `"none"`。这个入口没有周月线、分钟线、复权、快照、成交量、成交额或换手率，也不会自动重试或切换备用源。

### 复权、成交量和多市场接口

需要量额或前后复权时用 `history`。下列示例会分别发起真实请求，按需选择。跨市场、分钟线和全 A 股快照需相应权限。

```python
from datetime import date, timedelta
import quantdash_akshare as q

end = date.today() - timedelta(days=2)
period = dict(start_date=end - timedelta(days=30), end_date=end)
bars = q.history("600519", adjust="qfq", **period)
print(bars.tail(), bars.attrs)
hk = q.stock_hk_hist("00700", **period)
us = q.stock_us_hist("AAPL", **period)
etf = q.fund_etf_hist_em("510300", **period)
minutes = q.stock_zh_a_hist_min_em("600519", period="5", **period)
snapshot = q.stock_zh_a_spot_em()
```

日线每次最多 366 个自然日，可分段查询更早的区间。分钟线限最近 365 天，按市场当地时间解释日期。仅内地 A 股支持分钟历史。核对列名、复权基准、分段缺口和成交量单位后，再用 `q.compare_frames(旧表, 新表)` 对照同一标的。函数按日期或时间做外连接，差值为旧表减新表。更多细节见[迁移矩阵](docs/matrix.md)。

## 验证与复现

### 本地离线验证

Python 3.9 及以上，新环境推荐 3.12。[离线测试矩阵](.github/workflows/ci.yml)覆盖 Ubuntu 24.04 和 Windows Server 2025 上的 Python 3.9、3.12。安装依赖可能联网，下面的合成数据示例和单元测试无需 Key。

```bash
python -m pip install .
python examples/offline_demo.py
python -m unittest discover -s tests -v
```

### 复现前复权价差

在仓库根目录安装对照依赖，按上文设置个人 Key。以下命令会访问 QuantDash 和 AKShare 的对照源。

```bash
python -m pip install ".[compare]"
python examples/check_qfq.py 2026-12-11 2026-12-17 --source tx
```

2026 年 12 月 18 日实测使用 AKShare 1.20.81，仓库的 `compare` 依赖锁定 1.20.78。腾讯源 `stock_zh_a_hist_tx` 与 `history(adjust="qfq")` 均无单边缺失日期。开、高、低、收的最大绝对价差依次为 0.451725、0.791196、0.355725、0.507936 元。成交量比值与股、手换算相符，不能据此给所有标的统一除以 100。前复权价格可能随除权或数据修订变化。

改用 `--source em` 可对照东方财富源。上述实测中该源多次返回非 JSON，未完成对照。[对照脚本](examples/check_qfq.py)只打印差异摘要，退出码 0 表示已完成比较。能否接受差异由你的策略决定。

### 其他真实数据验收

- `python examples/validate_live.py` 使用 `.[compare]` 复核[三只 A 股的日线及 MA20](docs/validation.md)。也可在本机交互终端运行 `python examples/run_private_validation.py`，通过隐藏输入临时提供 Key。
- `python examples/verify_markets.py` 使用 `.[live]` 检查多市场返回结构，会消耗行情额度，包含一次标的池查询。维护者也可在 main 手动运行 [Read-only market verification](.github/workflows/verify.yml)。只输出检查项、行数或错误类型，字段单位仍需单独核实。

## 许可与数据权限

这是 QuantDash 维护的迁移工具，与 AKShare 官方项目相互独立，只覆盖部分行情调用。代码及配套文档采用 [MIT 许可证](LICENSE)，允许商用、修改和再分发。复制全部或实质部分时请保留版权和许可声明。第三方依赖遵循各自许可。

行情、API 访问权限和品牌使用权不在代码许可范围内。使用个人凭据并遵守数据提供方的条款。向第三方展示、转发或销售行情前，请单独确认数据授权。
