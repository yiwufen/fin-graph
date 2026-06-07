<h1 align="center">FinGraph</h1>

<p align="center">
  <strong>通用金融事件知识图谱构建框架</strong><br/>
  <sub>自定义数据源 → 实体-事件二部图 → 双路检索 → MCP 服务暴露</sub>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.13+-3776AB?logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/Vector-FAISS-008CC1?logo=vector&logoColor=white" alt="Vector DB" />
  <img src="https://img.shields.io/badge/Graph-Neo4j-008CC1?logo=neo4j&logoColor=white" alt="Graph DB" />
  <img src="https://img.shields.io/badge/Search-Hybrid_(BM25_%2B_Dense_%2B_Graph)-FF6F00" alt="Hybrid Search" />
  <img src="https://img.shields.io/badge/LLM-Anthropic_Claude-191919?logo=anthropic&logoColor=white" alt="LLM" />
  <img src="https://img.shields.io/badge/Protocol-MCP_Streamable_HTTP-6A1B9A" alt="MCP" />
</p>

---

## 这是什么

FinGraph 是一个**金融知识图谱构建框架**。它将原始金融新闻加工为可检索、可溯源的知识单元，通过 MCP 协议对外暴露，让 AI Agent 能精准检索金融事件和实体关系。

与搜索引擎不同——FinGraph 提供的是**结构化的知识层**，有实体解析、事件归并和图谱关系。

框架核心能力由你提供的数据驱动。项目内置了一个返回虚构数据的 Demo 适配器用于展示。

---

## Architecture

```mermaid
flowchart TB
    subgraph Sources["Data Sources"]
        ADAPTER["DataSourceAdapter<br/>用户自定义数据源"]
    end

    subgraph ETL["ETL Pipeline (LLM-Powered)"]
        direction TB
        EXT["LLM Structured Extraction<br/>RawDocument → KnowledgeUnit"]
        ENT["Entity Resolution<br/>Normalization + Dedup + Cross-lingual"]
        CLU["Event Clustering<br/>Conservative Multi-source Merge"]
    end

    subgraph Storage["Storage Layer"]
        SQL["SQLite<br/>Primary Store"]
        NEO["Neo4j<br/>Knowledge Graph"]
        LDB["FAISS<br/>Dense Vector Index"]
        FTS["FTS5<br/>BM25 Full-text Index"]
    end

    subgraph Retrieval["Hybrid Retrieval Engine"]
        direction LR
        EID["Entity-ID Lookup"]
        DENSE["Dense Retrieval"]
        BM25["BM25 Full-text"]
        RRF["Reciprocal Rank Fusion"]
    end

    subgraph Interface["Agent Interface"]
        MCP["MCP Server<br/>Streamable HTTP"]
    end

    ADAPTER -->|"RawDocument"| EXT
    EXT -->|"KnowledgeUnit"| ENT
    ENT -->|"Entity"| CLU
    CLU -->|"EventCluster"| SQL
    ENT -->|"Entity Node"| NEO
    CLU -->|"INVOLVED_IN Edge"| NEO
    SQL --> FTS
    SQL --> LDB

    EID --> RRF
    DENSE --> RRF
    BM25 --> RRF
    RRF --> MCP
    NEO -->|"Graph Traversal"| MCP
```

---

## Quick Start

```bash
git clone https://github.com/yiwufen/fin-graph.git && cd fin-graph
uv sync

# 配置 LLM
cp .env.example .env
# 编辑 .env，填入 ANTHROPIC_API_KEY

# 加载 Demo 数据
uv run python -m src.cli _run_fetch --limit 10

# 启动知识化管线（处理 Demo 数据）
uv run python -m src.cli _run_offline --once

# 启动 MCP 服务
uv run python -m src.cli serve --host 0.0.0.0 --port 8000
```

---

## 接入你自己的数据

FinGraph 使用适配器模式接入数据源。只需实现两个方法：

```python
from adapters.interface import DataSourceAdapter

class MyAdapter(DataSourceAdapter):
    def fetch(self, page_size): ...      # 抓取原始数据
    def transform(self, raw_item): ...   # 转为标准格式
```

配置环境变量：

```bash
FETCH_ADAPTER=my_module:MyAdapter
```

详见 **[docs/CUSTOM_DATA_SOURCE.md](docs/CUSTOM_DATA_SOURCE.md)** 和 **[adapters/demo_adapter.py](adapters/demo_adapter.py)**。

---

## Tech Stack

| Layer | Technology |
| --- | --- |
| Agent Protocol | MCP (Streamable HTTP) |
| LLM Extraction | Anthropic Claude |
| Embedding | OpenAI-compatible API |
| Vector DB | FAISS |
| Full-text Search | SQLite FTS5 + jieba |
| Knowledge Graph | Neo4j |
| Primary Store | SQLite |

---

## MCP 工具

| 工具 | 用途 |
|------|------|
| `search_knowledge` | 按实体、事件类型、时间范围检索知识单元和实体画像 |
| `expand_graph_detail` | 展开图谱聚类的完整节点/边/路径 |

---

## Development

```bash
uv run pytest          # 测试
uv run pyright .       # 类型检查
```

### Docker

```bash
docker compose up -d   # MCP + Neo4j + Caddy + Admin
```

---

## Documentation

- [docs/SHARED_RULES.md](docs/SHARED_RULES.md) — 项目规范
- [docs/CUSTOM_DATA_SOURCE.md](docs/CUSTOM_DATA_SOURCE.md) — 数据源接入指南
- [CLAUDE.md](CLAUDE.md) — Claude Code 入口

---

## License

MIT
