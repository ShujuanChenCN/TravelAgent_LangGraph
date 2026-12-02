# LangGraph 旅行申请 Demo

一个基于 LangGraph 的旅行申请处理示例，用于学习状态定义、节点编排、条件路由，以及通过 SQLite 检查点实现故障恢复。

## 流程图

```mermaid
flowchart TD
    START([开始]) --> parse[解析旅行申请]
    parse --> plan[生成行程与预估费用]
    plan --> check{是否符合预算？}

    check -->|合规| ticket[模拟出票]
    check -->|超限| review[人工复核]

    review -->|通过| ticket
    review -->|不通过| END([结束])

    ticket --> END
```

## 功能说明

- 解析申请：调用大模型提取目的地和预算。
- 生成行程：调用大模型生成行程及预估费用。
- 预算校验：使用 Python 比较预估费用与申请预算。
- 人工复核：对超预算申请进行确认。
- 模拟出票：输出模拟结果，不执行真实预订、付款或出票。
- 故障恢复：通过 SQLite 保存检查点，在执行失败后恢复尚未完成的步骤。

模型生成的费用仅供演示，不代表实时机票或酒店报价。

## 项目结构

```text
LangGraphDemo/
├── config/
│   └── setting.json    # 检查点存储等配置
├── history/            # 运行时生成的检查点数据库
├── main.py             # 组图、执行与恢复入口
├── nodes.py            # 节点函数与大模型调用
├── line.py             # 条件路由函数
├── state.py            # 共享状态定义
├── .env                # 本地 API 配置，不提交到 Git
├── .gitignore
└── README.md
```

## 环境配置

安装依赖：

```bash
python -m pip install langgraph langgraph-checkpoint-sqlite openai python-dotenv
```

在 `LangGraphDemo` 目录下创建 `.env`：

```dotenv
API_KEY=your_api_key
BASE_URL=your_provider_base_url
MODEL_ID=your_model_id
```

模型名称和接口地址需要填写服务商实际支持的值。

## 运行方式

当前项目使用 `demos.LangGraphDemo` 包路径导入，需要在包含 `demos` 文件夹的工作区根目录运行：

```bash
python -m main
```

程序将依次执行解析申请、生成行程、预算校验及后续分支。

## 检查点与故障恢复

检查点保存到 `history` 目录中的 SQLite 数据库。

例如，解析申请成功后，生成行程时发生网络异常：

```text
解析申请完成 → 保存检查点 → 生成行程失败 → 恢复运行 → 重新执行生成行程 → 继续后续流程
```

如果入口已实现 `resume` 命令行参数，可执行：

```bash
python -m demos.LangGraphDemo.main resume
```

恢复时必须使用相同的数据库文件和 `thread_id`。

- 已完成并保存的前置步骤可以复用。
- 未完成的节点会从头重新执行。
- 恢复不会从函数内部某一行或模型回答的某个字继续。
- 新申请应使用新的 `thread_id`。
