from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from PyPDF2 import PdfReader
from docx import Document
import os
import tempfile
import requests
import dotenv
import logging
import re
from collections import Counter
import time

# 加载环境变量
dotenv.load_dotenv()

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("app.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# 应用配置
class Config:
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
    MAX_CONTENT_LENGTH = 10000
    ALLOWED_EXTENSIONS = {'.txt', '.md', '.doc', '.docx', '.pdf'}
    API_TIMEOUT = 60  # 增加超时时间到60秒

app = FastAPI(
    title="AI小说框架生成器API",
    description="基于硅基流动API的小说框架生成服务，支持PDF和Word文件分析",
    version="1.0.0"
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应设置具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 挂载静态文件服务
app.mount("/css", StaticFiles(directory="./css"), name="css")
app.mount("/js", StaticFiles(directory="./js"), name="js")

# 根路径返回index.html
@app.get("/")
async def root():
    return FileResponse("index.html")

# 全局存储
stored_file_content = ""
stored_file_info = {}

# 工具函数
def validate_file(file: UploadFile) -> None:
    """验证文件有效性"""
    # 检查文件扩展名
    file_extension = os.path.splitext(file.filename)[1].lower()
    if file_extension not in Config.ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"不支持的文件格式。支持的格式：{', '.join(Config.ALLOWED_EXTENSIONS)}"
        )
    
    # 检查文件大小
    file.file.seek(0, 2)  # 移动到文件末尾
    file_size = file.file.tell()
    file.file.seek(0)  # 重置到文件开头
    
    if file_size > Config.MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"文件大小超过限制。最大允许大小：{Config.MAX_FILE_SIZE // (1024 * 1024)}MB"
        )

def extract_text_from_file(file: UploadFile) -> str:
    """从上传的文件中提取文本"""
    file_extension = os.path.splitext(file.filename)[1].lower()
    
    # 创建临时文件
    with tempfile.NamedTemporaryFile(delete=False, suffix=file_extension) as temp_file:
        temp_file.write(file.file.read())
        temp_file_path = temp_file.name
    
    try:
        if file_extension == ".pdf":
            # 解析PDF
            reader = PdfReader(temp_file_path)
            text = ""
            for page_num, page in enumerate(reader.pages, 1):
                page_text = page.extract_text()
                if page_text:
                    text += f"# 第{page_num}页\n{page_text}\n\n"
        elif file_extension in [".doc", ".docx"]:
            # 解析Word
            doc = Document(temp_file_path)
            text = ""
            for para_num, paragraph in enumerate(doc.paragraphs, 1):
                if paragraph.text.strip():
                    text += f"{paragraph.text}\n"
        else:
            # 处理文本文件
            with open(temp_file_path, "r", encoding="utf-8", errors="ignore") as f:
                text = f.read()
    finally:
        # 删除临时文件
        os.unlink(temp_file_path)
    
    return text

def analyze_text(text: str) -> dict:
    """分析文本内容"""
    # 基本统计
    total_chars = len(text)
    total_words = len(text.split())
    total_lines = len(text.split('\n'))
    
    # 提取关键词（简单实现）
    # 移除标点符号
    clean_text = re.sub(r'[\s\n\r\t,.;:!?()\[\]{}]', ' ', text)
    words = [word.lower() for word in clean_text.split() if len(word) > 2]
    word_counts = Counter(words)
    top_keywords = [word for word, _ in word_counts.most_common(10)]
    
    # 检测文本语言（简单实现）
    chinese_chars = len(re.findall(r'[\u4e00-\u9fa5]', text))
    is_chinese = chinese_chars / total_chars > 0.5 if total_chars > 0 else True
    
    return {
        "total_chars": total_chars,
        "total_words": total_words,
        "total_lines": total_lines,
        "top_keywords": top_keywords,
        "is_chinese": is_chinese
    }

# API端点
@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "timestamp": time.time(),
        "service": "AI小说框架生成器"
    }

@app.get("/status")
async def system_status():
    """系统状态"""
    return {
        "status": "running",
        "timestamp": time.time(),
        "allowed_extensions": list(Config.ALLOWED_EXTENSIONS),
        "max_file_size": f"{Config.MAX_FILE_SIZE // (1024 * 1024)}MB",
        "max_content_length": Config.MAX_CONTENT_LENGTH
    }

@app.post("/upload-and-process")
async def upload_and_process(
    file: UploadFile = File(None),
    genre: str = Form(...),
    protagonist: str = Form(...),
    conflict: str = Form(...),
    content_tendency: str = Form(""),
    detail_level: str = Form("medium")
):
    """上传文件并处理，提取文本内容，然后生成小说框架"""
    try:
        # 处理文件（如果有）
        file_content = ""
        file_info = {}
        
        if file:
            logger.info(f"开始处理文件: {file.filename}")
            
            # 验证文件
            validate_file(file)
            
            # 提取文件内容
            file_content = extract_text_from_file(file)
            
            # 限制文件内容长度
            if len(file_content) > Config.MAX_CONTENT_LENGTH:
                file_content = file_content[:Config.MAX_CONTENT_LENGTH] + "\n...（内容过长，已截断）"
            
            # 分析文本
            text_analysis = analyze_text(file_content)
            
            # 存储文件内容和信息
            global stored_file_content, stored_file_info
            stored_file_content = file_content
            stored_file_info = {
                "filename": file.filename,
                "content_length": len(file_content),
                "analysis": text_analysis,
                "timestamp": time.time()
            }
            
            logger.info(f"文件处理完成: {file.filename}, 内容长度: {len(file_content)}")
        
        # 构建系统提示
        system_prompt = "你是一个专业的小说框架生成器，根据用户提供的信息生成详细的小说框架。请遵循以下格式要求：\n"
        system_prompt += "1. 使用清晰的层级结构，如：故事梗概、人物设定、世界观、章节大纲等\n"
        system_prompt += "2. 每个部分使用标题（如\"### 故事梗概\"）\n"
        system_prompt += "3. 使用自然的分点形式，避免使用*等特殊符号\n"
        system_prompt += "4. 语言流畅，符合小说写作规范\n"
        system_prompt += "5. 内容详细具体，具有可操作性\n"
        system_prompt += "6. 避免生成与小说框架无关的内容"
        
        # 构建用户提示
        user_prompt = f"请为以下小说生成框架：\n"
        user_prompt += f"题材：{genre}\n"
        user_prompt += f"主角设定：{protagonist}\n"
        user_prompt += f"核心冲突：{conflict}\n"
        user_prompt += f"内容倾向：{content_tendency or '无特殊倾向'}\n"
        user_prompt += f"详细程度：{'仅大纲' if detail_level == 'simple' else '大纲+人物' if detail_level == 'medium' else '大纲+人物+章节+世界观'}\n"
        
        if file_content:
            user_prompt += f"\n导入文件内容：\n{file_content}\n\n"
            user_prompt += "请分析上述文件内容，提取关键信息，并围绕这些信息生成小说框架。\n"
        
        user_prompt += "\n格式要求：\n"
        user_prompt += "- 使用清晰的层级结构和标题\n"
        user_prompt += "- 自然分点，避免特殊符号\n"
        user_prompt += "- 语言流畅，符合小说写作规范\n"
        user_prompt += "- 内容详细具体，具有可操作性\n"
        user_prompt += "- 内容风格符合指定的倾向\n"
        
        if file_content:
            user_prompt += "- 框架内容应与导入文件的主题和风格保持一致"
        
        # 调用硅基流动API
        api_key = os.getenv("OPENAI_API_KEY", "sk-obtnbcqygokdbogqeoyqvddrooqzsjcwrdkubinijslghnaj")
        
        logger.info("调用硅基流动API生成小说框架")
        
        # 添加重试机制
        max_retries = 3
        retry_count = 0
        
        while retry_count < max_retries:
            try:
                response = requests.post(
                    "https://api.siliconflow.cn/v1/chat/completions",
                    headers={
                        "Content-Type": "application/json",
                        "Authorization": f"Bearer {api_key}"
                    },
                    json={
                        "model": "Qwen/Qwen3-30B-A3B-Thinking-2507",
                        "messages": [
                            {
                                "role": "system",
                                "content": system_prompt
                            },
                            {
                                "role": "user",
                                "content": user_prompt
                            }
                        ],
                        "temperature": 0.7,
                        "max_tokens": 2000
                    },
                    timeout=Config.API_TIMEOUT
                )
                
                # 解析响应
                if response.status_code == 200:
                    result = response.json()
                    story_framework = result["choices"][0]["message"]["content"]
                    logger.info("小说框架生成成功")
                    return {
                        "success": True,
                        "result": story_framework,
                        "file_info": file_info
                    }
                else:
                    logger.error(f"API调用失败: {response.status_code} - {response.text}")
                    raise HTTPException(
                        status_code=500,
                        detail=f"API调用失败: {response.status_code} - {response.text}"
                    )
            except requests.exceptions.Timeout:
                retry_count += 1
                logger.warning(f"API调用超时，正在重试 ({retry_count}/{max_retries})...")
                if retry_count >= max_retries:
                    raise HTTPException(
                        status_code=504,
                        detail=f"API调用超时，请检查网络连接后重试"
                    )
            except requests.exceptions.RequestException as e:
                logger.error(f"网络请求失败: {str(e)}")
                raise HTTPException(
                    status_code=500,
                    detail=f"网络请求失败: {str(e)}"
                )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"处理失败: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"处理失败: {str(e)}"
        )

@app.get("/file-info")
async def get_file_info():
    """获取最近上传的文件信息"""
    if not stored_file_info:
        raise HTTPException(
            status_code=404,
            detail="未找到最近上传的文件"
        )
    return stored_file_info

@app.post("/generate-story-framework")
async def generate_story_framework(
    genre: str = Form(...),
    protagonist: str = Form(...),
    conflict: str = Form(...),
    content_tendency: str = Form(""),
    detail_level: str = Form("medium")
):
    """生成小说框架"""
    try:
        logger.info(f"开始生成小说框架: 题材={genre}, 主角={protagonist}")
        
        # 获取存储的文件内容（如果有）
        file_content = getattr(globals(), 'stored_file_content', '')
        
        # 构建系统提示
        system_prompt = "你是一个专业的小说框架生成器，根据用户提供的信息生成详细的小说框架。请遵循以下格式要求：\n"
        system_prompt += "1. 使用清晰的层级结构，如：故事梗概、人物设定、世界观、章节大纲等\n"
        system_prompt += "2. 每个部分使用标题（如\"### 故事梗概\"）\n"
        system_prompt += "3. 使用自然的分点形式，避免使用*等特殊符号\n"
        system_prompt += "4. 语言流畅，符合小说写作规范\n"
        system_prompt += "5. 内容详细具体，具有可操作性\n"
        system_prompt += "6. 避免生成与小说框架无关的内容"
        
        # 构建用户提示
        user_prompt = f"请为以下小说生成框架：\n"
        user_prompt += f"题材：{genre}\n"
        user_prompt += f"主角设定：{protagonist}\n"
        user_prompt += f"核心冲突：{conflict}\n"
        user_prompt += f"内容倾向：{content_tendency or '无特殊倾向'}\n"
        user_prompt += f"详细程度：{'仅大纲' if detail_level == 'simple' else '大纲+人物' if detail_level == 'medium' else '大纲+人物+章节+世界观'}\n"
        
        if file_content:
            user_prompt += f"\n导入文件内容：\n{file_content}\n\n"
            user_prompt += "请分析上述文件内容，提取关键信息，并围绕这些信息生成小说框架。\n"
        
        user_prompt += "\n格式要求：\n"
        user_prompt += "- 使用清晰的层级结构和标题\n"
        user_prompt += "- 自然分点，避免特殊符号\n"
        user_prompt += "- 语言流畅，符合小说写作规范\n"
        user_prompt += "- 内容详细具体，具有可操作性\n"
        user_prompt += "- 内容风格符合指定的倾向\n"
        
        if file_content:
            user_prompt += "- 框架内容应与导入文件的主题和风格保持一致"
        
        # 调用硅基流动API
        api_key = os.getenv("OPENAI_API_KEY", "your_api_key")
        
        logger.info("调用硅基流动API生成小说框架")
        
        response = requests.post(
            "https://api.siliconflow.cn/v1/chat/completions",
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}"
            },
            json={
                "model": "zai-org/GLM-4.6V",
                "messages": [
                    {
                        "role": "system",
                        "content": system_prompt
                    },
                    {
                        "role": "user",
                        "content": user_prompt
                    }
                ],
                "temperature": 0.7,
                "max_tokens": 2000
            },
            timeout=Config.API_TIMEOUT
        )
        
        # 解析响应
        if response.status_code == 200:
            result = response.json()
            story_framework = result["choices"][0]["message"]["content"]
            logger.info("小说框架生成成功")
            return {"story_framework": story_framework}
        else:
            logger.error(f"API调用失败: {response.status_code} - {response.text}")
            raise HTTPException(
                status_code=500,
                detail=f"API调用失败: {response.status_code} - {response.text}"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"生成小说框架失败: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"生成小说框架失败: {str(e)}"
        )

# 异常处理
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    logger.error(f"未处理的异常: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={"detail": "服务器内部错误"}
    )

if __name__ == "__main__":
    import uvicorn
    logger.info("启动AI小说框架生成器后端服务")
    uvicorn.run(app, host="0.0.0.0", port=8080)
