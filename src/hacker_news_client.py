# src/hacker_news_client.py

import requests
from datetime import datetime, date, timedelta
import os
from logger import LOG

class HackerNewsClient:
    def __init__(self):
        self.base_url = "https://hacker-news.firebaseio.com/v0"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'GitHubSentinel-HN-Client/1.0'
        })

    def fetch_top_stories(self, limit=30):
        """获取热门故事ID列表"""
        try:
            response = self.session.get(f"{self.base_url}/topstories.json", timeout=10)
            response.raise_for_status()
            story_ids = response.json()
            return story_ids[:limit]
        except Exception as e:
            LOG.error(f"获取热门故事列表失败：{str(e)}")
            return []

    def fetch_story_details(self, story_id):
        """获取单个故事的详细信息"""
        try:
            response = self.session.get(f"{self.base_url}/item/{story_id}.json", timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            LOG.error(f"获取故事 {story_id} 详情失败：{str(e)}")
            return None

    def fetch_trending_stories(self, hours=24, min_score=100):
        """获取指定时间范围内的热门故事"""
        LOG.info(f"获取过去 {hours} 小时内的热门故事（最低分数：{min_score}）")
        
        # 获取当前时间戳
        now = datetime.now()
        cutoff_time = now - timedelta(hours=hours)
        cutoff_timestamp = int(cutoff_time.timestamp())
        
        story_ids = self.fetch_top_stories(limit=100)
        trending_stories = []
        
        for story_id in story_ids:
            story = self.fetch_story_details(story_id)
            if story and story.get('type') == 'story':
                # 检查故事时间是否在指定范围内
                if story.get('time', 0) >= cutoff_timestamp:
                    # 检查分数是否达到最低要求
                    if story.get('score', 0) >= min_score:
                        trending_stories.append(story)
        
        # 按分数排序
        trending_stories.sort(key=lambda x: x.get('score', 0), reverse=True)
        return trending_stories[:30]  # 返回前30个最热门的

    def fetch_daily_trends(self, days=1):
        """获取每日趋势报告数据"""
        LOG.info(f"获取过去 {days} 天的趋势数据")
        
        today = date.today()
        since = today - timedelta(days=days)
        
        # 获取过去24小时的热门故事
        trending_stories = self.fetch_trending_stories(hours=24, min_score=50)
        
        # 按类别分组
        categories = {
            'technology': [],
            'programming': [],
            'ai_ml': [],
            'startup': [],
            'security': [],
            'other': []
        }
        
        for story in trending_stories:
            title = story.get('title', '').lower()
            url = story.get('url', '')
            
            # 简单的分类逻辑
            if any(keyword in title for keyword in ['ai', 'machine learning', 'artificial intelligence', 'gpt', 'llm']):
                categories['ai_ml'].append(story)
            elif any(keyword in title for keyword in ['programming', 'code', 'developer', 'software']):
                categories['programming'].append(story)
            elif any(keyword in title for keyword in ['startup', 'funding', 'venture', 'business']):
                categories['startup'].append(story)
            elif any(keyword in title for keyword in ['security', 'hack', 'vulnerability', 'breach']):
                categories['security'].append(story)
            elif any(keyword in title for keyword in ['tech', 'technology', 'app', 'platform']):
                categories['technology'].append(story)
            else:
                categories['other'].append(story)
        
        return {
            'date_range': f"{since} to {today}",
            'total_stories': len(trending_stories),
            'categories': categories,
            'top_stories': trending_stories[:10]  # 前10个最热门的
        }

    def export_trending_report(self, days=1):
        """导出趋势报告到Markdown文件"""
        LOG.info(f"准备导出 Hacker News 趋势报告（过去 {days} 天）")
        
        trends_data = self.fetch_daily_trends(days)
        
        # 创建目录
        report_dir = os.path.join('daily_progress', 'hacker_news')
        os.makedirs(report_dir, exist_ok=True)
        
        # 生成文件名
        date_str = f"{date.today()}"
        file_path = os.path.join(report_dir, f'hn_trends_{date_str}.md')
        
        with open(file_path, 'w', encoding='utf-8') as file:
            file.write(f"# Hacker News 趋势报告 ({trends_data['date_range']})\n\n")
            file.write(f"## 概览\n")
            file.write(f"- 总故事数：{trends_data['total_stories']}\n")
            file.write(f"- 报告时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            # 热门故事
            file.write(f"## 热门故事 Top 10\n\n")
            for i, story in enumerate(trends_data['top_stories'], 1):
                title = story.get('title', 'No Title')
                score = story.get('score', 0)
                url = story.get('url', '')
                comments = story.get('descendants', 0)
                file.write(f"{i}. **{title}** (分数: {score}, 评论: {comments})\n")
                if url:
                    file.write(f"   - 链接: {url}\n")
                file.write("\n")
            
            # 分类统计
            file.write(f"## 分类统计\n\n")
            for category, stories in trends_data['categories'].items():
                if stories:
                    file.write(f"### {category.replace('_', ' ').title()} ({len(stories)} 个故事)\n")
                    for story in stories[:5]:  # 每个分类显示前5个
                        title = story.get('title', 'No Title')
                        score = story.get('score', 0)
                        file.write(f"- {title} (分数: {score})\n")
                    file.write("\n")
        
        LOG.info(f"Hacker News 趋势报告已保存到：{file_path}")
        return file_path
