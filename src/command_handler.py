# src/command_handler.py

import argparse

import argparse  # 导入argparse库，用于处理命令行参数解析

class CommandHandler:
    def __init__(self, github_client, hacker_news_client, subscription_manager, report_generator):
        # 初始化CommandHandler，接收GitHub客户端、Hacker News客户端、订阅管理器和报告生成器
        self.github_client = github_client
        self.hacker_news_client = hacker_news_client
        self.subscription_manager = subscription_manager
        self.report_generator = report_generator
        self.parser = self.create_parser()  # 创建命令行解析器

    def create_parser(self):
        # 创建并配置命令行解析器
        parser = argparse.ArgumentParser(
            description='GitHub Sentinel Command Line Interface',
            formatter_class=argparse.RawTextHelpFormatter
        )
        subparsers = parser.add_subparsers(title='Commands', dest='command')

        # GitHub 相关命令
        github_group = subparsers.add_parser('github', help='GitHub related commands')
        github_subparsers = github_group.add_subparsers(title='GitHub Commands', dest='github_command')

        # 添加订阅命令
        parser_add = github_subparsers.add_parser('add', help='Add a GitHub subscription')
        parser_add.add_argument('repo', type=str, help='The repository to subscribe to (e.g., owner/repo)')
        parser_add.set_defaults(func=self.add_subscription)

        # 删除订阅命令
        parser_remove = github_subparsers.add_parser('remove', help='Remove a GitHub subscription')
        parser_remove.add_argument('repo', type=str, help='The repository to unsubscribe from (e.g., owner/repo)')
        parser_remove.set_defaults(func=self.remove_subscription)

        # 列出所有订阅命令
        parser_list = github_subparsers.add_parser('list', help='List all GitHub subscriptions')
        parser_list.set_defaults(func=self.list_subscriptions)

        # 导出每日进展命令
        parser_export = github_subparsers.add_parser('export', help='Export GitHub daily progress')
        parser_export.add_argument('repo', type=str, help='The repository to export progress from (e.g., owner/repo)')
        parser_export.set_defaults(func=self.export_daily_progress)

        # 导出特定日期范围进展命令
        parser_export_range = github_subparsers.add_parser('export-range', help='Export GitHub progress over a range of dates')
        parser_export_range.add_argument('repo', type=str, help='The repository to export progress from (e.g., owner/repo)')
        parser_export_range.add_argument('days', type=int, help='The number of days to export progress for')
        parser_export_range.set_defaults(func=self.export_progress_by_date_range)

        # Hacker News 相关命令
        hn_group = subparsers.add_parser('hn', help='Hacker News related commands')
        hn_subparsers = hn_group.add_subparsers(title='Hacker News Commands', dest='hn_command')

        # 获取热门故事命令
        parser_hn_top = hn_subparsers.add_parser('top', help='Get top Hacker News stories')
        parser_hn_top.add_argument('--limit', type=int, default=20, help='Number of stories to fetch (default: 20)')
        parser_hn_top.add_argument('--min-score', type=int, default=50, help='Minimum score filter (default: 50)')
        parser_hn_top.set_defaults(func=self.get_top_stories)

        # 导出趋势报告命令
        parser_hn_export = hn_subparsers.add_parser('export', help='Export Hacker News trending report')
        parser_hn_export.add_argument('--days', type=int, default=1, help='Number of days to look back (default: 1)')
        parser_hn_export.add_argument('--limit', type=int, default=20, help='Number of stories to include (default: 20)')
        parser_hn_export.add_argument('--min-score', type=int, default=50, help='Minimum score filter (default: 50)')
        parser_hn_export.set_defaults(func=self.export_hacker_news_report)

        # 生成报告命令
        parser_generate = subparsers.add_parser('generate', help='Generate report from markdown file')
        parser_generate.add_argument('file', type=str, help='The markdown file to generate report from')
        parser_generate.add_argument('--type', choices=['github', 'hackernews'], default='github', help='Report type (default: github)')
        parser_generate.set_defaults(func=self.generate_report)

        # 帮助命令
        parser_help = subparsers.add_parser('help', help='Show help message')
        parser_help.set_defaults(func=self.print_help)

        return parser  # 返回配置好的解析器

    # GitHub 相关方法
    def add_subscription(self, args):
        self.subscription_manager.add_subscription(args.repo)
        print(f"Added subscription for repository: {args.repo}")

    def remove_subscription(self, args):
        self.subscription_manager.remove_subscription(args.repo)
        print(f"Removed subscription for repository: {args.repo}")

    def list_subscriptions(self, args):
        subscriptions = self.subscription_manager.list_subscriptions()
        print("Current GitHub subscriptions:")
        for sub in subscriptions:
            print(f"  - {sub}")

    def export_daily_progress(self, args):
        self.github_client.export_daily_progress(args.repo)
        print(f"Exported daily progress for repository: {args.repo}")

    def export_progress_by_date_range(self, args):
        self.github_client.export_progress_by_date_range(args.repo, days=args.days)
        print(f"Exported progress for the last {args.days} days for repository: {args.repo}")

    # Hacker News 相关方法
    def get_top_stories(self, args):
        stories = self.hacker_news_client.fetch_trending_stories(args.limit, args.min_score)
        print(f"Top {len(stories)} Hacker News stories (min score: {args.min_score}):")
        for i, story in enumerate(stories, 1):
            print(f"{i}. {story.get('title', 'No Title')} (Score: {story.get('score', 0)})")

    def export_hacker_news_report(self, args):
        file_path = self.hacker_news_client.export_trending_stories(args.days, args.limit, args.min_score)
        print(f"Exported Hacker News trending report: {file_path}")

    # 通用方法
    def generate_report(self, args):
        if args.type == 'hackernews':
            self.report_generator.generate_hacker_news_report(args.file, 1)
            print(f"Generated Hacker News report from file: {args.file}")
        else:
            self.report_generator.generate_daily_report(args.file)
            print(f"Generated GitHub report from file: {args.file}")

    def print_help(self, args=None):
        self.parser.print_help()  # 输出帮助信息
