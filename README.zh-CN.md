<div align="center">

# dupegone

**找出磁盘上的重复文件和最占空间的大文件——只读、离线、零依赖。**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.11%2B-blue.svg)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Windows-0078D6.svg)](#)
[![Status](https://img.shields.io/badge/status-MVP-orange.svg)](#路线图)

[English](./README.md) · [简体中文](./README.zh-CN.md)

</div>

## 为什么需要它

备份越堆越多、下载反复重复，同一个视频 / 压缩包 / 虚拟机散落在五个文件夹里。通用清理工具不会比对文件内容，而多数去重工具要么依赖重型引擎，要么要把文件上传到外部服务，要么让你自己在超长列表里慢慢挑。

**dupegone** 遍历你的目录，先按大小分组，再用快速前缀哈希、最后用完整 SHA-256 校验确认相同文件，然后告诉你每一组重复文件能回收多少空间。它本身**不会删除任何文件**。

## 效果一览

```text
$ dupegone scan ~/Downloads ~/Documents --min-size 10MB

Scanned 1,284 files (41.2 GB).
  duplicate waste : 12.4 GB (3,912 copies in 1,204 groups)
  read errors     : 0

Duplicate groups
Reclaimable  Copies  Size     One copy path
-----------  ------  -------  ------------------------------
6.0 GB       4       2.0 GB   ~/Downloads/backup-2024.tar
3.1 GB       3       1.5 GB   ~/Movies/holiday-clip.mov
...
```

- **按内容去重**——大小分组、前缀哈希、再完整 SHA-256 确认。
- **大文件排行**——按占用大小列出最占空间的文件。
- **只读、安全**——只报告和给建议，删除由你人工决定。
- **离线、私密**——全部在本机运行，文件不离开磁盘。
- **零硬依赖**——仅用 Python 标准库，几秒装好。
- **报告与 CI 友好**——支持 Markdown / JSON 导出，可按浪费空间阈值设置退出码。

## 快速开始

> 需要 Windows 上的 Python 3.11+。

### 源码安装

```bash
git clone https://github.com/XiaoLiu-Builder/dupegone.git
cd dupegone
pip install -e .
```

### 免安装直接运行

```bash
set PYTHONPATH=src
python -m dupegone scan C:\Users\你\Downloads
```

## 命令一览

| 命令 | 作用 |
|---|---|
| `dupegone scan <paths...>` | 扫描重复文件与大文件。 |
| `dupegone duplicates <paths...>` | 只报告重复文件组。 |
| `dupegone big <paths...> --top 20` | 只报告最大的文件。 |
| `dupegone report <paths...> --format md --out report.md` | 导出 Markdown 报告。 |
| `dupegone report <paths...> --format json --out report.json` | 导出 JSON 报告。 |

### 选项

| 选项 | 含义 |
|---|---|
| `--min-size 10MB` | 忽略小于该大小的文件（`512KB`、`2MB`、`1GB` 等）。默认 `1MB`。 |
| `--top 20` | 列出最大文件的数量。默认 `20`。 |
| `--no-ignore` | 同时扫描常见依赖 / 缓存目录。 |
| `--json` | 以 JSON 输出。 |
| `--fail-on-waste 100MB` | 重复浪费超过该大小时以 `1` 退出（可做 CI 卡点）。 |

## 工作原理

1. **遍历**给定路径，跳过忽略目录（`.git`、`node_modules`、`.venv`、`__pycache__`、`dist`、`build` 等）。
2. **按大小分组**——只有大小相同的文件才进入哈希候选（先做便宜过滤）。
3. **前缀哈希**：取前 64KB 哈希，分桶筛出可能相同的文件。
4. **完整 SHA-256** 校验分桶，内容完全一致才判定为重复组。
5. **排序**：按可回收空间排列重复组，并单独列出最大文件。

## 扫描范围

- **重复文件**——你指定目录下内容完全相同的文件。
- **大文件**——Top N 最大文件，无论位于何处。
- **默认忽略**——版本控制、依赖、虚拟环境与构建 / 缓存目录。

> dupegone 是只读辅助工具，不会删除文件；请看完报告后保留你需要的那份。近似但不完全相同的文件（如转码过的视频）暂未识别。

## 路线图

- [ ] 模糊 / 近似重复检测（同一张图片的不同转码、近似文本）
- [ ] 同卷相同文件的硬链接建议
- [ ] 交互式 TUI，可逐个选择保留 / 删除
- [ ] 配置文件支持忽略路径与额外大小阈值
- [ ] 进度条与多线程加速哈希
- [ ] 彩色终端输出（rich）

## 参与贡献

欢迎 Issue 和 PR。可先看上面的路线图挑一项；较大改动建议先开 Issue 讨论。保持标准库优先原则：引入新的硬依赖需要充分理由。

## 许可证

[MIT](./LICENSE)
