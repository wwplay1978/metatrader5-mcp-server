<div align="center">
  <h1>MetaTrader5 MCP Server</h1>
  <h1>MetaTrader5 MCP 服务器</h1>
</div>

<br />

<div align="center">

[![PyPI version](https://img.shields.io/pypi/v/metatrader5-mcp-server.svg?style=flat&color=blue)](https://pypi.org/project/metatrader5-mcp-server/)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

**Enhanced MetaTrader 5 MCP server with pre-trade validation, portable mode support, and real-time WebSocket quote streaming**

**增强版 MetaTrader 5 MCP 服务器，支持交易前验证、便携模式和实时 WebSocket 行情推送**

</div>

<br />

> **English**: This project is based on [ariadng/metatrader-mcp-server](https://github.com/ariadng/metatrader-mcp-server) with the following enhancements:
>
> 1. **Automatic pre-trade validation** — all orders are validated internally before submission (margin check, order_check)
> 2. **Portable mode support** — run MT5 terminal in portable mode via `--portable` flag or `MT5_PORTABLE` env var
> 3. **Real-time WebSocket quote streaming** — stream live tick data to connected clients (inherited from base)

> **中文**：本项目基于 [ariadng/metatrader-mcp-server](https://github.com/ariadng/metatrader-mcp-server) 并进行了以下增强：
>
> 1. **自动交易前验证** — 所有订单在提交前自动进行内部验证（保证金检查、订单检查）
> 2. **便携模式支持** — 通过 `--portable` 标志或 `MT5_PORTABLE` 环境变量在便携模式下运行 MT5 终端
> 3. **实时 WebSocket 行情推送** — 向连接的客户端推送实时 tick 数据（继承自基础项目）

---

## What's New vs ariadng/metatrader-mcp-server
## 相比 ariadng/metatrader-mcp-server 的新功能

### 1. Automatic Pre-Trade Validation / 自动交易前验证

**English**: All order placement functions now perform automatic pre-trade checks internally.

**中文**：所有订单下单函数现在都会在内部自动执行交易前检查。

When you call `place_market_order` or `place_pending_order`, the system automatically:

当您调用 `place_market_order` 或 `place_pending_order` 时，系统会自动：

1. **Validates symbol availability** — ensures the trading symbol exists and is accessible
   
   **验证交易品种可用性** — 确保交易品种存在且可访问

2. **Calculates required margin** — uses MT5's `order_calc_margin()` to determine margin requirements
   
   **计算所需保证金** — 使用 MT5 的 `order_calc_margin()` 确定保证金要求

3. **Checks free margin sufficiency** — verifies your account has enough free margin
   
   **检查可用保证金充足性** — 验证您的账户有足够的可用保证金

4. **Validates order parameters** — calls MT5's `order_check()` to validate all order parameters
   
   **验证订单参数** — 调用 MT5 的 `order_check()` 验证所有订单参数

**English**: If any validation fails, the order is rejected before being sent to the broker. This prevents:

**中文**：如果任何验证失败，订单将在发送到经纪商之前被拒绝。这可以防止：

- Insufficient margin errors / 保证金不足错误
- Invalid order parameters / 无效的订单参数
- Broker rejections due to validation issues / 因验证问题导致的经纪商拒绝

### 2. Portable Mode Support / 便携模式支持

**English**: MT5 terminals installed in portable mode (e.g. on a USB drive or non-standard path) can now be used:

**中文**：现在可以使用便携模式安装的 MT5 终端（例如在 U 盘或非标准路径上）：

```bash
# CLI flag / 命令行标志
metatrader5-mcp-server --login 12345 --password secret --server Broker-Demo --portable

# Environment variable / 环境变量
MT5_PORTABLE=true metatrader5-mcp-server --login 12345 --password secret --server Broker-Demo
```

**English**: Portable mode defaults to `True` for maximum compatibility.

**中文**：便携模式默认为 `True` 以实现最大兼容性。

---

## Installation / 安装

```bash
pip install metatrader5-mcp-server
```

**English**: Or install from source:

**中文**：或从源码安装：

```bash
git clone https://github.com/wwplay1978/metatrader5-mcp-server
cd metatrader5-mcp-server
pip install -e .
```

**Requirements / 要求**: Windows, Python 3.10+, MetaTrader 5 terminal installed / 已安装 MetaTrader 5 终端

---

## Quick Start / 快速开始

### MCP Server (stdio — for Claude Desktop / Claude Code)
### MCP 服务器（stdio — 用于 Claude Desktop / Claude Code）

**English**: Add to `~/.claude/mcp.json`:

**中文**：添加到 `~/.claude/mcp.json`：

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

### HTTP / REST API Server / HTTP / REST API 服务器

```bash
metatrader-http-server --login 12345 --password secret --server Broker-Demo
# OpenAPI docs at http://localhost:8000/docs
# OpenAPI 文档位于 http://localhost:8000/docs
```

### WebSocket Quote Server / WebSocket 行情服务器

```bash
metatrader-quote-server --login 12345 --password secret --server Broker-Demo
# Streams live tick data over WebSocket
# 通过 WebSocket 推送实时 tick 数据
```

---

## MCP Tools Reference / MCP 工具参考

### Account / 账户

| Tool / 工具 | Description / 描述 |
|------|-------------|
| `get_account_info` | Account balance, equity, margin / 账户余额、净值、保证金 |

### Market / 市场

| Tool / 工具 | Description / 描述 |
|------|-------------|
| `get_symbols` | List available symbols / 列出可用交易品种 |
| `get_symbol_info` | Symbol specification / 交易品种规格 |
| `get_candles` | OHLCV candlestick data / OHLCV K线数据 |
| `get_tick` | Latest tick price / 最新 tick 价格 |

### Orders & Positions / 订单与持仓

| Tool / 工具 | Description / 描述 |
|------|-------------|
| `place_market_order` | Execute a market order (with automatic pre-trade validation) / 执行市价单（带自动交易前验证） |
| `place_pending_order` | Place a limit/stop order (with automatic pre-trade validation) / 下挂单（带自动交易前验证） |
| `close_position` | Close an open position / 平仓 |
| `get_open_positions` | List open positions / 列出持仓 |
| `get_pending_orders` | List pending orders / 列出挂单 |

### History / 历史

| Tool / 工具 | Description / 描述 |
|------|-------------|
| `get_history_orders` | Historical orders / 历史订单 |
| `get_history_deals` | Historical deals / 历史成交 |

---

## Environment Variables / 环境变量

| Variable / 变量 | Default / 默认值 | Description / 描述 |
|----------|---------|-------------|
| `LOGIN` | — | MT5 account login / MT5 账户登录 |
| `PASSWORD` | — | MT5 account password / MT5 账户密码 |
| `SERVER` | — | MT5 broker server name / MT5 经纪商服务器名称 |
| `MT5_PATH` | auto / 自动 | Path to MT5 terminal executable / MT5 终端可执行文件路径 |
| `MT5_PORTABLE` | `true` | Enable portable mode / 启用便携模式 |
| `MCP_TRANSPORT` | `sse` | Transport: `sse`, `stdio`, `streamable-http` / 传输方式 |
| `MCP_HOST` | `0.0.0.0` | MCP server host / MCP 服务器主机 |
| `MCP_PORT` | `8080` | MCP server port / MCP 服务器端口 |

---

## Architecture / 架构

```
metatrader5-mcp-server/
├── src/
│   ├── metatrader_client/     # Core MT5 library (connection, orders, market, history)
│   │                          # 核心 MT5 库（连接、订单、市场、历史）
│   ├── metatrader_mcp/        # MCP server (FastMCP, stdio/SSE transport)
│   │                          # MCP 服务器（FastMCP、stdio/SSE 传输）
│   ├── metatrader_openapi/    # REST API (FastAPI, OpenAPI docs)
│   │                          # REST API（FastAPI、OpenAPI 文档）
│   └── metatrader_quote/      # WebSocket quote streaming server
│                              # WebSocket 行情推送服务器
└── tests/
```

---

## Credits / 致谢

- Base project / 基础项目: [ariadng/metatrader-mcp-server](https://github.com/ariadng/metatrader-mcp-server)
- Pre-trade check pattern inspired by / 交易前检查模式参考: [amirkhonov/metatrader5-mcp](https://github.com/amirkhonov/metatrader5-mcp)
- MetaTrader 5 Python API: [mql5.com/en/docs/python_metatrader5](https://www.mql5.com/en/docs/python_metatrader5)

---

## License / 许可证

MIT — see [LICENSE](LICENSE)

---

**Note / 注意**: This is financial software. Always test with a demo account before using with real funds.

**注意**：这是金融软件。在使用真实资金之前，请务必先使用模拟账户进行测试。
