"""
OCR服务：将图片中的文本和数学公式转换为LaTeX格式
"""
from PIL import Image
import io
import base64

def extract_latex_from_image(image: Image.Image) -> str:
    """
    从图片中提取LaTeX格式的文本
    
    Args:
        image: PIL Image对象
    
    Returns:
        LaTeX格式的字符串
    """
    try:
        # 方法1: 使用pix2tex (LaTeX OCR)
        # 这是一个开源的数学公式识别模型
        from pix2tex.cli import LatexOCR
        
        model = LatexOCR()
        latex_text = model(image)
        
        return latex_text
    
    except ImportError:
        # 如果pix2tex不可用，提供备用方案
        print("警告: pix2tex未安装，使用简化的OCR方法")
        return use_alternative_ocr(image)
    
    except Exception as e:
        print(f"OCR处理出错: {str(e)}")
        return use_alternative_ocr(image)

def use_alternative_ocr(image: Image.Image) -> str:
    """
    备用OCR方法
    可以接入其他OCR API，如：
    - Mathpix API
    - Google Cloud Vision API
    - Azure Computer Vision API
    """
    try:
        # 这里可以接入其他API服务
        # 示例：使用Mathpix API
        import requests
        import os
        from dotenv import load_dotenv
        
        load_dotenv()
        
        mathpix_app_id = os.getenv('MATHPIX_APP_ID')
        mathpix_app_key = os.getenv('MATHPIX_APP_KEY')
        
        if mathpix_app_id and mathpix_app_key:
            return use_mathpix_api(image, mathpix_app_id, mathpix_app_key)
        
        # 如果没有配置API，返回提示信息
        return "请配置OCR服务。支持的方法：\n1. 安装pix2tex: pip install pix2tex\n2. 配置Mathpix API密钥"
    
    except Exception as e:
        return f"OCR服务暂时不可用: {str(e)}"

def use_mathpix_api(image: Image.Image, app_id: str, app_key: str) -> str:
    """
    使用Mathpix API进行OCR识别
    """
    try:
        import requests
        
        # 将图片转换为base64
        buffered = io.BytesIO()
        image.save(buffered, format="PNG")
        img_base64 = base64.b64encode(buffered.getvalue()).decode()
        
        # 调用Mathpix API
        headers = {
            'app_id': app_id,
            'app_key': app_key,
            'Content-type': 'application/json'
        }
        
        data = {
            'src': f'data:image/png;base64,{img_base64}',
            'formats': ['latex_simplified'],
            'data_options': {
                'include_asciimath': False,
                'include_latex': True
            }
        }
        
        response = requests.post(
            'https://api.mathpix.com/v3/text',
            headers=headers,
            json=data
        )
        
        if response.status_code == 200:
            result = response.json()
            return result.get('latex_simplified', result.get('text', ''))
        else:
            return f"Mathpix API错误: {response.status_code}"
    
    except Exception as e:
        return f"调用Mathpix API时出错: {str(e)}"

def preprocess_image(image: Image.Image) -> Image.Image:
    """
    图片预处理，提高OCR准确率
    """
    # 转换为RGB
    if image.mode != 'RGB':
        image = image.convert('RGB')
    
    # 可以添加更多预处理步骤：
    # - 去噪
    # - 二值化
    # - 调整对比度
    
    return image

