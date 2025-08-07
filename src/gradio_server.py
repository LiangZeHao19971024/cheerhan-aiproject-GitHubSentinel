import gradio as gr  # 导入gradio库用于创建GUI

from config import Config  # 导入配置管理模块
from github_client import GitHubClient  # 导入用于GitHub API操作的客户端
from hacker_news_client import HackerNewsClient  # 导入Hacker News客户端
from report_generator import ReportGenerator  # 导入报告生成器模块
from llm import LLM  # 导入可能用于处理语言模型的LLM类
from subscription_manager import SubscriptionManager  # 导入订阅管理器
from logger import LOG  # 导入日志记录器

# 创建各个组件的实例
config = Config()
github_client = GitHubClient(config.github_token)
hacker_news_client = HackerNewsClient()
llm = LLM()
report_generator = ReportGenerator(llm)
subscription_manager = SubscriptionManager(config.subscriptions_file)

def export_progress_by_date_range(repo, days):
    # 定义一个函数，用于导出和生成指定时间范围内项目的进展报告
    raw_file_path = github_client.export_progress_by_date_range(repo, days)  # 导出原始数据文件路径
    report, report_file_path = report_generator.generate_report_by_date_range(raw_file_path, days)  # 生成并获取报告内容及文件路径

    return report, report_file_path  # 返回报告内容和报告文件路径

def generate_hacker_news_report(days):
    """生成 Hacker News 趋势报告"""
    try:
        # 导出 Hacker News 趋势数据
        raw_file_path = hacker_news_client.export_trending_report(days)
        # 生成 AI 分析报告
        report, report_file_path = report_generator.generate_hacker_news_report(raw_file_path, days)
        return report, report_file_path
    except Exception as e:
        error_msg = f"生成 Hacker News 报告时发生错误：{str(e)}"
        LOG.error(error_msg)
        return error_msg, None

# 创建Gradio界面
with gr.Blocks(title="GitHubSentinel v0.5") as demo:
    gr.Markdown("# GitHubSentinel - 智能信息检索与趋势分析")
    
    with gr.Tabs():
        # GitHub 项目进度跟踪标签页
        with gr.TabItem("GitHub 项目进度"):
            gr.Markdown("## GitHub 项目进度跟踪与总结")
            
            with gr.Row():
                repo_dropdown = gr.Dropdown(
                    subscription_manager.list_subscriptions(), 
                    label="订阅列表", 
                    info="已订阅GitHub项目"
                )
                days_slider = gr.Slider(
                    value=2, 
                    minimum=1, 
                    maximum=7, 
                    step=1, 
                    label="报告周期", 
                    info="生成项目过去一段时间进展，单位：天"
                )
            
            with gr.Row():
                generate_btn = gr.Button("生成 GitHub 报告", variant="primary")
            
            with gr.Row():
                github_report_output = gr.Markdown(label="GitHub 报告")
                github_file_output = gr.File(label="下载 GitHub 报告")
            
            generate_btn.click(
                fn=export_progress_by_date_range,
                inputs=[repo_dropdown, days_slider],
                outputs=[github_report_output, github_file_output]
            )
        
        # Hacker News 趋势分析标签页
        with gr.TabItem("Hacker News 趋势"):
            gr.Markdown("## Hacker News 热门技术话题挖掘")
            
            with gr.Row():
                hn_days_slider = gr.Slider(
                    value=1, 
                    minimum=1, 
                    maximum=7, 
                    step=1, 
                    label="趋势分析周期", 
                    info="分析过去几天的技术趋势，单位：天"
                )
            
            with gr.Row():
                generate_hn_btn = gr.Button("生成 HN 趋势报告", variant="primary")
            
            with gr.Row():
                hn_report_output = gr.Markdown(label="Hacker News 趋势报告")
                hn_file_output = gr.File(label="下载 HN 报告")
            
            generate_hn_btn.click(
                fn=generate_hacker_news_report,
                inputs=[hn_days_slider],
                outputs=[hn_report_output, hn_file_output]
            )

if __name__ == "__main__":
    demo.launch(share=True, server_name="0.0.0.0")  # 启动界面并设置为公共可访问
    # 可选带有用户认证的启动方式
    # demo.launch(share=True, server_name="0.0.0.0", auth=("django", "1234"))