import unittest
from unittest.mock import patch, Mock
import sys
import os

# 添加 src 目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from hacker_news_client import HackerNewsClient

class TestHackerNewsClient(unittest.TestCase):
    
    def setUp(self):
        self.client = HackerNewsClient()
    
    @patch('hacker_news_client.requests.Session')
    def test_fetch_top_stories(self, mock_session):
        # 模拟响应
        mock_response = Mock()
        mock_response.json.return_value = [1, 2, 3, 4, 5]
        mock_response.raise_for_status.return_value = None
        mock_session.return_value.get.return_value = mock_response
        
        # 测试获取热门故事
        stories = self.client.fetch_top_stories(limit=3)
        self.assertEqual(stories, [1, 2, 3])
    
    @patch('hacker_news_client.requests.Session')
    def test_fetch_story_details(self, mock_session):
        # 模拟响应
        mock_response = Mock()
        mock_response.json.return_value = {
            'id': 1,
            'title': 'Test Story',
            'score': 100,
            'url': 'https://example.com'
        }
        mock_response.raise_for_status.return_value = None
        mock_session.return_value.get.return_value = mock_response
        
        # 测试获取故事详情
        story = self.client.fetch_story_details(1)
        self.assertEqual(story['title'], 'Test Story')
        self.assertEqual(story['score'], 100)
    
    @patch('hacker_news_client.HackerNewsClient.fetch_top_stories')
    @patch('hacker_news_client.HackerNewsClient.fetch_story_details')
    def test_fetch_trending_stories(self, mock_fetch_details, mock_fetch_top):
        # 模拟数据
        mock_fetch_top.return_value = [1, 2, 3]
        
        mock_story1 = {
            'id': 1,
            'type': 'story',
            'title': 'High Score Story',
            'score': 150,
            'time': 1640995200  # 2022-01-01
        }
        mock_story2 = {
            'id': 2,
            'type': 'story',
            'title': 'Low Score Story',
            'score': 50,
            'time': 1640995200
        }
        mock_story3 = {
            'id': 3,
            'type': 'comment',
            'title': 'Comment Story',
            'score': 200,
            'time': 1640995200
        }
        
        mock_fetch_details.side_effect = [mock_story1, mock_story2, mock_story3]
        
        # 测试获取趋势故事
        stories = self.client.fetch_trending_stories(hours=24, min_score=100)
        
        # 应该只返回高分的故事，且不是评论
        self.assertEqual(len(stories), 1)
        self.assertEqual(stories[0]['title'], 'High Score Story')
    
    @patch('hacker_news_client.HackerNewsClient.fetch_trending_stories')
    def test_fetch_daily_trends(self, mock_fetch_trending):
        # 模拟趋势故事数据
        mock_stories = [
            {'title': 'AI Story', 'score': 100, 'url': 'https://example.com'},
            {'title': 'Programming Story', 'score': 90, 'url': 'https://example.com'},
            {'title': 'Security Story', 'score': 80, 'url': 'https://example.com'}
        ]
        mock_fetch_trending.return_value = mock_stories
        
        # 测试获取每日趋势
        trends = self.client.fetch_daily_trends(days=1)
        
        self.assertIn('date_range', trends)
        self.assertIn('total_stories', trends)
        self.assertIn('categories', trends)
        self.assertIn('top_stories', trends)
        self.assertEqual(trends['total_stories'], 3)
    
    @patch('hacker_news_client.HackerNewsClient.fetch_daily_trends')
    @patch('builtins.open', create=True)
    def test_export_trending_report(self, mock_open, mock_fetch_trends):
        # 模拟趋势数据
        mock_trends = {
            'date_range': '2024-01-01 to 2024-01-02',
            'total_stories': 5,
            'categories': {
                'ai_ml': [{'title': 'AI Story', 'score': 100}],
                'programming': [{'title': 'Code Story', 'score': 90}]
            },
            'top_stories': [{'title': 'Top Story', 'score': 100, 'url': 'https://example.com'}]
        }
        mock_fetch_trends.return_value = mock_trends
        
        # 模拟文件操作
        mock_file = Mock()
        mock_open.return_value.__enter__.return_value = mock_file
        
        # 测试导出趋势报告
        file_path = self.client.export_trending_report(days=1)
        
        # 验证文件写入
        self.assertTrue(mock_file.write.called)
        mock_open.assert_called()

if __name__ == '__main__':
    unittest.main()