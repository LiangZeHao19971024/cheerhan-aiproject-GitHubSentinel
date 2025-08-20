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
    
    @patch('hacker_news_client.requests.get')
    def test_fetch_top_stories(self, mock_get):
        # 模拟 API 响应
        mock_response = Mock()
        mock_response.json.return_value = [1, 2, 3, 4, 5]
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        result = self.client.fetch_top_stories(limit=3)
        
        self.assertEqual(result, [1, 2, 3])
        mock_get.assert_called_once()
    
    @patch('hacker_news_client.requests.get')
    def test_fetch_story_details(self, mock_get):
        # 模拟故事详情响应
        mock_response = Mock()
        mock_response.json.return_value = {
            'id': 123,
            'title': 'Test Story',
            'score': 100,
            'by': 'testuser',
            'time': 1234567890,
            'descendants': 10
        }
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        result = self.client.fetch_story_details(123)
        
        self.assertEqual(result['title'], 'Test Story')
        self.assertEqual(result['score'], 100)
    
    @patch('hacker_news_client.requests.get')
    def test_fetch_trending_stories(self, mock_get):
        # 模拟多个 API 调用
        mock_response = Mock()
        mock_response.json.side_effect = [
            [1, 2, 3, 4, 5],  # top stories
            {'id': 1, 'title': 'Story 1', 'score': 150},  # story 1
            {'id': 2, 'title': 'Story 2', 'score': 80},   # story 2 (低于阈值)
            {'id': 3, 'title': 'Story 3', 'score': 200},  # story 3
        ]
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        result = self.client.fetch_trending_stories(limit=2, min_score=100)
        
        # 应该只返回分数 >= 100 的故事，并按分数排序
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]['score'], 200)  # 最高分在前
        self.assertEqual(result[1]['score'], 150)
    
    def test_get_story_summary(self):
        story = {
            'id': 123,
            'title': 'Test Story',
            'url': 'https://example.com',
            'score': 100,
            'by': 'testuser',
            'time': 1234567890,
            'descendants': 10,
            'type': 'story'
        }
        
        summary = self.client.get_story_summary(story)
        
        self.assertEqual(summary['id'], 123)
        self.assertEqual(summary['title'], 'Test Story')
        self.assertEqual(summary['score'], 100)
        self.assertEqual(summary['author'], 'testuser')

if __name__ == '__main__':
    unittest.main()
