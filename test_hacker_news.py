#!/usr/bin/env python3
"""
Hacker News 功能测试脚本
"""

import sys
import os

# 添加 src 目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from hacker_news_client import HackerNewsClient
from config import Config
from llm import LLM
from report_generator import ReportGenerator

def test_hacker_news_basic():
    """测试基本的 Hacker News 功能"""
    print("=== 测试 Hacker News 基本功能 ===")
    
    # 创建客户端
    client = HackerNewsClient()
    
    # 测试获取热门故事
    print("1. 测试获取热门故事...")
    try:
        stories = client.fetch_trending_stories(limit=5, min_score=50)
        print(f"   成功获取 {len(stories)} 个热门故事")
        for i, story in enumerate(stories[:3], 1):
            print(f"   {i}. {story.get('title', 'No Title')} (分数: {story.get('score', 0)})")
    except Exception as e:
        print(f"   获取热门故事失败: {e}")
    
    # 测试导出趋势报告
    print("\n2. 测试导出趋势报告...")
    try:
        file_path = client.export_trending_stories(days=1, limit=5, min_score=50)
        print(f"   趋势报告已导出到: {file_path}")
        
        # 测试报告生成
        print("\n3. 测试报告生成...")
        config = Config()
        llm = LLM(config)
        report_generator = ReportGenerator(llm)
        
        report, report_file_path = report_generator.generate_hacker_news_report(file_path, 1)
        print(f"   AI 报告已生成到: {report_file_path}")
        print(f"   报告长度: {len(report)} 字符")
        
    except Exception as e:
        print(f"   导出趋势报告失败: {e}")

def test_config():
    """测试配置功能"""
    print("\n=== 测试配置功能 ===")
    
    try:
        config = Config()
        print(f"GitHub 频率: {config.freq_days} 天")
        print(f"GitHub 执行时间: {config.exec_time}")
        print(f"Hacker News 启用: {config.hn_enabled}")
        print(f"Hacker News 频率: {config.hn_freq_days} 天")
        print(f"Hacker News 执行时间: {config.hn_exec_time}")
        print(f"Hacker News 最低分数: {config.hn_min_score}")
        print(f"Hacker News 故事数量: {config.hn_story_limit}")
        print(f"LLM 模型类型: {config.llm_model_type}")
    except Exception as e:
        print(f"配置测试失败: {e}")

if __name__ == "__main__":
    print("GitHubSentinel v0.6 - Hacker News 功能测试")
    print("=" * 50)
    
    test_config()
    test_hacker_news_basic()
    
    print("\n" + "=" * 50)
    print("测试完成！")
