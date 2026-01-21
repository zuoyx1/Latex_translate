from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from PIL import Image
import openai
import os
import base64
import io
from dotenv import load_dotenv
from docx import Document
import pdfplumber

# 加载环境变量
load_dotenv()

app = Flask(__name__, static_folder='static')
CORS(app)

# 配置OpenAI API
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
OPENAI_BASE_URL = os.getenv('OPENAI_BASE_URL', 'https://api.openai.com/v1')

# 设置代理环境变量（如果在.env中配置了）
if os.getenv('HTTP_PROXY'):
    os.environ['HTTP_PROXY'] = os.getenv('HTTP_PROXY')
if os.getenv('HTTPS_PROXY'):
    os.environ['HTTPS_PROXY'] = os.getenv('HTTPS_PROXY')

# 创建上传目录
UPLOAD_FOLDER = 'uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

@app.route('/')
def index():
    """主页"""
    return send_from_directory('static', 'index.html')

@app.route('/api/image-to-latex', methods=['POST'])
def image_to_latex():
    """
    接收图片，使用OCR识别文本和数学公式，返回LaTeX格式
    """
    try:
        if 'image' not in request.files:
            return jsonify({'error': '未上传图片'}), 400
        
        file = request.files['image']
        if file.filename == '':
            return jsonify({'error': '文件名为空'}), 400
        
        # 读取图片
        image = Image.open(file.stream)
        
        # 将图片转换为base64
        buffered = io.BytesIO()
        image.save(buffered, format="PNG")
        img_base64 = base64.b64encode(buffered.getvalue()).decode()
        
        # 使用OpenAI Vision API识别图片中的文本和数学公式
        client = openai.OpenAI(
            api_key=OPENAI_API_KEY,
            base_url=OPENAI_BASE_URL
        )
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": """请识别图片中的所有文本内容和数学公式，并将其转换为LaTeX格式。
                            
要求：
1. 普通文本直接输出
2. 数学公式使用LaTeX语法：行内公式用 $...$ 包裹，独立公式用 $$...$$ 包裹
3. 保持原文排版结构
4. 确保数学符号和公式完全准确

请直接输出转换后的LaTeX文本，不要添加任何解释。"""
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/png;base64,{img_base64}"
                            }
                        }
                    ]
                }
            ],
            max_tokens=2000
        )
        
        latex_text = response.choices[0].message.content.strip()
        
        return jsonify({
            'success': True,
            'latex': latex_text
        })
    
    except Exception as e:
        import traceback
        error_detail = traceback.format_exc()
        print(f"=== Error in image_to_latex ===")
        print(error_detail)
        return jsonify({'error': f'处理失败: {str(e)}'}), 500

@app.route('/api/translate-to-chinese', methods=['POST'])
def translate_to_chinese():
    """
    接收LaTeX格式的文本，翻译成中文（如果原文已是中文则不翻译）
    """
    try:
        data = request.get_json()
        latex_text = data.get('text', '')
        
        if not latex_text:
            return jsonify({'error': '文本为空'}), 400
        
        # 使用OpenAI翻译
        client = openai.OpenAI(
            api_key=OPENAI_API_KEY,
            base_url=OPENAI_BASE_URL
        )
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "user",
                    "content": f"""请将以下LaTeX格式的文本翻译成中文。

要求：
1. 如果文本已经是中文，则直接返回原文，不要重复翻译
2. 保持所有LaTeX数学公式不变（包括 $...$ 和 $$...$$）
3. 只翻译普通文本部分
4. 保持原文的段落结构和格式
5. 确保翻译准确、流畅、符合中文表达习惯

原文：
{latex_text}

请直接输出翻译后的文本，不要添加任何解释。"""
                }
            ],
            max_tokens=2000
        )
        
        translated_text = response.choices[0].message.content.strip()
        
        return jsonify({
            'success': True,
            'translated': translated_text
        })
    
    except Exception as e:
        import traceback
        error_detail = traceback.format_exc()
        print(f"=== Error in translate_to_chinese ===")
        print(error_detail)
        return jsonify({'error': f'翻译失败: {str(e)}'}), 500

@app.route('/api/full-process', methods=['POST'])
def full_process():
    """
    一键处理：图片 -> LaTeX -> 中文翻译
    """
    try:
        if 'image' not in request.files:
            return jsonify({'error': '未上传图片'}), 400
        
        file = request.files['image']
        if file.filename == '':
            return jsonify({'error': '文件名为空'}), 400
        
        # 读取图片
        image = Image.open(file.stream)
        
        # 将图片转换为base64
        buffered = io.BytesIO()
        image.save(buffered, format="PNG")
        img_base64 = base64.b64encode(buffered.getvalue()).decode()
        
        # 创建OpenAI客户端
        client = openai.OpenAI(
            api_key=OPENAI_API_KEY,
            base_url=OPENAI_BASE_URL
        )
        
        # 步骤1: 图片转LaTeX
        response1 = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": """请识别图片中的所有文本内容和数学公式，并将其转换为LaTeX格式。

要求：
1. 普通文本直接输出
2. 数学公式使用LaTeX语法：行内公式用 $...$ 包裹，独立公式用 $$...$$ 包裹
3. 保持原文排版结构
4. 确保数学符号和公式完全准确

请直接输出转换后的LaTeX文本，不要添加任何解释。"""
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/png;base64,{img_base64}"
                            }
                        }
                    ]
                }
            ],
            max_tokens=2000
        )
        
        latex_text = response1.choices[0].message.content.strip()
        
        # 步骤2: LaTeX翻译成中文
        response2 = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "user",
                    "content": f"""请将以下LaTeX格式的文本翻译成中文。

要求：
1. 如果文本已经是中文，则直接返回原文，不要重复翻译
2. 保持所有LaTeX数学公式不变（包括 $...$ 和 $$...$$）
3. 只翻译普通文本部分
4. 保持原文的段落结构和格式
5. 确保翻译准确、流畅、符合中文表达习惯

原文：
{latex_text}

请直接输出翻译后的文本，不要添加任何解释。"""
                }
            ],
            max_tokens=2000
        )
        
        translated_text = response2.choices[0].message.content.strip()
        
        return jsonify({
            'success': True,
            'latex': latex_text,
            'translated': translated_text
        })
    
    except Exception as e:
        import traceback
        error_detail = traceback.format_exc()
        print(f"=== Error in full_process ===")
        print(error_detail)
        return jsonify({'error': f'处理失败: {str(e)}'}), 500

@app.route('/api/doc-to-latex', methods=['POST'])
def doc_to_latex():
    """
    接收DOC文档，提取文本并转换为LaTeX格式，然后翻译成中文
    """
    try:
        if 'document' not in request.files:
            return jsonify({'error': '未上传文档'}), 400
        
        file = request.files['document']
        if file.filename == '':
            return jsonify({'error': '文件名为空'}), 400
        
        # 读取DOC文档
        doc = Document(file.stream)
        
        # 提取所有段落文本
        doc_text = '\n\n'.join([para.text for para in doc.paragraphs if para.text.strip()])
        
        if not doc_text.strip():
            return jsonify({'error': '文档内容为空'}), 400
        
        client = openai.OpenAI(
            api_key=OPENAI_API_KEY,
            base_url=OPENAI_BASE_URL
        )
        
        # 步骤1: 将文档内容转换为LaTeX格式
        response1 = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "user",
                    "content": f"""请将以下文档内容转换为LaTeX格式。

要求：
1. 识别文本中的数学公式并用LaTeX语法表示：行内公式用 $...$ 包裹，独立公式用 $$...$$ 包裹
2. 保持原文的段落结构和层次
3. 如果有标题、列表等结构，用适当的LaTeX格式表示
4. 确保数学符号和公式完全准确

文档内容：
{doc_text}

请直接输出LaTeX格式的文本，不要添加任何解释。"""
                }
            ],
            max_tokens=3000
        )
        
        latex_text = response1.choices[0].message.content.strip()
        
        # 步骤2: 翻译成中文
        response2 = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "user",
                    "content": f"""请将以下LaTeX格式的文本翻译成中文。

要求：
1. 如果文本已经是中文，则直接返回原文，不要重复翻译
2. 保持所有LaTeX数学公式不变（包括 $...$ 和 $$...$$）
3. 只翻译普通文本部分
4. 保持原文的段落结构和格式
5. 确保翻译准确、流畅、符合中文表达习惯

原文：
{latex_text}

请直接输出翻译后的文本，不要添加任何解释。"""
                }
            ],
            max_tokens=3000
        )
        
        translated_text = response2.choices[0].message.content.strip()
        
        return jsonify({
            'success': True,
            'original': doc_text,
            'latex': latex_text,
            'translated': translated_text
        })
    
    except Exception as e:
        import traceback
        error_detail = traceback.format_exc()
        print(f"=== Error in doc_to_latex ===")
        print(error_detail)
        return jsonify({'error': f'处理失败: {str(e)}'}), 500

@app.route('/api/pdf-to-latex', methods=['POST'])
def pdf_to_latex():
    """
    接收PDF文档，提取文本并转换为LaTeX格式，然后翻译成中文
    """
    try:
        if 'document' not in request.files:
            return jsonify({'error': '未上传文档'}), 400
        
        file = request.files['document']
        if file.filename == '':
            return jsonify({'error': '文件名为空'}), 400
        
        # 读取PDF文档
        pdf_text = ''
        with pdfplumber.open(file.stream) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    pdf_text += text + '\n\n'
        
        if not pdf_text.strip():
            return jsonify({'error': 'PDF内容为空或无法提取'}), 400
        
        client = openai.OpenAI(
            api_key=OPENAI_API_KEY,
            base_url=OPENAI_BASE_URL
        )
        
        # 步骤1: 将PDF内容转换为LaTeX格式
        response1 = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "user",
                    "content": f"""请将以下PDF文档内容转换为LaTeX格式。

要求：
1. 识别文本中的数学公式并用LaTeX语法表示：行内公式用 $...$ 包裹，独立公式用 $$...$$ 包裹
2. 保持原文的段落结构和层次
3. 如果有标题、列表等结构，用适当的LaTeX格式表示
4. 确保数学符号和公式完全准确

PDF内容：
{pdf_text}

请直接输出LaTeX格式的文本，不要添加任何解释。"""
                }
            ],
            max_tokens=3000
        )
        
        latex_text = response1.choices[0].message.content.strip()
        
        # 步骤2: 翻译成中文
        response2 = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "user",
                    "content": f"""请将以下LaTeX格式的文本翻译成中文。

要求：
1. 如果文本已经是中文，则直接返回原文，不要重复翻译
2. 保持所有LaTeX数学公式不变（包括 $...$ 和 $$...$$）
3. 只翻译普通文本部分
4. 保持原文的段落结构和格式
5. 确保翻译准确、流畅、符合中文表达习惯

原文：
{latex_text}

请直接输出翻译后的文本，不要添加任何解释。"""
                }
            ],
            max_tokens=3000
        )
        
        translated_text = response2.choices[0].message.content.strip()
        
        return jsonify({
            'success': True,
            'original': pdf_text,
            'latex': latex_text,
            'translated': translated_text
        })
    
    except Exception as e:
        import traceback
        error_detail = traceback.format_exc()
        print(f"=== Error in pdf_to_latex ===")
        print(error_detail)
        return jsonify({'error': f'处理失败: {str(e)}'}), 500

@app.route('/api/translate-bidirectional', methods=['POST'])
def translate_bidirectional():
    """
    双向翻译：自动检测语言并翻译（中文->英文 或 英文->中文）
    """
    try:
        data = request.get_json()
        text = data.get('text', '')
        direction = data.get('direction', 'auto')  # auto, zh-en, en-zh
        
        if not text:
            return jsonify({'error': '文本为空'}), 400
        
        client = openai.OpenAI(
            api_key=OPENAI_API_KEY,
            base_url=OPENAI_BASE_URL
        )
        
        # 根据方向设置提示词
        if direction == 'zh-en':
            prompt = f"""请将以下LaTeX格式的中文文本翻译成英文。

要求：
1. 保持所有LaTeX数学公式不变（包括 $...$ 和 $$...$$）
2. 只翻译普通文本部分
3. 保持原文的段落结构和格式
4. 确保翻译准确、流畅、符合英文表达习惯

原文：
{text}

请直接输出翻译后的英文文本，不要添加任何解释。"""
        elif direction == 'en-zh':
            prompt = f"""请将以下LaTeX格式的英文文本翻译成中文。

要求：
1. 保持所有LaTeX数学公式不变（包括 $...$ 和 $$...$$）
2. 只翻译普通文本部分
3. 保持原文的段落结构和格式
4. 确保翻译准确、流畅、符合中文表达习惯

原文：
{text}

请直接输出翻译后的中文文本，不要添加任何解释。"""
        else:  # auto
            prompt = f"""请检测以下文本的主要语言，并进行翻译：
- 如果是中文，则翻译成英文
- 如果是英文，则翻译成中文

要求：
1. 保持所有LaTeX数学公式不变（包括 $...$ 和 $$...$$）
2. 只翻译普通文本部分
3. 保持原文的段落结构和格式
4. 确保翻译准确、流畅

原文：
{text}

请直接输出翻译后的文本，不要添加任何解释。"""
        
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            max_tokens=3000
        )
        
        translated_text = response.choices[0].message.content.strip()
        
        return jsonify({
            'success': True,
            'original': text,
            'translated': translated_text,
            'direction': direction
        })
    
    except Exception as e:
        import traceback
        error_detail = traceback.format_exc()
        print(f"=== Error in translate_bidirectional ===")
        print(error_detail)
        return jsonify({'error': f'翻译失败: {str(e)}'}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
