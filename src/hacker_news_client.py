# src/hacker_news_client.py

import requests
from datetime import datetime, date, timedelta
import os
from logger import LOG

class HackerNewsClient:
    def __init__(self):
        self.base_url = "https://hacker-news.firebaseio.com/v0"
        self.top_stories_url = f"{self.base_url}/topstories.json"
        self.item_url = f"{self.base_url}/item/{{}}.json"
        
    def fetch_top_stories(self, limit=30):
        """获取热门故事列表"""
        LOG.debug(f"准备获取 Hacker News 前 {limit} 个热门故事")
        try:
            response = requests.get(self.top_stories_url, timeout=10)
            response.raise_for_status()
            story_ids = response.json()[:limit]
            return story_ids
        except Exception as e:
            LOG.error(f"获取 Hacker News 热门故事失败：{str(e)}")
            return []
    
    def fetch_story_details(self, story_id):
        """获取单个故事的详细信息"""
        try:
            url = self.item_url.format(story_id)
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            LOG.error(f"获取故事 {story_id} 详情失败：{str(e)}")
            return None
    
    def fetch_trending_stories(self, limit=20, min_score=100):
        """获取趋势故事，过滤低分内容"""
        LOG.debug(f"准备获取 Hacker News 趋势故事（最低分数：{min_score}）")
        story_ids = self.fetch_top_stories(limit * 2)  # 获取更多故事以便过滤
        trending_stories = []
        
        for story_id in story_ids:
            story = self.fetch_story_details(story_id)
            if story and story.get('score', 0) >= min_score:
                trending_stories.append(story)
                if len(trending_stories) >= limit:
                    break
        
        # 按分数排序
        trending_stories.sort(key=lambda x: x.get('score', 0), reverse=True)
        return trending_stories
    
    def fetch_stories_by_date_range(self, days=1, limit=30, min_score=50):
        """获取指定日期范围内的故事"""
        LOG.debug(f"准备获取过去 {days} 天的 Hacker News 故事")
        cutoff_time = datetime.now() - timedelta(days=days)
        cutoff_timestamp = int(cutoff_time.timestamp())
        
        story_ids = self.fetch_top_stories(limit * 3)  # 获取更多故事以便过滤
        recent_stories = []
        
        for story_id in story_ids:
            story = self.fetch_story_details(story_id)
            if story and story.get('time', 0) >= cutoff_timestamp and story.get('score', 0) >= min_score:
                recent_stories.append(story)
                if len(recent_stories) >= limit:
                    break
        
        # 按时间排序（最新的在前）
        recent_stories.sort(key=lambda x: x.get('time', 0), reverse=True)
        return recent_stories
    
    def export_trending_stories(self, days=1, limit=20, min_score=50):
        """导出趋势故事到 Markdown 文件"""
        LOG.debug(f"[准备导出 Hacker News 趋势报告]：过去 {days} 天")
        stories = self.fetch_stories_by_date_range(days, limit, min_score)
        
        # 创建输出目录
        output_dir = os.path.join('daily_progress', 'hacker_news')
        os.makedirs(output_dir, exist_ok=True)
        
        # 生成文件名
        today = date.today()
        since = today - timedelta(days=days)
        date_str = f"{since}_to_{today}"
        file_path = os.path.join(output_dir, f'hacker_news_{date_str}.md')
        
        with open(file_path, 'w', encoding='utf-8') as file:
            file.write(f"# Hacker News 趋势报告 ({since} to {today})\n\n")
            file.write(f"## 热门故事 (过去 {days} 天)\n\n")
            
            for i, story in enumerate(stories, 1):
                title = story.get('title', 'No Title')
                url = story.get('url', '')
                score = story.get('score', 0)
                author = story.get('by', 'Unknown')
                time_str = datetime.fromtimestamp(story.get('time', 0)).strftime('%Y-%m-%d %H:%M')
                comments_count = story.get('descendants', 0)
                
                file.write(f"### {i}. {title}\n")
                file.write(f"- **分数**: {score} | **作者**: {author} | **评论**: {comments_count}\n")
                file.write(f"- **时间**: {time_str}\n")
                if url:
                    file.write(f"- **链接**: {url}\n")
                file.write("\n")
        
        LOG.info(f"Hacker News 趋势报告已生成：{file_path}")
        return file_path
    
    def get_story_summary(self, story):
        """获取故事的摘要信息"""
        return {
            'id': story.get('id'),
            'title': story.get('title', 'No Title'),
            'url': story.get('url', ''),
            'score': story.get('score', 0),
            'author': story.get('by', 'Unknown'),
            'time': story.get('time', 0),
            'comments_count': story.get('descendants', 0),
            'type': story.get('type', 'story')
        }
