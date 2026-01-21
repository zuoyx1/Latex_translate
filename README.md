# 📐 数学公式识别与翻译工具

一个强大的Web应用程序，能够识别图片中的数学公式并将其转换为LaTeX格式，同时支持中英文翻译功能。

## ✨ 功能特性

1. **图片转LaTeX** - 上传包含数学公式的截图，自动识别并转换为标准LaTeX格式
2. **智能翻译** - 将LaTeX格式的文本翻译成中文，同时保持数学公式不变
3. **一键完整处理** - 从图片到LaTeX再到中文翻译的一站式处理
4. **实时预览** - 使用MathJax实时渲染数学公式，所见即所得
5. **现代化UI** - 美观、响应式的用户界面，支持拖拽上传

## 🛠️ 技术栈

### 后端
- **Flask** - Python Web框架
- **OpenAI GPT-4 Vision** - 图像识别和OCR
- **OpenAI GPT-4** - 文本翻译

### 前端
- **HTML5/CSS3** - 现代化界面
- **JavaScript (ES6+)** - 交互逻辑
- **MathJax** - 数学公式渲染

## 📋 系统要求

- Python 3.8+
- OpenAI API Key (支持GPT-4 Vision)
- 现代浏览器（Chrome, Firefox, Safari, Edge）

## 🚀 快速开始

### 1. 克隆项目

```bash
git clone <your-repo-url>
cd MathPDFtranslate
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置环境变量

创建 `.env` 文件并添加你的OpenAI API Key：

```bash
echo "OPENAI_API_KEY=your_api_key_here" > .env
```

**获取API Key:**
1. 访问 [OpenAI Platform](https://platform.openai.com/)
2. 注册/登录账号
3. 进入API Keys页面创建新密钥
4. 确保账户有足够的额度使用GPT-4 Vision

### 4. 启动服务

```bash
python app.py
```

服务将在 `http://localhost:5000` 启动

### 5. 访问网站

在浏览器中打开 `http://localhost:5000`

## 📖 使用说明

### 模式一：一键完整处理（推荐）

1. 点击顶部的 **"一键完整处理"** 按钮
2. 上传包含数学公式的图片（支持拖拽）
3. 点击 **"开始处理"**
4. 等待处理完成，查看三个结果：
   - LaTeX格式原文
   - 中文翻译
   - 渲染预览

### 模式二：仅转LaTeX

1. 选择 **"仅转LaTeX"** 模式
2. 上传图片
3. 获得LaTeX格式的文本

### 模式三：仅翻译

1. 选择 **"仅翻译"** 模式
2. 在文本框中粘贴LaTeX格式的文本
3. 点击 **"开始处理"**
4. 获得中文翻译（保持公式不变）

### 功能按钮

- **复制** - 快速复制结果到剪贴板
- **清空** - 重置所有输入和结果
- **渲染预览** - 实时查看数学公式的渲染效果

## 📝 API文档

### 1. 图片转LaTeX

**端点:** `POST /api/image-to-latex`

**请求:**
- Method: POST
- Content-Type: multipart/form-data
- Body: `image` (file)

**响应:**
```json
{
  "success": true,
  "latex": "The formula is $E = mc^2$"
}
```

### 2. 翻译成中文

**端点:** `POST /api/translate-to-chinese`

**请求:**
- Method: POST
- Content-Type: application/json
- Body:
```json
{
  "text": "The formula is $E = mc^2$"
}
```

**响应:**
```json
{
  "success": true,
  "translated": "这个公式是 $E = mc^2$"
}
```

### 3. 完整处理

**端点:** `POST /api/full-process`

**请求:**
- Method: POST
- Content-Type: multipart/form-data
- Body: `image` (file)

**响应:**
```json
{
  "success": true,
  "latex": "The formula is $E = mc^2$",
  "translated": "这个公式是 $E = mc^2$"
}
```

## 🎯 使用示例

### 示例1: 识别物理公式

**输入图片包含:**
```
Newton's second law: F = ma
```

**输出:**
- LaTeX: `Newton's second law: $F = ma$`
- 中文翻译: `牛顿第二定律：$F = ma$`

### 示例2: 识别复杂数学公式

**输入图片包含:**
```
The quadratic formula is x = (-b ± √(b²-4ac)) / 2a
```

**输出:**
- LaTeX: `The quadratic formula is $x = \frac{-b \pm \sqrt{b^2-4ac}}{2a}$`
- 中文翻译: `二次方程公式是 $x = \frac{-b \pm \sqrt{b^2-4ac}}{2a}$`

### 示例3: 混合文本和公式

**输入图片包含:**
```
In mathematics, the integral ∫f(x)dx represents 
the area under the curve f(x).
```

**输出:**
- LaTeX: `In mathematics, the integral $\int f(x)dx$ represents the area under the curve $f(x)$.`
- 中文翻译: `在数学中，积分 $\int f(x)dx$ 表示曲线 $f(x)$ 下的面积。`

## 🔧 高级配置

### 生产环境部署

使用gunicorn部署：

```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### 使用Docker部署

创建 `Dockerfile`:

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

构建并运行：

```bash
docker build -t math-pdf-translate .
docker run -p 5000:5000 -e OPENAI_API_KEY=your_key math-pdf-translate
```

## ⚠️ 注意事项

1. **API费用**: 使用OpenAI GPT-4 Vision API会产生费用，请注意控制使用量
2. **图片质量**: 图片清晰度会影响识别准确度，建议使用高质量截图
3. **公式复杂度**: 极其复杂的公式可能需要人工校对
4. **网络要求**: 需要稳定的网络连接访问OpenAI API
5. **隐私安全**: 上传的图片会发送到OpenAI服务器，请注意敏感信息

## 🐛 故障排除

### 问题1: API Key错误

**错误信息:** "API Key invalid"

**解决方案:**
- 检查`.env`文件中的API Key是否正确
- 确认API Key有效且有足够额度
- 重启服务使环境变量生效

### 问题2: 识别不准确

**解决方案:**
- 提高图片清晰度和分辨率
- 确保文字和公式清晰可见
- 避免过于复杂的背景
- 尝试裁剪只保留需要识别的部分

### 问题3: MathJax渲染失败

**解决方案:**
- 检查网络连接（MathJax从CDN加载）
- 刷新页面重新加载MathJax
- 检查LaTeX语法是否正确

## 🤝 贡献

欢迎提交Issue和Pull Request！

## 📄 许可证

MIT License

## 👏 致谢

- [OpenAI](https://openai.com/) - 提供强大的AI能力
- [MathJax](https://www.mathjax.org/) - 数学公式渲染
- [Flask](https://flask.palletsprojects.com/) - Web框架

## 📮 联系方式

如有问题或建议，请通过以下方式联系：
- 提交Issue
- 发送邮件

---

**享受使用吧！** 🎉




