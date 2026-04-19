<div align="center">
  <h1>MetaTrader5 MCP 服务器</h1>
</div>

<br />

<div align="center">

[![PyPI version](https://img.shields.io/pypi/v/metatrader5-mcp-server.svg?style=flat&color=blue)](https://pypi.org/project/metatrader5-mcp-server/)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

**增强版 MetaTrader 5 MCP 服务器，支持交易前验证、便携模式和实时 WebSocket 行情推送**

</div>

<br />

[English](README.md) | 中文

---

> 本项目基于 [ariadng/metatrader-mcp-server](https://github.com/ariadng/metatrader-mcp-server) 并进行了以下增强：
>
> 1. **自动交易前验证** — 所有订单在提交前自动进行内部验证（保证金检查、订单检查）
> 2. **便携模式支持** — 通过 `--portable` 标志或 `MT5_PORTABLE` 环境变量在便携模式下运行 MT5 终端
> 3. **实时 WebSocket 行情推送** — 向连接的客户端推送实时 tick 数据（继承自基础项目）

---

## 相比 ariadng/metatrader-mcp-server 的新功能

### 1. 自动交易前验证

**所有订单下单函数现在都会在内部自动执行交易前检查。**

当您调用 `place_market_order` 或 `place_pending_order` 时，系统会自动：

1. **验证交易品种可用性** — 确保交易品种存在且可访问
2. **计算所需保证金** — 使用 MT5 的 `order_calc_margin()` 确定保证金要求
3. **检查可用保证金充足性** — 验证您的账户有足够的可用保证金
4. **验证订单参数** — 调用 MT5 的 `order_check()` 验证所有订单参数

**如果任何验证失败，订单将在发送到经纪商之前被拒绝。** 这可以防止：
- 保证金不足错误
- 无效的订单参数
- 因验证问题导致的经纪商拒绝

### 2. 便携模式支持

现在可以使用便携模式安装的 MT5 终端（例如在 U 盘或非标准路径上）：

```bash
# 命令行标志
metatrader5-mcp-server --login 12345 --password secret --server Broker-Demo --portable

# 环境变量
MT5_PORTABLE=true metatrader5-mcp-server --login 12345 --password secret --server Broker-Demo
```

便携模式默认为 `True` 以实现最大兼容性。

---

## 安装

```bash
pip install metatrader5-mcp-server
```

或从源码安装：

```bash
git clone https://github.com/wwplay1978/metatrader5-mcp-server
cd metatrader5-mcp-server
pip install -e .
```

**要求**：Windows、Python 3.10+、已安装 MetaTrader 5 终端

---

## 快速开始

### MCP 服务器（stdio — 用于 Claude Desktop / Claude Code）

添加到 `~/.claude/mcp.json`：

```json
{
  "mcpServers": {
    "metatrader5": {
      "command": "python",
      "args": [
        "-m", "metatrader_mcp",
        "--login", "YOUR_LOGIN",
        "--password", "YOUR_PASSWORD",
        "--server", "YOUR_BROKER_SERVER",
        "--portable"
      ],
      "type": "stdio"
    }
  }
}
```

### HTTP / REST API 服务器

```bash
metatrader-http-server --login 12345 --password secret --server Broker-Demo
# OpenAPI 文档位于 http://localhost:8000/docs
```

### WebSocket 行情服务器

```bash
metatrader-quote-server --login 12345 --password secret --server Broker-Demo
# 通过 WebSocket 推送实时 tick 数据
```

---

## MCP 工具参考

### 账户

| 工具 | 描述 |
|------|-------------|
| `get_account_info` | 账户余额、净值、保证金 |

### 市场

| 工具 | 描述 |
|------|-------------|
| `get_symbols` | 列出可用交易品种 |
| `get_symbol_info` | 交易品种规格 |
| `get_candles` | OHLCV K线数据 |
| `get_tick` | 最新 tick 价格 |

### 订单与持仓

| 工具 | 描述 |
|------|-------------|
| `place_market_order` | 执行市价单（带自动交易前验证） |
| `place_pending_order` | 下挂单（带自动交易前验证） |
| `close_position` | 平仓 |
| `get_open_positions` | 列出持仓 |
| `get_pending_orders` | 列出挂单 |

### 历史

| 工具 | 描述 |
|------|-------------|
| `get_history_orders` | 历史订单 |
| `get_history_deals` | 历史成交 |

---

## 环境变量

| 变量 | 默认值 | 描述 |
|----------|---------|-------------|
| `LOGIN` | — | MT5 账户登录 |
| `PASSWORD` | — | MT5 账户密码 |
| `SERVER` | — | MT5 经纪商服务器名称 |
| `MT5_PATH` | auto | MT5 终端可执行文件路径 |
| `MT5_PORTABLE` | `true` | 启用便携模式 |
| `MCP_TRANSPORT` | `sse` | 传输方式：`sse`、`stdio`、`streamable-http` |
| `MCP_HOST` | `0.0.0.0` | MCP 服务器主机 |
| `MCP_PORT` | `8080` | MCP 服务器端口 |

---

## 架构

```
metatrader5-mcp-server/
├── src/
│   ├── metatrader_client/     # 核心 MT5 库（连接、订单、市场、历史）
│   ├── metatrader_mcp/        # MCP 服务器（FastMCP、stdio/SSE 传输）
│   ├── metatrader_openapi/    # REST API（FastAPI、OpenAPI 文档）
│   └── metatrader_quote/      # WebSocket 行情推送服务器
└── tests/
```

---

## 致谢

- 基础项目：[ariadng/metatrader-mcp-server](https://github.com/ariadng/metatrader-mcp-server)
- 交易前检查模式参考：[amirkhonov/metatrader5-mcp](https://github.com/amirkhonov/metatrader5-mcp)
- MetaTrader 5 Python API：[mql5.com/en/docs/python_metatrader5](https://www.mql5.com/en/docs/python_metatrader5)

---

## 许可证

MIT — 参见 [LICENSE](LICENSE)

---

**注意**：这是金融软件。在使用真实资金之前，请务必先在模拟账户上测试。
