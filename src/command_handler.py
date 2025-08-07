# src/command_handler.py

import argparse

import argparse  # 导入argparse库，用于处理命令行参数解析

class CommandHandler:
    def __init__(self, github_client, subscription_manager, report_generator, hacker_news_client=None):
        # 初始化CommandHandler，接收GitHub客户端、订阅管理器和报告生成器
        self.github_client = github_client
        self.subscription_manager = subscription_manager
        self.report_generator = report_generator
        self.hacker_news_client = hacker_news_client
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
        parser_add = github_subparsers.add_parser('add', help='Add a subscription')
        parser_add.add_argument('repo', type=str, help='The repository to subscribe to (e.g., owner/repo)')
        parser_add.set_defaults(func=self.add_subscription)

        # 删除订阅命令
        parser_remove = github_subparsers.add_parser('remove', help='Remove a subscription')
        parser_remove.add_argument('repo', type=str, help='The repository to unsubscribe from (e.g., owner/repo)')
        parser_remove.set_defaults(func=self.remove_subscription)

        # 列出所有订阅命令
        parser_list = github_subparsers.add_parser('list', help='List all subscriptions')
        parser_list.set_defaults(func=self.list_subscriptions)

        # 导出每日进展命令
        parser_export = github_subparsers.add_parser('export', help='Export daily progress')
        parser_export.add_argument('repo', type=str, help='The repository to export progress from (e.g., owner/repo)')
        parser_export.set_defaults(func=self.export_daily_progress)

        # 导出特定日期范围进展命令
        parser_export_range = github_subparsers.add_parser('export-range', help='Export progress over a range of dates')
        parser_export_range.add_argument('repo', type=str, help='The repository to export progress from (e.g., owner/repo)')
        parser_export_range.add_argument('days', type=int, help='The number of days to export progress for')
        parser_export_range.set_defaults(func=self.export_progress_by_date_range)

        # 生成日报命令
        parser_generate = github_subparsers.add_parser('generate', help='Generate daily report from markdown file')
        parser_generate.add_argument('file', type=str, help='The markdown file to generate report from')
        parser_generate.set_defaults(func=self.generate_daily_report)

        # Hacker News 相关命令
        if self.hacker_news_client:
            hn_group = subparsers.add_parser('hn', help='Hacker News related commands')
            hn_subparsers = hn_group.add_subparsers(title='HN Commands', dest='hn_command')

            # 获取热门故事
            parser_hn_top = hn_subparsers.add_parser('top', help='Get top stories from Hacker News')
            parser_hn_top.add_argument('--limit', type=int, default=10, help='Number of stories to fetch (default: 10)')
            parser_hn_top.set_defaults(func=self.get_top_stories)

            # 获取趋势故事
            parser_hn_trending = hn_subparsers.add_parser('trending', help='Get trending stories from Hacker News')
            parser_hn_trending.add_argument('--hours', type=int, default=24, help='Hours to look back (default: 24)')
            parser_hn_trending.add_argument('--min-score', type=int, default=100, help='Minimum score threshold (default: 100)')
            parser_hn_trending.set_defaults(func=self.get_trending_stories)

            # 导出趋势报告
            parser_hn_export = hn_subparsers.add_parser('export', help='Export Hacker News trends report')
            parser_hn_export.add_argument('--days', type=int, default=1, help='Days to analyze (default: 1)')
            parser_hn_export.set_defaults(func=self.export_hn_trends)

            # 生成 HN AI 报告
            parser_hn_generate = hn_subparsers.add_parser('generate', help='Generate AI analysis report from HN trends')
            parser_hn_generate.add_argument('file', type=str, help='The markdown file to generate report from')
            parser_hn_generate.set_defaults(func=self.generate_hn_report)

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
        print("Current subscriptions:")
        for sub in subscriptions:
            print(f"  - {sub}")

    def export_daily_progress(self, args):
        self.github_client.export_daily_progress(args.repo)
        print(f"Exported daily progress for repository: {args.repo}")

    def export_progress_by_date_range(self, args):
        self.github_client.export_progress_by_date_range(args.repo, days=args.days)
        print(f"Exported progress for the last {args.days} days for repository: {args.repo}")

    def generate_daily_report(self, args):
        self.report_generator.generate_daily_report(args.file)
        print(f"Generated daily report from file: {args.file}")

    # Hacker News 相关方法
    def get_top_stories(self, args):
        if not self.hacker_news_client:
            print("Hacker News client not available")
            return
        
        stories = self.hacker_news_client.fetch_top_stories(args.limit)
        print(f"Top {len(stories)} stories from Hacker News:")
        for i, story_id in enumerate(stories, 1):
            story = self.hacker_news_client.fetch_story_details(story_id)
            if story:
                title = story.get('title', 'No Title')
                score = story.get('score', 0)
                print(f"{i}. {title} (Score: {score})")

    def get_trending_stories(self, args):
        if not self.hacker_news_client:
            print("Hacker News client not available")
            return
        
        stories = self.hacker_news_client.fetch_trending_stories(args.hours, args.min_score)
        print(f"Trending stories from the last {args.hours} hours (min score: {args.min_score}):")
        for i, story in enumerate(stories, 1):
            title = story.get('title', 'No Title')
            score = story.get('score', 0)
            print(f"{i}. {title} (Score: {score})")

    def export_hn_trends(self, args):
        if not self.hacker_news_client:
            print("Hacker News client not available")
            return
        
        file_path = self.hacker_news_client.export_trending_report(args.days)
        print(f"Exported Hacker News trends report to: {file_path}")

    def generate_hn_report(self, args):
        if not self.hacker_news_client:
            print("Hacker News client not available")
            return
        
        report, report_file_path = self.report_generator.generate_hacker_news_report(args.file)
        print(f"Generated Hacker News AI report: {report_file_path}")

    def print_help(self, args=None):
        self.parser.print_help()  # 输出帮助信息