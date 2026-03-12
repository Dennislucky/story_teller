// API配置
const API_CONFIG = {
    // 后端服务地址
    backendUrl: 'http://localhost:8080',
    // 硅基流动API地址
    siliconFlowUrl: 'https://api.siliconflow.cn/v1',
    // API Key
    apiKey: 'your_api_key'
};

// 页面加载完成后执行
document.addEventListener('DOMContentLoaded', function() {
    // 初始化事件监听器
    initEventListeners();
});

// 初始化事件监听器
function initEventListeners() {
    // 文件上传事件监听
    const fileUpload = document.getElementById('file-upload');
    fileUpload.addEventListener('change', handleFileUpload);
    
    // 表单提交事件监听
    const storyForm = document.getElementById('story-form');
    storyForm.addEventListener('submit', handleFormSubmit);
    
    // 复制按钮事件监听
    const copyButton = document.getElementById('copy-button');
    copyButton.addEventListener('click', copyResult);
    
    // 生成新框架按钮事件监听
    const newFrameworkButton = document.getElementById('new-framework-button');
    newFrameworkButton.addEventListener('click', resetForm);
    
    // 重试按钮事件监听
    const retryButton = document.getElementById('retry-button');
    retryButton.addEventListener('click', resetForm);
}

// 处理文件上传
function handleFileUpload(event) {
    const file = event.target.files[0];
    const fileNameElement = document.getElementById('file-name');
    
    if (file) {
        fileNameElement.textContent = `已选择文件: ${file.name}`;
        fileNameElement.classList.remove('hidden');
    } else {
        fileNameElement.classList.add('hidden');
    }
}

// 处理表单提交
async function handleFormSubmit(event) {
    event.preventDefault();
    
    // 显示加载状态
    showLoading();
    
    try {
        // 收集表单数据
        const formData = new FormData();
        formData.append('genre', document.getElementById('genre').value);
        formData.append('protagonist', document.getElementById('protagonist').value);
        formData.append('conflict', document.getElementById('conflict').value);
        formData.append('content_tendency', document.getElementById('content-tendency').value);
        formData.append('detail_level', document.getElementById('detail-level').value);
        
        // 添加文件（如果有）
        const fileInput = document.getElementById('file-upload');
        if (fileInput.files.length > 0) {
            formData.append('file', fileInput.files[0]);
        }
        
        // 调用后端API，添加超时设置
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), 60000); // 60秒超时
        
        const response = await fetch(`${API_CONFIG.backendUrl}/upload-and-process`, {
            method: 'POST',
            body: formData,
            signal: controller.signal
        });
        
        clearTimeout(timeoutId);
        
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        
        // 处理API响应
        if (data.success) {
            // 显示结果
            showResult(data.result);
            
            // 显示成功消息
            showMessage('success', '小说框架生成成功！');
        } else {
            // 显示错误消息
            showError(data.error || '生成小说框架失败');
        }
    } catch (error) {
        console.error('Error:', error);
        if (error.name === 'AbortError') {
            showError('操作超时: 服务器处理请求的时间过长，请稍后重试');
        } else {
            showError(`发生错误: ${error.message}`);
        }
    } finally {
        // 隐藏加载状态
        hideLoading();
    }
}

// 显示加载状态
function showLoading() {
    document.getElementById('loading-section').classList.remove('hidden');
    document.getElementById('result-section').classList.add('hidden');
    document.getElementById('error-section').classList.add('hidden');
}

// 隐藏加载状态
function hideLoading() {
    document.getElementById('loading-section').classList.add('hidden');
}

// 显示结果
function showResult(result) {
    const resultContent = document.getElementById('result-content');
    resultContent.textContent = result;
    
    document.getElementById('result-section').classList.remove('hidden');
    document.getElementById('error-section').classList.add('hidden');
}

// 显示错误
function showError(message) {
    const errorMessage = document.getElementById('error-message');
    errorMessage.textContent = message;
    
    document.getElementById('error-section').classList.remove('hidden');
    document.getElementById('result-section').classList.add('hidden');
}

// 显示消息
function showMessage(type, message) {
    if (type === 'success') {
        const successMessage = document.getElementById('success-message');
        successMessage.textContent = message;
        document.getElementById('success-section').classList.remove('hidden');
        
        // 3秒后隐藏成功消息
        setTimeout(() => {
            document.getElementById('success-section').classList.add('hidden');
        }, 3000);
    }
}

// 复制结果
function copyResult() {
    const resultContent = document.getElementById('result-content');
    const textToCopy = resultContent.textContent;
    
    navigator.clipboard.writeText(textToCopy)
        .then(() => {
            // 显示复制成功消息
            const copySuccess = document.getElementById('copy-success');
            copySuccess.classList.remove('hidden');
            
            // 2秒后隐藏消息
            setTimeout(() => {
                copySuccess.classList.add('hidden');
            }, 2000);
        })
        .catch(err => {
            console.error('复制失败:', err);
            showError('复制失败，请手动复制');
        });
}

// 重置表单
function resetForm() {
    // 重置表单
    document.getElementById('story-form').reset();
    
    // 隐藏结果和错误
    document.getElementById('result-section').classList.add('hidden');
    document.getElementById('error-section').classList.add('hidden');
    
    // 重置文件上传
    const fileInput = document.getElementById('file-upload');
    fileInput.value = '';
    
    // 隐藏文件名
    const fileNameElement = document.getElementById('file-name');
    fileNameElement.classList.add('hidden');
}

// 调用硅基流动API生成小说框架
async function generateStoryFramework(prompt, fileContent = '') {
    try {
        const response = await fetch(`${API_CONFIG.siliconFlowUrl}/chat/completions`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${API_CONFIG.apiKey}`
            },
            body: JSON.stringify({
                model: 'siliconflow/glm-4.7',
                messages: [
                    {
                        role: 'system',
                        content: '你是一个专业的小说框架生成器，擅长根据用户提供的信息生成详细的小说框架。'
                    },
                    {
                        role: 'user',
                        content: `根据以下信息生成一个详细的小说框架：\n${prompt}\n\n${fileContent ? `参考文件内容：\n${fileContent}` : ''}`
                    }
                ],
                max_tokens: 2000,
                temperature: 0.7
            })
        });
        
        if (!response.ok) {
            throw new Error(`API error! status: ${response.status}`);
        }
        
        const data = await response.json();
        return data.choices[0].message.content;
    } catch (error) {
        console.error('API call error:', error);
        throw error;
    }
}

// 生成提示词
function generatePrompt(genre, protagonist, conflict, contentTendency, detailLevel) {
    // 详细程度描述
    const detailDesc = detailLevel === 'simple' ? '仅大纲' : detailLevel === 'medium' ? '大纲+人物' : '大纲+人物+章节+世界观';
    
    // 构建提示词
    let prompt = `请生成一个${genre}小说的${detailDesc}，要求如下：\n`;
    prompt += `1. 小说题材：${genre}\n`;
    prompt += `2. 主角设定：${protagonist}\n`;
    prompt += `3. 核心冲突：${conflict}\n`;
    
    if (contentTendency) {
        prompt += `4. 内容倾向：${contentTendency}\n`;
    }
    
    prompt += `\n请按照以下格式输出：\n`;
    
    if (detailLevel === 'simple') {
        prompt += `【故事大纲】\n- 简要描述故事的主要情节和发展\n`;
    } else if (detailLevel === 'medium') {
        prompt += `【故事大纲】\n- 简要描述故事的主要情节和发展\n\n`;
        prompt += `【人物设定】\n- 主角：详细描述主角的背景、性格、目标\n- 配角：简要描述重要配角的设定\n`;
    } else {
        prompt += `【故事大纲】\n- 详细描述故事的主要情节和发展\n\n`;
        prompt += `【人物设定】\n- 主角：详细描述主角的背景、性格、目标\n- 配角：简要描述重要配角的设定\n\n`;
        prompt += `【章节规划】\n- 第1章：章节标题和主要内容\n- 第2章：章节标题和主要内容\n- 以此类推，至少5章\n\n`;
        prompt += `【世界观设定】\n- 世界背景：描述故事发生的世界\n- 规则设定：描述世界的规则和设定\n`;
    }
    
    return prompt;
}

// 显示文件分析信息
function showFileInfo(fileInfo) {
    const fileInfoContent = document.getElementById('file-info-content');
    fileInfoContent.innerHTML = '';
    
    if (fileInfo) {
        const infoHTML = `
            <div class="grid grid-cols-2 gap-4">
                <div>
                    <p class="font-medium">文件名：</p>
                    <p>${fileInfo.filename}</p>
                </div>
                <div>
                    <p class="font-medium">文件类型：</p>
                    <p>${fileInfo.file_type}</p>
                </div>
                <div>
                    <p class="font-medium">文件大小：</p>
                    <p>${fileInfo.file_size} bytes</p>
                </div>
                <div>
                    <p class="font-medium">文本长度：</p>
                    <p>${fileInfo.text_length} 字符</p>
                </div>
                <div>
                    <p class="font-medium">关键词：</p>
                    <p>${fileInfo.keywords.join(', ')}</p>
                </div>
            </div>
        `;
        
        fileInfoContent.innerHTML = infoHTML;
        document.getElementById('file-info-section').classList.remove('hidden');
    }
}

// 隐藏文件分析信息
function hideFileInfo() {
    document.getElementById('file-info-section').classList.add('hidden');
}

// 错误处理函数
function handleError(error) {
    console.error('Error:', error);
    showError(`发生错误: ${error.message || '未知错误'}`);
}

// 验证文件
function validateFile(file) {
    const maxSize = 10 * 1024 * 1024; // 10MB
    const allowedTypes = ['.txt', '.md', '.doc', '.docx', '.pdf'];
    
    // 检查文件大小
    if (file.size > maxSize) {
        throw new Error('文件大小超过限制（最大10MB）');
    }
    
    // 检查文件类型
    const fileExtension = '.' + file.name.split('.').pop().toLowerCase();
    if (!allowedTypes.includes(fileExtension)) {
        throw new Error('不支持的文件类型，请上传TXT、MD、DOC、DOCX或PDF文件');
    }
    
    return true;
}