# 发布与增长清单（GitHub 爆火准备）

> 项目已具备可运行 MVP。这份清单用来把它从"能跑"推到"有人 star、有人转发"。

## 一、发布前必做（门槛项）

- [ ] README 命令全部实跑一遍：安装、`scan`、`duplicates`、`big`、`report` 复制即可用，无报错。
- [ ] 放一张真实终端截图 / 动图（重复组 + 大文件排行），首屏比纯文字转化率高。
- [ ] 仓库描述（About）写一句话定位：`Find duplicate files and largest files on disk — read-only, zero-dep CLI.`
- [ ] 添加 Topics：`dedup` `duplicate-files` `disk-space` `large-files` `cli` `cleanup` `python`。
- [ ] 确认 LICENSE 为 MIT/Apache，协议 badge 可点。
- [ ] 提交示例报告 `examples/sample-report.md`，让访客一眼看到输出长什么样。
- [ ] 打第一个 tag：`git tag -a v0.1.0 -m "MVP"` 并发布 Release，附 changelog。
- [ ] 加 Issue 模板（bug / 功能建议），降低反馈门槛。

## 二、首屏钩子（决定停留与 star）

爆款 README 首屏顺序：**一句话定位 → 真实演示 → 安装命令 → 安全承诺**。
- 痛点要具体："备份、下载、视频散落在五个文件夹，通用工具不会比对文件内容"。
- 差异化一眼可见：只读不删、离线私密、零依赖、两级哈希确认、报告导出。
- 命令必须"真"：README 每条命令在干净环境跑通过，路径和注释核对无误。

## 三、推广渠道与节奏

| 渠道 | 发什么 | 注意点 |
|---|---|---|
| GitHub Trending | 靠 star 增速自然上榜，先积累首批 star | 发布后 24–72 小时是关键窗口 |
| Hacker News (Show HN) | 英文项目故事 + 演示截图 | 标题写清"做了什么、解决什么痛点"，别堆形容词 |
| Reddit | r/python、r/selfhosted、r/datahoarder、r/windows | 贴工具实测，回帖积极答疑 |
| V2EX / 掘金 / 思否 | 中文实测文章 + 命令截图 | 讲清"我自己磁盘被重复文件占满才做这个"的真实背景 |
| 小红书 / 推特/X | 终端动图 + 释放空间前后对比 | 中文社区对"磁盘清理 / 找重复文件"共鸣强 |
| Product Hunt | 上线日置顶 | 准备好一句话演示和截图 |
| Awesome 列表 | 提交到 awesome-python、awesome-cli 等 | 被收录带来长尾流量 |

## 四、持续涨星要素

- **路线图公开**：README 的 Roadmap 让贡献者知道能帮什么，Issue 认领制。
- **Changelog**：每个 Release 写清新增/修复，老用户有回访理由。
- **可扩展**：扫描规则、忽略目录、哈希策略都易扩展，欢迎别人加新场景。
- **回应快**：发布初期集中回 Issue 和评论，热度窗口内的互动会推高排名。
- **真实可信**：不夸大功能；标 MVP 的地方就标 MVP，避免被喷"标题党"。

## 五、可快速补的加分项

- [ ] 彩色表格（可选 `rich`）
- [ ] 近似 / 重复图片检测
- [ ] 同卷硬链接建议
- [ ] 交互式 TUI
- [ ] 配置文件白名单 / 忽略规则

## 六、风险提醒

- 清理类工具**信任成本高**：默认只读、不自动删，是立身之本；清理建议必须让用户人工确认。
- 只报告你指定目录里的内容；不误删系统文件，不碰用户未确认的条目。
