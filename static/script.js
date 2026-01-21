// 全局变量
let currentMode = 'full'; // full, latex, doc, pdf, translate
let selectedFile = null;

// DOM元素
const uploadBox = document.getElementById('uploadBox');
const fileInput = document.getElementById('fileInput');
const previewBox = document.getElementById('previewBox');
const preview = document.getElementById('preview');
const removeBtn = document.getElementById('removeBtn');
const processBtn = document.getElementById('processBtn');
const resultsSection = document.getElementById('resultsSection');
const uploadSection = document.getElementById('uploadSection');
const textInputSection = document.getElementById('textInputSection');
const textInput = document.getElementById('textInput');
const translationDirection = document.getElementById('translationDirection');
const directionSelect = document.getElementById('directionSelect');

// 模式切换
document.querySelectorAll('.mode-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        document.querySelectorAll('.mode-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        currentMode = btn.dataset.mode;
        resetUI();
        updateUI();
    });
});

// 更新UI根据模式
function updateUI() {
    const isTranslateMode = currentMode === 'translate';
    const isDocumentMode = currentMode === 'doc' || currentMode === 'pdf';
    
    // 显示/隐藏上传区域
    uploadSection.style.display = isTranslateMode ? 'none' : 'block';
    
    // 显示/隐藏文本输入区域和翻译方向
    textInputSection.style.display = isTranslateMode ? 'block' : 'none';
    translationDirection.style.display = isTranslateMode ? 'block' : 'none';
    
    // 更新上传提示文本
    if (currentMode === 'doc') {
        uploadBox.querySelector('.upload-text').textContent = '拖拽Word文档到这里或点击选择';
        uploadBox.querySelector('.upload-hint').textContent = '支持 DOC, DOCX 格式';
        fileInput.accept = '.doc,.docx';
    } else if (currentMode === 'pdf') {
        uploadBox.querySelector('.upload-text').textContent = '拖拽PDF文档到这里或点击选择';
        uploadBox.querySelector('.upload-hint').textContent = '支持 PDF 格式';
        fileInput.accept = '.pdf';
    } else {
        uploadBox.querySelector('.upload-text').textContent = '拖拽图片到这里或点击选择';
        uploadBox.querySelector('.upload-hint').textContent = '支持 PNG, JPG, JPEG 格式';
        fileInput.accept = 'image/*';
    }
    
    // 更新按钮状态
    updateProcessButton();
}

// 更新处理按钮状态
function updateProcessButton() {
    const isTranslateMode = currentMode === 'translate';
    if (isTranslateMode) {
        processBtn.disabled = !textInput.value.trim();
    } else {
        processBtn.disabled = !selectedFile;
    }
}

// 文本输入监听
textInput.addEventListener('input', updateProcessButton);

// 重置UI
function resetUI() {
    selectedFile = null;
    previewBox.style.display = 'none';
    uploadBox.style.display = 'block';
    resultsSection.style.display = 'none';
    textInput.value = '';
    processBtn.disabled = true;
}

// 点击上传框
uploadBox.addEventListener('click', () => {
    fileInput.click();
});

// 文件选择
fileInput.addEventListener('change', (e) => {
    const file = e.target.files[0];
    if (file) {
        handleFile(file);
    }
});

// 拖拽上传
uploadBox.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadBox.classList.add('dragover');
});

uploadBox.addEventListener('dragleave', () => {
    uploadBox.classList.remove('dragover');
});

uploadBox.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadBox.classList.remove('dragover');
    const file = e.dataTransfer.files[0];
    if (file) {
        handleFile(file);
    }
});

// 处理文件
function handleFile(file) {
    const isImageMode = currentMode === 'full' || currentMode === 'latex';
    const isDocMode = currentMode === 'doc';
    const isPdfMode = currentMode === 'pdf';
    
    // 验证文件类型
    if (isImageMode && !file.type.startsWith('image/')) {
        alert('请选择图片文件！');
        return;
    }
    
    if (isDocMode && !file.name.match(/\.(doc|docx)$/i)) {
        alert('请选择Word文档（.doc或.docx）！');
        return;
    }
    
    if (isPdfMode && file.type !== 'application/pdf') {
        alert('请选择PDF文件！');
        return;
    }
    
    selectedFile = file;
    
    // 只有图片模式才显示预览
    if (isImageMode) {
        const reader = new FileReader();
        reader.onload = (e) => {
            preview.src = e.target.result;
            uploadBox.style.display = 'none';
            previewBox.style.display = 'block';
        };
        reader.readAsDataURL(file);
    } else {
        // 文档模式显示文件名
        uploadBox.querySelector('.upload-text').textContent = `已选择: ${file.name}`;
        uploadBox.classList.add('file-selected');
    }
    
    processBtn.disabled = false;
}

// 移除文件
removeBtn.addEventListener('click', (e) => {
    e.stopPropagation();
    resetUI();
    updateUI();
});

// 处理按钮点击
processBtn.addEventListener('click', async () => {
    if (currentMode === 'translate') {
        await handleTranslate();
    } else if (currentMode === 'full') {
        await handleFullProcess();
    } else if (currentMode === 'latex') {
        await handleImageToLatex();
    } else if (currentMode === 'doc') {
        await handleDocToLatex();
    } else if (currentMode === 'pdf') {
        await handlePdfToLatex();
    }
});

// 图片转LaTeX
async function imageToLatex(file) {
    const formData = new FormData();
    formData.append('image', file);
    
    const response = await fetch('/api/image-to-latex', {
        method: 'POST',
        body: formData
    });
    
    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.error || '处理失败');
    }
    
    return await response.json();
}

// 翻译成中文
async function translateToChinese(text) {
    const response = await fetch('/api/translate-to-chinese', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ text })
    });
    
    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.error || '翻译失败');
    }
    
    return await response.json();
}

// 完整处理流程
async function fullProcess(file) {
    const formData = new FormData();
    formData.append('image', file);
    
    const response = await fetch('/api/full-process', {
        method: 'POST',
        body: formData
    });
    
    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.error || '处理失败');
    }
    
    return await response.json();
}

// DOC转LaTeX
async function docToLatex(file) {
    const formData = new FormData();
    formData.append('document', file);
    
    const response = await fetch('/api/doc-to-latex', {
        method: 'POST',
        body: formData
    });
    
    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.error || '处理失败');
    }
    
    return await response.json();
}

// PDF转LaTeX
async function pdfToLatex(file) {
    const formData = new FormData();
    formData.append('document', file);
    
    const response = await fetch('/api/pdf-to-latex', {
        method: 'POST',
        body: formData
    });
    
    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.error || '处理失败');
    }
    
    return await response.json();
}

// 双向翻译
async function bidirectionalTranslate(text, direction) {
    const response = await fetch('/api/translate-bidirectional', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ text, direction })
    });
    
    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.error || '翻译失败');
    }
    
    return await response.json();
}

// 处理：仅图片转LaTeX
async function handleImageToLatex() {
    setLoading(true);
    try {
        const result = await imageToLatex(selectedFile);
        displayResults({
            latex: result.latex
        }, false);
    } catch (error) {
        alert('处理失败：' + error.message);
    } finally {
        setLoading(false);
    }
}

// 处理：完整流程
async function handleFullProcess() {
    setLoading(true);
    try {
        const result = await fullProcess(selectedFile);
        displayResults({
            latex: result.latex,
            translated: result.translated
        }, true);
    } catch (error) {
        alert('处理失败：' + error.message);
    } finally {
        setLoading(false);
    }
}

// 处理：DOC转LaTeX
async function handleDocToLatex() {
    setLoading(true);
    try {
        const result = await docToLatex(selectedFile);
        displayResults({
            original: result.original,
            latex: result.latex,
            translated: result.translated
        }, true, true);
    } catch (error) {
        alert('处理失败：' + error.message);
    } finally {
        setLoading(false);
    }
}

// 处理：PDF转LaTeX
async function handlePdfToLatex() {
    setLoading(true);
    try {
        const result = await pdfToLatex(selectedFile);
        displayResults({
            original: result.original,
            latex: result.latex,
            translated: result.translated
        }, true, true);
    } catch (error) {
        alert('处理失败：' + error.message);
    } finally {
        setLoading(false);
    }
}

// 处理：文本翻译
async function handleTranslate() {
    const text = textInput.value.trim();
    if (!text) {
        alert('请输入要翻译的文本');
        return;
    }
    
    setLoading(true);
    try {
        const direction = directionSelect.value;
        const result = await bidirectionalTranslate(text, direction);
        displayResults({
            original: result.original,
            translated: result.translated
        }, true, false, true);
    } catch (error) {
        alert('翻译失败：' + error.message);
    } finally {
        setLoading(false);
    }
}

// 设置加载状态
function setLoading(loading) {
    const btnText = processBtn.querySelector('.btn-text');
    const spinner = processBtn.querySelector('.spinner');
    
    if (loading) {
        processBtn.disabled = true;
        btnText.textContent = '处理中...';
        spinner.style.display = 'inline-block';
    } else {
        processBtn.disabled = false;
        btnText.textContent = '开始处理';
        spinner.style.display = 'none';
    }
}

// 显示结果
function displayResults(data, showTranslation = true, showOriginal = false, isTranslateMode = false) {
    const originalBox = document.getElementById('originalBox');
    const latexBox = document.getElementById('latexBox');
    const translateBox = document.getElementById('translateBox');
    
    // 显示原文（文档模式或翻译模式）
    if (showOriginal && data.original) {
        originalBox.style.display = 'block';
        document.getElementById('originalResult').textContent = data.original;
    } else {
        originalBox.style.display = 'none';
    }
    
    // 显示LaTeX（非翻译模式）
    if (!isTranslateMode && data.latex) {
        latexBox.style.display = 'block';
        document.getElementById('latexResult').textContent = data.latex;
    } else {
        latexBox.style.display = 'none';
    }
    
    // 显示翻译
    if (showTranslation && data.translated) {
        translateBox.style.display = 'block';
        const translatedResult = document.getElementById('translatedResult');
        translatedResult.textContent = data.translated;
        
        // 更新标题
        if (isTranslateMode) {
            const direction = directionSelect.value;
            if (direction === 'zh-en') {
                translateBox.querySelector('h2').textContent = '🌎 英文翻译';
            } else {
                translateBox.querySelector('h2').textContent = '🌏 中文翻译';
            }
        } else {
            translateBox.querySelector('h2').textContent = '🌏 中文翻译';
        }
        
        // 触发MathJax渲染
        if (window.MathJax) {
            MathJax.typesetPromise([translatedResult]).catch((err) => console.log(err));
        }
    } else {
        translateBox.style.display = 'none';
    }
    
    resultsSection.style.display = 'block';
    
    // 平滑滚动到结果区域
    setTimeout(() => {
        resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }, 100);
}

// 复制到剪贴板
function copyToClipboard(type) {
    let text = '';
    if (type === 'original') {
        text = document.getElementById('originalResult').textContent;
    } else if (type === 'latex') {
        text = document.getElementById('latexResult').textContent;
    } else if (type === 'translated') {
        text = document.getElementById('translatedResult').textContent;
    }
    
    navigator.clipboard.writeText(text).then(() => {
        // 临时改变按钮文本
        const btn = event.target;
        const originalText = btn.textContent;
        btn.textContent = '✓ 已复制';
        btn.style.background = '#48bb78';
        
        setTimeout(() => {
            btn.textContent = originalText;
            btn.style.background = '';
        }, 2000);
    }).catch(err => {
        alert('复制失败：' + err);
    });
}

// 初始化
updateUI();

