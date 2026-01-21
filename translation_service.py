"""
翻译服务：将LaTeX格式的文本翻译成中文
"""
import os
from dotenv import load_dotenv
import re

load_dotenv()

def translate_to_chinese(latex_text: str) -> str:
    """
    将LaTeX文本翻译成中文
    如果文本已经是中文，则不进行翻译
    
    Args:
        latex_text: LaTeX格式的文本
    
    Returns:
        翻译后的中文文本（保留LaTeX公式）
    """
    # 检测是否已经是中文
    if is_chinese(latex_text):
        return latex_text
    
    try:
        # 使用OpenAI API进行翻译
        return translate_with_openai(latex_text)
    
    except Exception as e:
        print(f"翻译出错: {str(e)}")
        return f"翻译失败: {str(e)}"

def is_chinese(text: str) -> bool:
    """
    检测文本是否主要是中文
    """
    # 移除LaTeX命令和数学符号
    text_without_latex = re.sub(r'\$.*?\$', '', text)
    text_without_latex = re.sub(r'\\[a-zA-Z]+', '', text_without_latex)
    
    # 计算中文字符的比例
    chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', text_without_latex))
    total_chars = len(re.sub(r'\s', '', text_without_latex))
    
    if total_chars == 0:
        return False
    
    # 如果中文字符超过30%，认为是中文文本
    return (chinese_chars / total_chars) > 0.3

def translate_with_openai(latex_text: str) -> str:
    """
    使用OpenAI API翻译LaTeX文本
    """
    try:
        from openai import OpenAI
        
        api_key = os.getenv('OPENAI_API_KEY')
        base_url = os.getenv('OPENAI_BASE_URL', 'https://api.openai.com/v1')
        
        if not api_key:
            return "错误: 未配置OPENAI_API_KEY。请在.env文件中设置API密钥。"
        
        client = OpenAI(
            api_key=api_key,
            base_url=base_url
        )
        
        # 构建提示词
        prompt = f"""请将以下LaTeX格式的文本翻译成中文。要求：
1. 保持所有LaTeX数学公式不变（$...$ 和 $$...$$之间的内容）
2. 只翻译普通文本部分
3. 保持LaTeX命令和格式不变
4. 确保翻译准确、流畅、符合中文学术表达习惯

待翻译的文本：
{latex_text}

请直接返回翻译后的文本，不要添加任何解释。"""
        
        response = client.chat.completions.create(
            model="gpt-4o-mini",  # 使用gpt-4o-mini，更经济实惠
            messages=[
                {
                    "role": "system",
                    "content": "你是一位专业的科技文献翻译专家，擅长翻译包含数学公式的LaTeX文本。你会保持所有数学公式和LaTeX命令不变，只翻译普通文本部分。"
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.3,
            max_tokens=4000
        )
        
        translated_text = response.choices[0].message.content.strip()
        return translated_text
    
    except ImportError:
        return "错误: 未安装openai库。请运行: pip install openai"
    
    except Exception as e:
        return f"翻译时出错: {str(e)}"

def split_latex_and_text(latex_text: str) -> list:
    """
    将LaTeX文本分割为普通文本和数学公式两部分
    返回格式: [('text', '普通文本'), ('math', '$公式$'), ...]
    """
    parts = []
    
    # 匹配行内公式 $...$
    inline_math_pattern = r'\$[^\$]+\$'
    
    # 匹配行间公式 $$...$$
    display_math_pattern = r'\$\$[^\$]+\$\$'
    
    # 分割文本
    current_pos = 0
    
    for match in re.finditer(f'({display_math_pattern}|{inline_math_pattern})', latex_text):
        # 添加公式前的文本
        if match.start() > current_pos:
            text_part = latex_text[current_pos:match.start()]
            if text_part.strip():
                parts.append(('text', text_part))
        
        # 添加公式
        parts.append(('math', match.group()))
        current_pos = match.end()
    
    # 添加最后的文本部分
    if current_pos < len(latex_text):
        text_part = latex_text[current_pos:]
        if text_part.strip():
            parts.append(('text', text_part))
    
    return parts

