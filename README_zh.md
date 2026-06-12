<h1 align="center">📚 mineru-book-skill</h1>

<p align="center">
  <strong>把任何 PDF 变成结构化知识库 — 用 MinerU VLM 解析，用 LLM 智能检索。</strong>
</p>

---

## 核心理念

传统 RAG 把文档切成固定大小的片段做向量检索，但人类不是这么读书的——我们看目录、定位章节、通读全文。

**mineru-book-skill 模拟人类阅读方式：**

1. **解析** — MinerU VLM 将 PDF 转为高质量 Markdown（保留表格、公式、图片）
2. **分析** — LLM 提取章节目录层次，为每节生成摘要
3. **导出** — 生成 `TOC.md` + `sections/*.md`，任何大模型都能直接消费
4. **查询** — 两阶段检索：先扫目录定位，再精读相关章节

不做 chunk，不做向量库。就是结构化 Markdown + LLM 检索。

[English Documentation](README.md)

---

## 快速开始

### 1. 安装

```bash
pip install mineru-book-skill
```

### 2. 配置

```bash
export MINERU_API_TOKEN="你的MinerU令牌"   # 从 https://mineru.net 获取
export LLM_API_KEY="sk-..."                # 任意 OpenAI 兼容的 API Key
```

### 3. 构建知识库

```bash
mineru-book-skill build "教材.pdf"
```

### 4. 查询

```bash
mineru-book-skill query --interactive
> 真核生物的转录调控机制有哪些？
```

---

## 功能

- **MinerU VLM 解析** — 高质量 PDF 提取（表格、公式、图片转换为 Markdown）
- **LLM 结构分析** — 自动识别章/节/小节层次，生成摘要
- **两阶段检索** — 目录匹配 → 章节精读（无需向量数据库）
- **纯 Markdown 输出** — `TOC.md` + `sections/*.md`，任何大模型可读
- **支持任意 LLM** — DeepSeek、GPT-4o 或自有端点（OpenAI 兼容）
- **Claude Code 集成** — 将 `SKILL.md` 安装为 Claude Code Skill
- **大 PDF 自动分割** — 超过 200 页自动分割后合并

---

## CLI 参考

### `build` — 构建知识库

```bash
mineru-book-skill build [OPTIONS] PDF路径
```

| 选项 | 默认值 | 说明 |
|------|--------|------|
| `--book-name TEXT` | PDF文件名 | 自定义书名 |
| `--output-dir PATH` | `./data/` | 输出目录 |
| `--book-title TEXT` | 自动检测 | 书名 |
| `--book-author TEXT` | — | 作者 |
| `--max-pages INT` | `200` | 每块最大页数 |

### `query` — 查询知识库

```bash
mineru-book-skill query [OPTIONS]
```

| 选项 | 说明 |
|------|------|
| `--book PATH` | 指定书籍 |
| `--list` | 列出可用书籍 |
| `--interactive` | 交互式问答 |
| `--question TEXT` | 单次提问 |
| `--top-k INT` | 检索章节数（默认 3） |

---

## 输出结构

```
data/<书名>/
├── kb/
│   ├── TOC.md              # 目录 + AI 摘要（~30 KB）
│   └── sections/           # 章节文件（平均 5 KB）
│       ├── 1.1.md
│       ├── 1.2.md
│       └── ...
├── structured.json          # 结构化文档（程序访问）
└── merged.md                # 合并后的原始 Markdown
```

### 给任意大模型使用

1. 把 `TOC.md` 和问题发给大模型 → 它选出相关章节 ID
2. 读取对应 `sections/<ID>.md` → 发给大模型作答

适用于 ChatGPT、Claude、Gemini 等任何能读 Markdown 的模型。

---

## 作为 Claude Code Skill 使用

```bash
cp SKILL.md ~/.claude/skills/mineru-book-skill.md
```

然后调用：
```
/mineru-book-skill build "教材.pdf"
/mineru-book-skill query --question "你的问题"
```

---

## 配置

详见 [docs/CONFIGURATION.md](docs/CONFIGURATION.md)。

| 变量 | 必填 | 说明 |
|------|------|------|
| `MINERU_API_TOKEN` | ✅ | MinerU API 令牌 |
| `LLM_API_KEY` | ✅ | OpenAI 兼容 API Key |
| `LLM_BASE_URL` | — | 默认 `https://api.deepseek.com` |
| `LLM_MODEL` | — | 默认 `deepseek-chat` |

---

## 限制

- MinerU API 单次最多 200 页（大 PDF 自动分割）
- MinerU 将所有标题导出为 `#` 级别（通过编号规则推断层次）
- 章节检测针对中文教材优化（`第X章` 模式）
- 推理模型（DeepSeek-V4、o1）需设置更高的 `LLM_MAX_TOKENS`

---

## License

MIT © 2026 mineru-book-skill contributors
