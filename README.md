# AI小说框架生成器

基于硅基流动API的网页版小说框架生成工具，支持PDF和Word文件分析，能够根据用户输入和文件内容生成详细的小说框架。

## 功能特点

- **多文件格式支持**：支持上传PDF、Word、TXT、MD等格式文件
- **智能内容分析**：自动提取文件内容并分析，生成相关的小说框架
- **自定义参数**：支持设置小说题材、主角设定、核心冲突、内容倾向等参数
- **多种详细程度**：可选择生成简单（仅大纲）、中等（大纲+人物）、详细（大纲+人物+章节+世界观）的小说框架
- **用户友好界面**：响应式设计，实时错误提示和加载状态，结果复制功能

## 技术栈

- **前端**：HTML5 + Tailwind CSS + JavaScript
- **后端**：Python 3.11 + FastAPI + PyPDF2 + python-docx
- **API**：硅基流动API (GLM-4.7)
- **环境管理**：Conda

## 项目结构

```
story-teller/
├── index.html          # 主HTML文件
├── css/                # CSS目录
│   └── styles.css      # 外部CSS样式文件
├── js/                 # JavaScript目录
│   └── script.js       # 外部JavaScript逻辑文件
├── app.py              # Python后端服务
├── requirements.txt    # Python依赖文件
└── .env                # 环境变量配置文件
```

## 快速开始

### 1. 环境准备

#### 使用Conda创建环境

```bash
# 创建新的conda环境
conda create -n story-teller python=3.11 -y

# 激活环境
conda activate story-teller

# 安装依赖
pip install -r requirements.txt
pip install langchain-text-splitters langchain-community
```

### 2. 配置API密钥

编辑 `.env` 文件，填入你的硅基流动API密钥：

```env
OPENAI_API_KEY=你的API密钥
OPENAI_API_BASE=https://api.siliconflow.cn/v1
```

### 3. 启动后端服务

```bash
conda activate story-teller
python app.py
```

服务将运行在 `http://localhost:8000`

### 4. 打开前端页面

直接在浏览器中打开 `index.html` 文件

## 使用说明

1. **填写基本信息**：
   - 小说题材：如玄幻、都市、仙侠、科幻等
   - 主角设定：如少年修士、社畜程序员、星际舰长等
   - 核心冲突：如复仇、成长、拯救世界、职场逆袭等
   - 小说内容倾向：如轻松搞笑、严肃沉重、悬疑推理、热血战斗等
   - 框架详细程度：选择简单、中等或详细

2. **上传文件（可选）**：
   - 点击文件选择框，选择PDF或Word文件
   - 系统会自动分析文件内容，并将其融入到小说框架中

3. **生成小说框架**：
   - 点击"生成小说框架"按钮
   - 等待系统处理（通常需要几秒钟）
   - 查看生成的小说框架

4. **复制结果**：
   - 点击"复制结果"按钮，将生成的小说框架复制到剪贴板

## 注意事项

- **API密钥**：确保在 `.env` 文件中配置了正确的API密钥
- **文件大小**：系统会自动截断超过10,000字符的文件内容，以避免API请求过大
- **网络连接**：确保网络连接正常，以便能够访问硅基流动API
- **浏览器兼容性**：建议使用现代浏览器（Chrome、Firefox、Edge）以获得最佳体验
- **CORS设置**：后端已配置CORS允许所有跨域请求，生产环境中应设置具体的域名

## 故障排除

### 后端服务启动失败

- 检查Python环境是否正确激活
- 检查依赖是否安装完整
- 检查API密钥是否配置正确

### 文件上传失败

- 检查文件格式是否支持（PDF、Word、TXT、MD）
- 检查文件大小是否过大
- 检查网络连接是否正常

### 生成结果为空或错误

- 检查API密钥是否有效
- 检查网络连接是否正常
- 尝试调整输入参数，确保信息完整

## 许可证

本项目采用MIT许可证。

## 贡献

欢迎提交Issue和Pull Request，帮助改进这个项目。

## 联系方式

如有问题或建议，请联系项目维护者。

---

© 2026 AI小说框架生成器 - 基于硅基流动API# story_teller
