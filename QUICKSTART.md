# 🚀 快速开始指南

欢迎使用36氪新闻AI摘要系统！本指南将帮助你快速上手。

## 📋 前置要求

- Python 3.9 或更高版本
- Claude API Key (可选，用于AI摘要)
- 网络连接

## ⚡ 5分钟快速开始

### 步骤1: 克隆项目

```bash
git clone https://github.com/你的用户名/36kr-news-ai.git
cd 36kr-news-ai
```

### 步骤2: 创建虚拟环境

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 步骤3: 安装依赖

```bash
pip install -r requirements.txt
```

### 步骤4: 配置环境

```bash
# 复制配置文件
cp .env.example .env

# 编辑 .env 文件，添加你的API Key
# CLAUDE_API_KEY=your_api_key_here
```

### 步骤5: 运行程序

```bash
# 方式1: 使用快速启动脚本（推荐）
python quickstart.py

# 方式2: 直接运行
python main.py

# 方式3: 指定参数运行
python main.py --count 20 --format markdown
```

## 🎯 常用命令

```bash
# 查看帮助
python main.py --help

# 抓取20条新闻
python main.py --count 20

# 不使用AI摘要（快速模式）
python main.py --no-summary

# 仅输出JSON格式
python main.py --format json

# 指定输出目录
python main.py --output ./my_output

# 显示详细日志
python main.py --verbose

# 运行演示模式
python main.py --demo
```

## 📁 输出文件

运行完成后，你会在 `output/` 目录下看到：

```
output/
└── 2024-01-15/
    ├── news_report.md      # Markdown格式报告（推荐）
    ├── news_report.json    # JSON格式报告
    └── news_data.json      # 原始数据
```

### 查看报告

```bash
# Windows
start output\2024-01-15\news_report.md

# Linux/Mac
open output/2024-01-15/news_report.md

# 或者用浏览器打开（如果安装了Markdown插件）
```

## 🔧 常见问题

### Q1: 提示"ModuleNotFoundError"

**原因**: 依赖包未安装

**解决**:
```bash
pip install -r requirements.txt
```

### Q2: 提示"API Key未配置"

**原因**: 未配置Claude API Key

**解决**:
1. 访问 https://console.anthropic.com/
2. 创建API Key
3. 编辑 `.env` 文件，添加: `CLAUDE_API_KEY=your_key`

**临时方案**:
```bash
# 不使用AI摘要，仅抓取原文
python main.py --no-summary
```

### Q3: 抓取失败，返回空列表

**原因**: 网络问题或网站结构变化

**解决**:
1. 检查网络连接
2. 程序会自动使用示例数据演示功能
3. 查看日志文件获取详细错误信息

### Q4: 中文乱码

**原因**: 编码问题

**解决**:
```bash
# Windows
set PYTHONIOENCODING=utf-8
chcp 65001

# Linux/Mac
export PYTHONIOENCODING=utf-8
```

### Q5: 权限错误

**原因**: 目录写入权限不足

**解决**:
```bash
# Linux/Mac
chmod -R 755 output/ logs/

# Windows: 以管理员身份运行
```

## 🎓 学习建议

### 第1天: 运行和理解

1. ✅ 运行快速启动脚本
2. ✅ 查看输出的Markdown报告
3. ✅ 阅读代码注释，理解整体结构

### 第2天: 深入代码

1. ✅ 阅读 `scraper.py` - 理解网页抓取
2. ✅ 阅读 `summarizer.py` - 理解API调用
3. ✅ 阅读 `storage.py` - 理解数据存储

### 第3天: 动手修改

1. ✅ 修改抓取数量
2. ✅ 调整摘要提示词
3. ✅ 添加新的输出格式

### 第4天: 扩展功能

1. ✅ 添加新的新闻源
2. ✅ 实现数据库存储
3. ✅ 添加Web界面

## 📚 相关资源

- [Python官方文档](https://docs.python.org/3/)
- [BeautifulSoup文档](https://www.crummy.com/software/BeautifulSoup/bs4/doc/)
- [Anthropic API文档](https://docs.anthropic.com/claude)
- [Rich库文档](https://rich.readthedocs.io/)

## 💡 进阶玩法

### 1. 定时任务

使用cron（Linux/Mac）或任务计划程序（Windows）定时运行：

```bash
# Linux/Mac: 每天早上8点运行
0 8 * * * cd /path/to/project && python main.py --count 30

# Windows: 使用任务计划程序
# 创建基本任务 -> 设置触发器 -> 设置操作
```

### 2. 集成到其他项目

```python
from scraper import scraper
from summarizer import summarizer

# 在你的代码中使用
news_list = scraper.fetch_hot_news(10)
news_with_summary = summarizer.summarize_batch(news_list)
```

### 3. 自定义新闻源

```python
# 继承NewsScraper类
class MyScraper(NewsScraper):
    def fetch_hot_news(self, count=10):
        # 实现你的抓取逻辑
        pass
```

## 🆘 获取帮助

遇到问题？

1. 查看本文档的"常见问题"部分
2. 查看 `logs/` 目录下的日志文件
3. 在GitHub上提交Issue
4. 查看代码注释

## ✅ 检查清单

在提交代码前，确保：

- [ ] 程序能正常运行
- [ ] 所有依赖已添加到 `requirements.txt`
- [ ] `.env` 文件已添加到 `.gitignore`
- [ ] README.md 已更新
- [ ] 代码有适当的注释
- [ ] 输出文件在 `.gitignore` 中

---

🎉 **恭喜！** 你已经完成了第一个AI项目！

下一步：将代码推送到GitHub，然后开始学习LangChain！
