// 全局变量
let selectedFile = null;

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', function() {
    initializeUpload();
});

// 初始化上传功能
function initializeUpload() {
    const uploadArea = document.getElementById('uploadArea');
    const fileInput = document.getElementById('fileInput');

    // 点击上传区域
    uploadArea.addEventListener('click', () => {
        if (uploadArea.style.display !== 'none') {
            fileInput.click();
        }
    });

    // 文件选择
    fileInput.addEventListener('change', handleFileSelect);

    // 拖拽上传
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.classList.add('drag-over');
    });

    uploadArea.addEventListener('dragleave', () => {
        uploadArea.classList.remove('drag-over');
    });

    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.classList.remove('drag-over');
        
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            handleFile(files[0]);
        }
    });
}

// 处理文件选择
function handleFileSelect(e) {
    const files = e.target.files;
    if (files.length > 0) {
        handleFile(files[0]);
    }
}

// 处理文件
function handleFile(file) {
    // 验证文件类型
    if (!file.type.startsWith('image/')) {
        showError('请选择图片文件（PNG, JPG, JPEG）');
        return;
    }

    selectedFile = file;

    // 显示预览
    const reader = new FileReader();
    reader.onload = function(e) {
        const previewImage = document.getElementById('previewImage');
        previewImage.src = e.target.result;
        
        document.getElementById('uploadArea').style.display = 'none';
        document.getElementById('previewArea').style.display = 'block';
    };
    reader.readAsDataURL(file);

    // 清除之前的结果
    hideResults();
}

// 清除图片
function clearImage() {
    selectedFile = null;
    document.getElementById('uploadArea').style.display = 'block';
    document.getElementById('previewArea').style.display = 'none';
    document.getElementById('fileInput').value = '';
    hideResults();
}

// 处理图片
async function processImage(mode) {
    if (!selectedFile) {
        showError('请先选择一张图片');
        return;
    }

    showLoading();

    try {
        const formData = new FormData();
        formData.append('file', selectedFile);

        let endpoint = '/api/image-to-latex';
        if (mode === 'full') {
            endpoint = '/api/full-process';
        }

        const response = await fetch(endpoint, {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (data.success) {
            displayResults(data, mode === 'full');
        } else {
            showError(data.error || '处理失败');
        }
    } catch (error) {
        showError('请求失败: ' + error.message);
    } finally {
        hideLoading();
    }
}

// 翻译LaTeX文本
async function translateLatex() {
    const latexInput = document.getElementById('latexInput').value.trim();
    
    if (!latexInput) {
        showError('请输入LaTeX文本');
        return;
    }

    showLoading();

    try {
        const response = await fetch('/api/translate-latex', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                latex: latexInput
            })
        });

        const data = await response.json();

        if (data.success) {
            displayResults({
                latex: data.original,
                translated: data.translated
            }, true);
        } else {
            showError(data.error || '翻译失败');
        }
    } catch (error) {
        showError('请求失败: ' + error.message);
    } finally {
        hideLoading();
    }
}

// 显示结果
function displayResults(data, showTranslation) {
    hideError();
    
    const resultContent = document.getElementById('resultContent');
    const latexResult = document.getElementById('latexResult');
    const formulaRender = document.getElementById('formulaRender');
    const translationBlock = document.getElementById('translationBlock');
    const translationResult = document.getElementById('translationResult');
    const translationRenderBlock = document.getElementById('translationRenderBlock');
    const translationRender = document.getElementById('translationRender');

    // 显示LaTeX原文
    latexResult.textContent = data.latex;
    formulaRender.innerHTML = formatLatexForDisplay(data.latex);

    // 如果有翻译
    if (showTranslation && data.translated) {
        translationBlock.style.display = 'block';
        translationRenderBlock.style.display = 'block';
        translationResult.textContent = data.translated;
        translationRender.innerHTML = formatLatexForDisplay(data.translated);
    } else {
        translationBlock.style.display = 'none';
        translationRenderBlock.style.display = 'none';
    }

    resultContent.style.display = 'block';

    // 触发MathJax渲染
    if (window.MathJax) {
        MathJax.typesetPromise([formulaRender, translationRender]).catch((err) => {
            console.error('MathJax渲染错误:', err);
        });
    }
}

// 格式化LaTeX以便显示
function formatLatexForDisplay(text) {
    // 将行内公式 $...$ 和行间公式 $$...$$ 转换为MathJax可以渲染的格式
    // 确保使用 \( \) 和 \[ \] 格式
    let formatted = text;
    
    // 处理行间公式 $$...$$
    formatted = formatted.replace(/\$\$(.*?)\$\$/g, '\\[$1\\]');
    
    // 处理行内公式 $...$
    formatted = formatted.replace(/\$(.*?)\$/g, '\\($1\\)');
    
    return formatted;
}

// 复制文本
function copyText(elementId) {
    const element = document.getElementById(elementId);
    const text = element.textContent;

    navigator.clipboard.writeText(text).then(() => {
        // 显示复制成功提示
        const btn = event.target;
        const originalText = btn.textContent;
        btn.textContent = '✓ 已复制';
        btn.style.background = '#10b981';
        
        setTimeout(() => {
            btn.textContent = originalText;
            btn.style.background = '';
        }, 2000);
    }).catch(err => {
        showError('复制失败: ' + err.message);
    });
}

// 显示加载状态
function showLoading() {
    document.getElementById('loading').style.display = 'block';
    document.getElementById('resultContent').style.display = 'none';
    document.getElementById('errorMessage').style.display = 'none';
    
    // 禁用按钮
    document.getElementById('btnLatex').disabled = true;
    document.getElementById('btnFull').disabled = true;
}

// 隐藏加载状态
function hideLoading() {
    document.getElementById('loading').style.display = 'none';
    
    // 启用按钮
    document.getElementById('btnLatex').disabled = false;
    document.getElementById('btnFull').disabled = false;
}

// 显示错误
function showError(message) {
    const errorMessage = document.getElementById('errorMessage');
    const errorText = document.getElementById('errorText');
    
    errorText.textContent = message;
    errorMessage.style.display = 'block';
    
    document.getElementById('resultContent').style.display = 'none';
    document.getElementById('loading').style.display = 'none';
}

// 隐藏错误
function hideError() {
    document.getElementById('errorMessage').style.display = 'none';
}

// 隐藏结果
function hideResults() {
    document.getElementById('resultContent').style.display = 'none';
    document.getElementById('errorMessage').style.display = 'none';
}

