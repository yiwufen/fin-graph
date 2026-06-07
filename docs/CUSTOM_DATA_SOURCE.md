# 自定义数据源接入

本框架的数据抓取层采用**适配器模式**，通过实现 `DataSourceAdapter` 接口即可接入任意数据源。

## 快速开始

### 1. 环境变量配置

在 `.env` 中设置：

```bash
FETCH_ADAPTER=your_module:YourAdapter
```

- `your_module`：模块路径（如 `collectors.my_source`）
- `YourAdapter`：类名

未配置时默认使用 `adapters.demo_adapter:DemoAdapter`（返回虚构示例数据）。

### 2. 实现 DataSourceAdapter

参见 `adapters/interface.py` 中的接口定义。只需实现两个方法：

```python
from adapters.interface import DataSourceAdapter

class YourAdapter(DataSourceAdapter):

    def fetch(self, page_size: int) -> list[dict] | None:
        """从数据源抓取原始数据。失败返回 None 触发退避。"""
        ...

    def transform(self, raw_item: dict) -> dict | None:
        """将单条原始数据转为数据库兼容格式。跳过返回 None。"""
        ...
```

#### fetch()

返回原始数据列表。返回 `None` 表示抓取失败，`run()` 会自动使用指数退避。

#### transform()

将单条原始数据转为标准格式：

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `doc_id` | `str` | 是 | 唯一文档 ID |
| `title` | `str` | 是 | 标题 |
| `content` | `str` | 是 | 正文 |
| `publish_time` | `str` | 是 | 发布时间 |
| `source_name` | `str` | 是 | 来源名称 |
| `source_type` | `str` | 是 | 数据源类型（`news`/`announcement`/`filing`/`research`） |
| `credibility_tier` | `int` | 是 | 可信度层级（1-5，1 最高） |
| `category` | `str` | 是 | 事件类别 |
| `raw_tags` | `list[str]` | 否 | 标签 |

### 3. 启动

```bash
# 单次抓取
python -m src.cli _run_fetch --limit 100

# 持续运行（配合 start 命令）
python -m src.cli start
```

## 完整示例

参见 `adapters/demo_adapter.py` — 一个返回虚构数据的最小适配器实现。
