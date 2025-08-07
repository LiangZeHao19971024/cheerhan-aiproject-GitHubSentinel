import os
import json
from openai import OpenAI  # 导入OpenAI库用于访问GPT模型
from logger import LOG  # 导入日志模块

class LLM:
    def __init__(self):
        # 创建一个OpenAI客户端实例
        self.client = OpenAI()
        # 从TXT文件加载提示信息
        with open("prompts/report_prompt.txt", "r", encoding='utf-8') as file:
            self.system_prompt = file.read()
        
        # 加载 Hacker News 报告提示
        try:
            with open("prompts/hn_report_prompt.txt", "r", encoding='utf-8') as file:
                self.hn_system_prompt = file.read()
        except FileNotFoundError:
            # 如果文件不存在，使用默认提示
            self.hn_system_prompt = """你是一个专业的技术趋势分析师。请分析提供的 Hacker News 数据，生成一份简洁而深入的趋势报告。

报告要求：
1. 识别主要技术趋势和热点话题
2. 分析各分类的活跃度和关注度
3. 提供对技术行业的洞察和预测
4. 突出重要的技术突破和创新
5. 使用中文撰写，语言简洁专业

请基于提供的数据生成一份结构化的趋势分析报告。"""

    def generate_daily_report(self, markdown_content, dry_run=False):
        # 使用从TXT文件加载的提示信息
        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": markdown_content},
        ]

        if dry_run:
            # 如果启用了dry_run模式，将不会调用模型，而是将提示信息保存到文件中
            LOG.info("Dry run mode enabled. Saving prompt to file.")
            with open("daily_progress/prompt.txt", "w+") as f:
                # 格式化JSON字符串的保存
                json.dump(messages, f, indent=4, ensure_ascii=False)
            LOG.debug("Prompt已保存到 daily_progress/prompt.txt")

            return "DRY RUN"

        # 日志记录开始生成报告
        LOG.info("使用 GPT 模型开始生成报告。")
        
        try:
            # 调用OpenAI GPT模型生成报告
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",  # 指定使用的模型版本
                messages=messages
            )
            LOG.debug("GPT response: {}", response)
            # 返回模型生成的内容
            return response.choices[0].message.content
        except Exception as e:
            # 如果在请求过程中出现异常，记录错误并抛出
            LOG.error(f"生成报告时发生错误：{e}")
            raise

    def generate_hacker_news_report(self, markdown_content, dry_run=False):
        """生成 Hacker News 趋势报告"""
        messages = [
            {"role": "system", "content": self.hn_system_prompt},
            {"role": "user", "content": markdown_content},
        ]

        if dry_run:
            LOG.info("Dry run mode enabled. Saving HN prompt to file.")
            with open("daily_progress/hn_prompt.txt", "w+") as f:
                json.dump(messages, f, indent=4, ensure_ascii=False)
            LOG.debug("HN Prompt已保存到 daily_progress/hn_prompt.txt")
            return "DRY RUN"

        LOG.info("使用 GPT 模型开始生成 Hacker News 趋势报告。")
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages
            )
            LOG.debug("GPT HN response: {}", response)
            return response.choices[0].message.content
        except Exception as e:
            LOG.error(f"生成 Hacker News 报告时发生错误：{e}")
            raise
