# 公开网页数据采集工具

作者：

## 解决什么问题

市场调研、价格监控、公开信息收集时，手工复制网页内容慢且易错。本工具按 CSS 选择器把公开页面批量转成结构化 JSON/CSV，可直接进入 Excel 或数据分析流程。

## 合规设计（重要）

- 抓取前自动检查目标站 `robots.txt`，被禁止的路径直接拒绝
- 只抓公开页面：不登录、不使用 Cookie、不绕过反爬与付费墙
- 单次运行只抓一个 URL；批量采集需加延时并遵守目标站服务条款与当地法律

## 功能

- 提取页面标题、H1/H2 标题层级、全部链接
- 按容器选择器 + 字段选择器提取结构化记录，输出 JSON 与 CSV
- 抓取失败时给出明确 HTTP 状态，不静默吞错

## 技术栈

Python 3 + [Scrapling](https://github.com/D4Vinci/Scrapling)（BSD-3-Clause）。

```bash
pip install "scrapling[fetchers]"
```

## 运行方法

```bash
# 基础提取
python scraper.py https://example.com

# 结构化记录提取（公开练习站示例）
python scraper.py https://quotes.toscrape.com/ \
--selector ".quote" --field text=.text --field author=.author
```

## 示例输出（实测）

```text
状态 200，标题：Quotes to Scrape
标题层级 2 个，链接 55 个，结构化记录 10 条
{'text': '“The world as we have created it is a process of our thinking...”', 'author': 'Albert Einstein'}
结果已写入 output/result.json 与 records.csv
```

完整输出见 `output/`（quotes 练习站）与 `output-example/`（example.com）。

## 可扩展方向

分页遍历、定时监控与变化告警、结果入库、与数据清洗工具串联成流水线。
