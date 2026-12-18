#!/usr/bin/env python3
"""公开网页数据采集工具（基于 Scrapling）。

合规设计：
- 抓取前先检查目标站 robots.txt，被禁止的路径直接拒绝抓取
- 只抓公开页面，不登录、不使用 Cookie、不绕过反爬/付费墙
- 单次运行只抓一个 URL；批量采集请自行加延时并遵守目标站条款

用法：
    # 提取页面标题、标题层级、链接
    python scraper.py https://example.com

    # 按 CSS 选择器提取结构化记录（以公开练习站 quotes.toscrape.com 为例）
    python scraper.py https://quotes.toscrape.com/ \
        --selector ".quote" --field text=.text --field author=.author
"""
import argparse
import csv
import json
import sys
from pathlib import Path
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

USER_AGENT = "PortfolioScraper/1.0 (public data collection demo)"


def robots_allows(url: str) -> bool:
    parsed = urlparse(url)
    rp = RobotFileParser()
    rp.set_url(f"{parsed.scheme}://{parsed.netloc}/robots.txt")
    try:
        rp.read()
    except Exception:
        return True  # robots.txt 不可达时按惯例视为无限制
    return rp.can_fetch(USER_AGENT, url)


def main():
    ap = argparse.ArgumentParser(description="公开网页数据采集，输出 JSON/CSV")
    ap.add_argument("url")
    ap.add_argument("--selector", help="记录容器的 CSS 选择器，如 .quote")
    ap.add_argument("--field", action="append", default=[],
                    help="字段定义 名称=CSS选择器，可多次传入，如 --field text=.text")
    ap.add_argument("--out-dir", default="output")
    args = ap.parse_args()

    if not robots_allows(args.url):
        sys.exit(f"robots.txt 禁止抓取该路径，已拒绝：{args.url}")

    from scrapling.fetchers import Fetcher

    page = Fetcher.get(args.url, timeout=20)
    if page.status != 200:
        sys.exit(f"抓取失败，HTTP {page.status}：{args.url}")

    result = {
        "url": args.url,
        "status": page.status,
        "title": page.css("title::text").get(),
        "headings": [h.css("::text").get() for h in page.css("h1, h2")][:20],
        "links": [
            {"href": a.attrib.get("href"), "text": (a.css("::text").get() or "").strip()}
            for a in page.css("a[href]")
        ][:100],
        "records": [],
    }

    fields = {}
    for spec in args.field:
        name, _, css = spec.partition("=")
        fields[name.strip()] = css.strip()
    if args.selector and fields:
        for node in page.css(args.selector):
            record = {}
            for name, css in fields.items():
                record[name] = (node.css(f"{css}::text").get() or "").strip()
            result["records"].append(record)

    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "result.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    if result["records"]:
        with (out / "records.csv").open("w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=list(fields.keys()))
            writer.writeheader()
            writer.writerows(result["records"])

    print(f"状态 {result['status']}，标题：{result['title']}")
    print(f"标题层级 {len(result['headings'])} 个，链接 {len(result['links'])} 个，"
          f"结构化记录 {len(result['records'])} 条")
    for r in result["records"][:3]:
        print(" ", r)
    print(f"结果已写入 {out / 'result.json'}" + (" 与 records.csv" if result["records"] else ""))


if __name__ == "__main__":
    main()
