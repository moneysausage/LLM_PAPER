# LLM 论文格式审查修改系统

基于 FastAPI + Jinja2 的 Word 论文格式审查 Web 应用。上传 `.docx` 后，系统通过规则引擎检测格式问题，并可选用 LLM 生成修改建议；用户确认后写回文档并下载。

## 功能流程

1. 上传 Word 文档（`.docx`）
2. 解析文档结构（段落、标题、表格）
3. 规则引擎检查（占位规则，可扩展）
4. LLM 增强建议（可选，未配置 API Key 时使用本地 fallback）
5. 用户接受/拒绝建议
6. 应用修改并下载

## 快速开始

```bash
cd LLM_PAPER
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
copy .env.example .env          # 可选：填入 LLM_API_KEY
uvicorn app.main:app --reload
```

浏览器访问：http://127.0.0.1:8000

健康检查：http://127.0.0.1:8000/health

## 环境变量

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `LLM_API_BASE` | OpenAI 兼容 API 地址 | `https://api.openai.com/v1` |
| `LLM_API_KEY` | API Key（留空则禁用 LLM） | 空 |
| `LLM_MODEL` | 模型名称 | `gpt-4o-mini` |
| `STORAGE_PATH` | 文件存储目录 | `./app/storage` |

## 项目结构

```
app/
├── main.py              # FastAPI 入口
├── config.py            # 配置
├── routes/              # Web 路由
├── templates/           # Jinja2 页面
├── document/            # docx 解析与写回
├── rules/               # 规则引擎（插件化）
├── llm/                 # LLM 客户端
├── pipeline/            # 审查流水线
├── modification/        # 修改应用
└── storage/             # JSON 元数据存储
```

## 扩展规则

在 `app/rules/placeholders.py` 参考占位规则，实现 `Rule` 基类并在 `RuleRegistry` 中注册：

```python
class MyRule(Rule):
    id = "my_rule"
    name = "我的规则"

    def check(self, doc: DocumentModel) -> list[Issue]:
        ...
```

## 运行测试

```bash
python -m unittest discover -s tests -v
```

## 后续扩展

- 添加具体学校格式规则（标题、页眉页脚、参考文献等）
- YAML 规则包配置
- 异步审查 + 进度轮询
- SQLite 持久化
