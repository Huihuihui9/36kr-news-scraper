#!/usr/bin/env python3
"""
快速启动脚本

用于快速测试和验证项目配置
"""

import sys
from pathlib import Path

def check_environment():
    """检查环境配置"""
    print("🔍 检查环境配置...\n")

    # 检查Python版本
    python_version = sys.version_info
    print(f"✅ Python版本: {python_version.major}.{python_version.minor}.{python_version.micro}")

    if python_version.major < 3 or (python_version.major == 3 and python_version.minor < 9):
        print("❌ 需要Python 3.9或更高版本")
        return False

    # 检查依赖包
    required_packages = [
        'requests',
        'beautifulsoup4',
        'lxml',
        'anthropic',
        'python-dotenv',
        'rich',
        'click'
    ]

    print("\n📦 检查依赖包...")
    missing_packages = []

    for package in required_packages:
        try:
            package_name = package.replace('-', '_').split('[')[0]
            __import__(package_name)
            print(f"   ✅ {package}")
        except ImportError:
            print(f"   ❌ {package} - 未安装")
            missing_packages.append(package)

    if missing_packages:
        print(f"\n⚠️  缺少 {len(missing_packages)} 个依赖包")
        print("请运行: pip install -r requirements.txt")
        return False

    # 检查.env文件
    print("\n🔑 检查配置文件...")
    env_file = Path('.env')
    env_example = Path('.env.example')

    if not env_file.exists():
        if env_example.exists():
            print("   ⚠️  .env 文件不存在")
            print("   💡 请复制 .env.example 为 .env 并配置API Key")
            print("   命令: cp .env.example .env")
        else:
            print("   ❌ 配置文件缺失")
        return False
    else:
        print("   ✅ .env 文件存在")

        # 检查API Key
        from dotenv import load_dotenv
        import os
        load_dotenv()
        api_key = os.getenv('CLAUDE_API_KEY', '')

        if api_key and api_key != 'your_api_key_here':
            print("   ✅ CLAUDE_API_KEY 已配置")
        else:
            print("   ⚠️  CLAUDE_API_KEY 未配置或为默认值")
            print("   💡 AI摘要功能将使用简单模式")

    # 检查目录结构
    print("\n📁 检查目录结构...")
    required_dirs = ['output', 'logs']

    for dir_name in required_dirs:
        dir_path = Path(dir_name)
        if not dir_path.exists():
            dir_path.mkdir(parents=True, exist_ok=True)
            print(f"   ✅ 创建目录: {dir_name}/")
        else:
            print(f"   ✅ 目录存在: {dir_name}/")

    print("\n" + "="*50)
    print("✅ 环境检查完成!")
    print("="*50)

    return True


def run_quick_test():
    """运行快速测试"""
    print("\n🚀 运行快速测试...\n")

    try:
        # 测试导入
        print("1. 测试模块导入...")
        from config import config
        from utils import print_success
        from scraper import scraper
        from summarizer import summarizer
        from storage import storage
        print("   ✅ 所有模块导入成功")

        # 测试配置
        print("\n2. 测试配置加载...")
        print(f"   ✅ 输出目录: {config.OUTPUT_DIR}")
        print(f"   ✅ 日志目录: {config.LOG_DIR}")

        # 测试存储
        print("\n3. 测试存储功能...")
        test_dir = config.OUTPUT_DIR / "test"
        test_dir.mkdir(parents=True, exist_ok=True)
        test_file = test_dir / "test.txt"
        test_file.write_text("测试文件", encoding="utf-8")
        print(f"   ✅ 文件写入成功: {test_file}")

        # 清理测试文件
        test_file.unlink()
        test_dir.rmdir()
        print("   ✅ 测试文件已清理")

        print("\n" + "="*50)
        print("✅ 快速测试通过!")
        print("="*50)

        return True

    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def show_next_steps():
    """显示下一步操作"""
    print("""
╔════════════════════════════════════════════════════════════╗
║                    📝 下一步操作                            ║
╠════════════════════════════════════════════════════════════╣
║                                                            ║
║  1. 配置API Key:                                           ║
║     • 编辑 .env 文件                                        ║
║     • 添加你的 Claude API Key                               ║
║     • 获取地址: https://console.anthropic.com/              ║
║                                                            ║
║  2. 运行程序:                                               ║
║     • 基础模式: python main.py                              ║
║     • 指定数量: python main.py --count 20                   ║
║     • 无AI摘要: python main.py --no-summary                 ║
║     • 演示模式: python main.py --demo                       ║
║                                                            ║
║  3. 查看结果:                                               ║
║     • 输出目录: ./output/                                   ║
║     • Markdown报告: ./output/2024-XX-XX/news_report.md      ║
║     • JSON数据: ./output/2024-XX-XX/news_report.json        ║
║                                                            ║
║  4. 推送到GitHub:                                           ║
║     • git add .                                             ║
║     • git commit -m "完成第一个项目"                         ║
║     • git push origin main                                  ║
║                                                            ║
╚════════════════════════════════════════════════════════════╝
    """)


def main():
    """主函数"""
    print("="*50)
    print("🤖 36氪新闻AI摘要系统 - 快速启动")
    print("="*50 + "\n")

    # 检查环境
    if not check_environment():
        print("\n❌ 环境检查失败，请解决上述问题后重试")
        sys.exit(1)

    # 运行快速测试
    if not run_quick_test():
        print("\n❌ 快速测试失败，请检查代码")
        sys.exit(1)

    # 显示下一步操作
    show_next_steps()

    # 询问是否立即运行
    try:
        response = input("\n是否立即运行程序? (y/n): ").strip().lower()
        if response in ('y', 'yes', '是'):
            import subprocess
            subprocess.run([sys.executable, 'main.py'])
    except KeyboardInterrupt:
        print("\n\n👋 再见!")


if __name__ == "__main__":
    main()
