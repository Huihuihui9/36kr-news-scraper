# 🤖 36氪新闻AI摘要系统

自动抓取36氪科技新闻，使用AI智能生成摘要，支持Markdown格式输出。

## ✨ 功能特点

- 🔍 **智能抓取**：自动抓取36氪首页热门新闻，并获取文章正文
- 🤖 **AI摘要**：支持 Claude / DeepSeek 双API，自动生成智能摘要
- 📝 **多种格式**：支持Markdown和JSON输出格式
- 📅 **按日期组织**：自动按日期创建目录结构
- ⚡ **异步处理**：支持并发抓取，提高效率
- 🛡️ **反爬虫**：内置请求头和延时策略
- 📊 **详细日志**：完整的运行日志记录

## 🚀 快速开始

### 1. 克隆项目

```bash
git clone https://github.com/Huihuihui9/36kr-news-scraper.git
cd 36kr-news-ai
```

### 2. 创建虚拟环境

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 配置AI API（二选一）

复制配置文件模板：

```bash
cp .env.example .env
```

编辑 `.env` 文件，添加你的Claude API Key：

```bash
CLAUDE_API_KEY=your_api_key_here
```

> 💡 获取API Key: https://console.anthropic.com/

### 5. 运行程序

```bash
# 基础用法 - 抓取10条新闻
python main.py

# 指定抓取数量
python main.py --count 20

# 不使用AI摘要（快速模式）
python main.py --no-summary

# 指定输出目录
python main.py --output ./my_news

# 输出JSON格式
python main.py --format json
```

## 📁 输出结构

```
output/
├── 2024-01-15/
│   ├── news_report.md          # Markdown格式报告
│   ├── news_report.json        # JSON格式报告
│   └── news_data.json          # 原始数据
├── 2024-01-16/
│   ├── news_report.md
│   └── news_data.json
└── ...
```

## 📝 输出示例

### Markdown格式

```markdown
# 📰 36氪新闻摘要 - 2024年01月15日

> 🤖 由AI自动生成 | 抓取时间: 2024-01-15 10:30:00

---

## 1. OpenAI发布GPT-5，性能提升10倍

**来源**: 36氪 | **时间**: 2024-01-15

### AI摘要

OpenAI今日正式发布GPT-5模型，在多项基准测试中表现优异。相比GPT-4，新模型在推理能力、代码生成和多语言理解方面均有显著提升。据悉，GPT-5将首先面向企业用户开放API访问。

### 关键要点

- ✅ 性能提升：推理能力提升10倍
- ✅ 代码能力：支持更复杂的编程任务
- ✅ 多语言：新增20种语言支持
- 📈 商业化：企业版API即将开放

🔗 [阅读原文](https://36kr.com/p/xxx)

---
```

## 🛠️ 项目结构

```
36kr-news-ai/
├── README.md                # 项目说明
├── requirements.txt         # Python依赖
├── .env.example            # 环境变量示例
├── .gitignore              # Git忽略文件
├── main.py                 # 主程序入口
├── config.py               # 配置文件
├── scraper.py              # 新闻抓取模块
├── summarizer.py           # AI摘要模块
├── storage.py              # 存储模块
├── utils.py                # 工具函数
├── output/                 # 输出目录（自动创建）
│   └── .gitkeep
└── logs/                   # 日志目录（自动创建）
    └── .gitkeep
```

## ⚙️ 配置说明

### 环境变量

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| `CLAUDE_API_KEY` | Claude API密钥 | 必填 |
| `OUTPUT_DIR` | 输出目录 | `./output` |
| `MAX_NEWS_COUNT` | 最大抓取数量 | `10` |
| `REQUEST_DELAY` | 请求间隔（秒） | `1` |
| `LOG_LEVEL` | 日志级别 | `INFO` |

### 命令行参数

```bash
python main.py [OPTIONS]

Options:
  --count, -c       抓取新闻数量 (默认: 5)
  --output, -o      输出目录 (默认: ./output)
  --format, -f      输出格式: markdown/json/both (默认: both)
  --no-summary      不生成AI摘要，仅抓取原文
  --no-save-raw     不保存原始JSON数据
  --verbose, -v     显示详细日志
  --help            显示帮助信息
```

## 🔧 开发说明

### 代码风格

- Python 3.9+
- 使用类型注解
- 遵循PEP 8规范
- 详细的文档字符串

### 扩展功能

1. **添加新的新闻源**
   - 在 `scraper.py` 中添加新的爬虫类
   - 继承 `BaseScraper` 类
   - 实现 `scrape()` 方法

2. **自定义摘要提示词**
   - 修改 `summarizer.py` 中的 `SUMMARY_PROMPT`
   - 调整输出格式

3. **添加数据库支持**
   - 在 `storage.py` 中添加数据库存储
   - 推荐使用SQLite或PostgreSQL

## 🐛 常见问题

### Q1: 抓取失败，返回空列表

**原因**: 36氪网站结构可能已更新

**解决**:
1. 检查网络连接
2. 更新 `scraper.py` 中的选择器
3. 查看日志文件获取详细错误

### Q2: API调用失败

**原因**: API Key无效或余额不足

**解决**:
1. 检查 `.env` 文件中的API Key
2. 确认API账户余额
3. 查看API错误日志

### Q3: 编码错误

**原因**: Windows系统默认编码问题

**解决**:
```bash
# 设置环境变量
set PYTHONIOENCODING=utf-8
```

## 📊 性能指标

- **抓取速度**: 约0.5秒/条新闻
- **AI摘要**: 约2-3秒/条（取决于内容长度）
- **并发支持**: 可配置并发数（默认3）

## 🤝 贡献指南

欢迎提交Issue和Pull Request！

1. Fork 项目
2. 创建功能分支 (`git checkout -b feature/xxx`)
3. 提交更改 (`git commit -m 'Add xxx feature'`)
4. 推送到分支 (`git push origin feature/xxx`)
5. 创建 Pull Request

## 📄 许可证

MIT License - 详见 [LICENSE](LICENSE) 文件

## 🙏 致谢

- [36氪](https://36kr.com/) - 新闻数据来源
- [Anthropic](https://www.anthropic.com/) - Claude API
- [BeautifulSoup](https://www.crummy.com/software/BeautifulSoup/) - 网页解析
- [Rich](https://github.com/Textualize/rich/) - 终端美化

## 📞 联系方式

- GitHub Issues: [提交问题](https://github.com/你的用户名/36kr-news-ai/issues)
- Email: your.email@example.com

---

⭐ 如果这个项目对你有帮助，欢迎Star支持！
