# GitHubSentinel v0.5

GitHub Sentinel 是专为大模型（LLMs）时代打造的智能信息检索和高价值内容挖掘 AI Agent。它面向那些需要高频次、大量信息获取的用户，特别是开源爱好者、个人开发者和投资人等。GitHub Sentinel 不仅能帮助用户自动跟踪和分析 GitHub 开源项目的最新动态，还能快速扩展到其他信息渠道，如 Hacker News 的热门话题，提供更全面的信息挖掘与分析能力。

## 新功能：Hacker News 趋势报告生成

在 v0.5 版本中，我们新增了 Hacker News 趋势报告生成功能，让您能够：

- **自动获取热门技术话题**：从 Hacker News 获取最新的热门技术故事和趋势
- **智能分类分析**：将技术话题按类别（AI/ML、编程、安全、创业等）自动分类
- **AI 驱动趋势分析**：使用大模型生成深入的技术趋势分析报告
- **定时自动报告**：支持定时自动生成和发送趋势报告

## 功能特性

### GitHub 项目跟踪
- 自动跟踪 GitHub 仓库的提交、Issues 和 Pull Requests
- 生成项目进展报告
- 支持多仓库订阅管理

### Hacker News 趋势分析
- 获取 Hacker News 热门故事和趋势
- 智能分类技术话题
- AI 驱动的趋势分析报告
- 支持自定义时间范围和分数阈值

### 多种运行模式
- **Daemon 模式**：后台自动运行，定时生成报告
- **Gradio Web 界面**：用户友好的 Web 界面
- **命令行工具**：灵活的命令行操作

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置应用

编辑 `config.json` 文件：

```json
{
    "github_token": "your_github_token",
    "email": {
        "smtp_server": "smtp.exmail.qq.com",
        "smtp_port": 465,
        "from": "your_email@example.com",
        "password": "",
        "to": "recipient@example.com"
    },
    "slack_webhook_url": "your_slack_webhook_url",
    "subscriptions_file": "subscriptions.json",
    "github_progress_frequency_days": 1,
    "github_progress_execution_time": "08:00",
    "hacker_news": {
        "enabled": true,
        "frequency_days": 1,
        "execution_time": "09:00",
        "min_score": 50,
        "max_stories": 30
    }
}
```

### 3. 运行方式

#### A. Daemon 模式（推荐）

```bash
# 启动服务
./daemon_control.sh start

# 查看状态
./daemon_control.sh status

# 停止服务
./daemon_control.sh stop
```

#### B. Gradio Web 界面

```bash
python src/gradio_server.py
```

访问 `http://localhost:7860` 使用 Web 界面。

#### C. 命令行工具

```bash
python src/command_tool.py
```

## 命令行使用示例

### GitHub 相关命令

```bash
# 添加订阅
github add owner/repo

# 列出订阅
github list

# 导出项目进展
github export-range owner/repo 7

# 生成报告
github generate daily_progress/owner_repo/2024-01-01_to_2024-01-08.md
```

### Hacker News 相关命令

```bash
# 获取热门故事
hn top --limit 10

# 获取趋势故事
hn trending --hours 24 --min-score 100

# 导出趋势报告
hn export --days 1

# 生成 AI 分析报告
hn generate daily_progress/hacker_news/hn_trends_2024-01-08.md
```

## 配置说明

### Hacker News 配置

- `enabled`: 是否启用 Hacker News 功能
- `frequency_days`: 报告生成频率（天）
- `execution_time`: 执行时间（HH:MM 格式）
- `min_score`: 最低分数阈值
- `max_stories`: 最大故事数量

## 文件结构

```
├── src/
│   ├── hacker_news_client.py    # Hacker News 客户端
│   ├── daemon_process.py        # 守护进程
│   ├── gradio_server.py         # Web 界面
│   ├── command_tool.py          # 命令行工具
│   └── ...
├── prompts/
│   ├── report_prompt.txt        # GitHub 报告提示
│   └── hn_report_prompt.txt     # Hacker News 报告提示
├── daily_progress/
│   ├── owner_repo/              # GitHub 项目报告
│   └── hacker_news/             # Hacker News 报告
└── config.json                  # 配置文件
```

## 测试

运行测试以确保功能正常：

```bash
python -m pytest tests/
```

## 许可证

该项目根据 Apache-2.0 许可证的条款进行许可。

## 贡献

欢迎提交 Issue 和 Pull Request！

## 更新日志

### v0.5
- 新增 Hacker News 趋势报告生成功能
- 支持 AI 驱动的技术趋势分析
- 改进的 Web 界面，支持多标签页
- 增强的命令行工具，支持 HN 命令
- 完善的测试覆盖