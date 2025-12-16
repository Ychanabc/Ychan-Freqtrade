# Ubuntu 源码部署（长期运行）

本文档面向：

- 长期跑 **实盘/模拟盘（trade / dry-run）**
- 同时需要 **回测/工具（webserver mode）**
- 启用 **FreqUI（Web UI）**
- 启用 **Telegram 机器人**

默认你使用本仓库源码部署（非 Docker），并使用仓库根目录脚本 `start_freqtrade.sh`。

---

## 1. 目录与约定

推荐目录结构（公私配置分离，策略放 userdir）：

```text
freqtrade/
├── start_freqtrade.sh
├── .venv/
└── user_data/
    ├── config.json                 # 公共配置（不包含任何密钥）
    ├── config-private.json         # 私密配置（交易所 key/secret、telegram token 等）
    ├── strategies/
    │   └── YourStrategy.py
    ├── data/                       # 下载数据、缓存等
    └── logs/
```

说明：

- **`config.json`**：可以提交到版本控制。
- **`config-private.json`**：不要提交到版本控制（建议 `.gitignore`）。

---

## 2. 系统前置检查

- **时间同步（必须）**：

```bash
timedatectl status
```

确认 `System clock synchronized: yes`。

- **防火墙**（建议）：先只放行你需要的端口（比如 22/8080 或反代端口）。

---

## 3. 拉代码

```bash
sudo apt-get update
sudo apt-get install -y git

git clone <your_repo_url>
cd freqtrade
```

---

## 4. 一键安装环境 + 安装 UI + 启动

### 4.1 初始化（首次）

```bash
chmod +x ./start_freqtrade.sh

./start_freqtrade.sh \
  --install-system-deps \
  --install-deps \
  --install-ui \
  --mode webserver \
  --language zh_CN
```

说明：

- `--install-system-deps`：apt 安装 `python3-venv/build-essential/...`
- `--install-deps`：创建 `.venv`，安装 `requirements-dev.txt` + `pip install -e .`
- `--install-ui`：执行 `freqtrade install-ui`
- `--mode webserver`：启动 webserver mode（回测/工具功能更完整）

### 4.2 常用启动命令

- **工具/回测/下载数据（webserver mode）**：

```bash
./start_freqtrade.sh --mode webserver --config user_data/config.json --language zh_CN
```

- **实盘/模拟盘（trade mode）**：

```bash
./start_freqtrade.sh --mode trade --config user_data/config.json --language zh_CN
```

> 注：官方文档里明确：trade/dry-run 模式下 UI 将在 API 端口提供。

---

## 5. 配置文件（交易所/策略/telegram）怎么配

### 5.1 生成基础配置（推荐）

进入虚拟环境：

```bash
source .venv/bin/activate
```

生成基础配置：

```bash
freqtrade new-config --config user_data/config.json
```

### 5.2 配置文件位置

- 默认：当前目录 `./config.json`
- 推荐：`user_data/config.json`
- 指定：启动时 `-c/--config`（你也可以用多份 config 合并）

### 5.3 公私配置分离（强烈推荐）

- `user_data/config.json`：不放任何密钥。
- `user_data/config-private.json`：只放敏感信息。

Freqtrade 支持多 `-c` 合并（后者覆盖前者）：

```bash
freqtrade trade \
  -c user_data/config.json \
  -c user_data/config-private.json \
  --language zh_CN
```

### 5.4 交易所配置（Exchange）

在配置中通常是 `exchange` 段落（示意）：

```json
{
  "exchange": {
    "name": "binance",
    "key": "<in private config or env>",
    "secret": "<in private config or env>",
    "ccxt_config": {},
    "ccxt_async_config": {}
  }
}
```

敏感信息建议放：

- `config-private.json`，或
- 环境变量（优先级更高）：
  - `FREQTRADE__EXCHANGE__KEY`
  - `FREQTRADE__EXCHANGE__SECRET`

### 5.5 策略配置

- 策略文件：`user_data/strategies/YourStrategy.py`
- 启动指定策略：

```bash
freqtrade trade -c user_data/config.json --strategy YourStrategy
```

或者在 config 内指定策略相关字段（以你当前配置格式为准）。

> 说明：UI 不等同“配置中心”，运行中更换策略一般需要 **改配置/改启动参数并重启进程**。

### 5.6 Telegram 机器人配置

在配置里通常是 `telegram` 段落（示意）：

```json
{
  "telegram": {
    "enabled": true,
    "token": "<in private config or env>",
    "chat_id": "<chat id>",
    "notification_settings": {}
  }
}
```

敏感信息建议放：

- `config-private.json`，或
- 环境变量：
  - `FREQTRADE__TELEGRAM__TOKEN`
  - `FREQTRADE__TELEGRAM__CHAT_ID`

---

## 6. FreqUI（Web UI）怎么访问

### 6.1 UI 安装/更新

```bash
source .venv/bin/activate
freqtrade install-ui
```

### 6.2 访问地址

UI 通过 API 端口提供，默认常见为：

- `http://127.0.0.1:8080`

公网部署建议：

- API 只监听 `127.0.0.1`
- 使用 Nginx/Traefik 反代 + HTTPS
- 配置 API 认证，并设置防火墙

---

## 7. 两种长期运行方式（推荐 systemd）

### 7.1 推荐方式：systemd 管理进程

建议为两个用途分开两个 service：

- `freqtrade-trade.service`：实盘/模拟盘
- `freqtrade-webserver.service`：回测/工具

这样互不干扰，升级/重启更安全。

#### 7.1.1 创建一个专用用户（可选但推荐）

```bash
sudo adduser --disabled-password --gecos "" freqtrade
```

把代码放到该用户目录（示意）：

```bash
sudo mkdir -p /opt/freqtrade
sudo chown -R freqtrade:freqtrade /opt/freqtrade
```

#### 7.1.2 trade service（示例）

创建文件：`/etc/systemd/system/freqtrade-trade.service`

```ini
[Unit]
Description=Freqtrade (trade mode)
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=freqtrade
Group=freqtrade
WorkingDirectory=/opt/freqtrade

# 建议把敏感信息放到 /etc/freqtrade/freqtrade.env
EnvironmentFile=-/etc/freqtrade/freqtrade.env

ExecStart=/opt/freqtrade/.venv/bin/freqtrade trade -c /opt/freqtrade/user_data/config.json -c /opt/freqtrade/user_data/config-private.json
Restart=always
RestartSec=5

# 日志（也可以改为使用 journald）
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
```

启用并启动：

```bash
sudo systemctl daemon-reload
sudo systemctl enable freqtrade-trade
sudo systemctl start freqtrade-trade

sudo journalctl -u freqtrade-trade -f
```

#### 7.1.3 webserver service（示例）

创建文件：`/etc/systemd/system/freqtrade-webserver.service`

```ini
[Unit]
Description=Freqtrade (webserver mode)
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=freqtrade
Group=freqtrade
WorkingDirectory=/opt/freqtrade
EnvironmentFile=-/etc/freqtrade/freqtrade.env

ExecStart=/opt/freqtrade/.venv/bin/freqtrade webserver -c /opt/freqtrade/user_data/config.json -c /opt/freqtrade/user_data/config-private.json
Restart=always
RestartSec=5

StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
```

启用并启动：

```bash
sudo systemctl daemon-reload
sudo systemctl enable freqtrade-webserver
sudo systemctl start freqtrade-webserver

sudo journalctl -u freqtrade-webserver -f
```

### 7.2 不推荐但可用：screen/tmux

适合快速试跑，不建议生产环境长期依赖。

---

## 8. 环境变量文件（存放密钥）

创建：`/etc/freqtrade/freqtrade.env`

```bash
sudo mkdir -p /etc/freqtrade
sudo nano /etc/freqtrade/freqtrade.env
```

示例内容：

```bash
FREQTRADE__EXCHANGE__KEY=xxxx
FREQTRADE__EXCHANGE__SECRET=yyyy
FREQTRADE__TELEGRAM__TOKEN=zzzz
FREQTRADE__TELEGRAM__CHAT_ID=123456
```

权限建议：

```bash
sudo chown root:freqtrade /etc/freqtrade/freqtrade.env
sudo chmod 640 /etc/freqtrade/freqtrade.env
```

---

## 9. 常用检查/排错

- 查看最终合并配置：

```bash
source .venv/bin/activate
freqtrade show-config -c user_data/config.json -c user_data/config-private.json
```

- 查看服务日志：

```bash
sudo journalctl -u freqtrade-trade -f
sudo journalctl -u freqtrade-webserver -f
```

- 端口检查：

```bash
ss -ltnp | grep 8080
```

---

## 10. 你当前仓库的 i18n 验证（可选）

- UI/REST i18n 信息：

```bash
curl -s http://127.0.0.1:8080/api/v1/i18n | jq
curl -s http://127.0.0.1:8080/api/v1/i18n/zh_CN | jq
```

- Telegram `/help` 输出：切到 `zh_CN` 后验证关键文案是否为中文。
