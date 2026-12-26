<p align="center">
  <h1 align="center">Rainyun-Qiandao</h1>
</p>
<p align="center">
  雨云每日自动签到工具，支持 Docker、GitHub Actions 和 Linux 主机部署。
</p>
<p align="center">
  <img alt="GitHub stars" src="https://img.shields.io/github/stars/RYAN-1201/Rainyun-Qiandao?style=flat-square&logo=GitHub">
  <img alt="GitHub language" src="https://img.shields.io/github/languages/top/RYAN-1201/Rainyun-Qiandao?style=flat-square">
  <img alt="GitHub last commit" src="https://img.shields.io/github/last-commit/RYAN-1201/Rainyun-Qiandao?style=flat-square">
</p>

> 本仓库由我们做二次运维。直接上游是 [LeapYa/Rainyun-Qiandao](https://github.com/LeapYa/Rainyun-Qiandao)，原始来源是 [SerendipityR-2022/Rainyun-Qiandao](https://github.com/SerendipityR-2022/Rainyun-Qiandao)。完整出处见文末致谢。

> 仅供个人学习与技术交流。请遵守雨云服务条款和当地法律法规，不要用于商业或违规用途。

## 功能特性

- ✅ Docker 部署：使用仓库内的 `Dockerfile` 与 `docker-compose.yml`
- ✅ GitHub Actions：按计划自动签到，无需自备服务器
- ✅ 宝塔面板 / Linux：用 `script/run_bt.sh` 配合计划任务运行
- ✅ 多账号：用户名和密码用 `|` 分隔，账号之间并发执行
- ✅ 多通道通知：PushPlus、WXPusher、钉钉、邮件
- ✅ 代理：可填写代理接口；直连失败时也会尝试自动获取可用代理
- ✅ 截图：签到结果可截图并压缩后随通知发出
- ✅ 奖励选择：每日奖励可选 500 积分或抽奖券

## 快速开始

### 1. 拉取本仓库

```bash
git clone --depth 1 https://github.com/RYAN-1201/Rainyun-Qiandao.git
cd Rainyun-Qiandao
```

### 2. 填写配置

把 `.env.example` 复制为 `.env`，再按注释填写账号信息。

Windows PowerShell:

```powershell
copy .env.example .env
```

Linux / macOS:

```bash
cp .env.example .env
```

多个账号、多个密码都用竖线 `|` 分隔，数量和顺序需要一一对应。

### 3. 选择一种运行方式

**Docker 定时运行（推荐）**

```bash
sudo docker compose up -d rainyun-schedule
sudo docker compose logs -f rainyun-schedule
```

停止：

```bash
sudo docker compose down
```

**Docker 单次运行**

```bash
sudo docker compose --profile once up rainyun-once
```

**GitHub Actions**

在仓库 **Settings → Secrets and variables → Actions** 中至少添加 `RAINYUN_USERNAME` 和 `RAINYUN_PASSWORD`。需要通知时，再添加对应的通知 Secrets。可选 Secrets 还包括 `DAILY_REWARD` 和 `SCREENSHOT_MODE`。

本仓库的「雨云每日签到」工作流默认在北京时间 `06:45` 运行一次，`12:00` 再兜底一次。当天已经签到成功时，后续运行会跳过。也可以在 Actions 页面手动触发。

如果这是一份新的 Fork，需要先打开 **Actions** 页面并启用工作流，再手动运行一次。公开仓库如果连续 60 天没有提交，GitHub 会停用定时工作流。本仓库的签到工作流会在最后一次提交距今达到 45 天时写入保活提交。

**宝塔面板或 Linux 主机**

完整安装 Python 和 Chromium 大约需要 200MB 到 300MB 磁盘空间。

1. 安装 Python 3.8 或更高版本。
2. 有 root 权限时安装 Chromium：

```bash
chmod +x script/install_chromium.sh
sudo ./script/install_chromium.sh
```

3. 创建虚拟环境并安装依赖：

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

4. 添加计划任务，把路径改成实际项目目录：

```bash
bash /www/wwwroot/Rainyun-Qiandao/script/run_bt.sh
```

`script/run_bt.sh` 会读取项目根目录的 `.env`，并以单次模式执行签到。

## 配置说明

### 必填

| 变量 | 说明 |
| --- | --- |
| `RAINYUN_USERNAME` | 雨云账号 |
| `RAINYUN_PASSWORD` | 对应密码 |

### 通知（可选）

至少配置一种通知，才能收到签到结果。

| 变量 | 说明 |
| --- | --- |
| `PUSHPLUS_TOKEN` | [PushPlus](http://www.pushplus.plus/) Token |
| `WXPUSHER_APP_TOKEN` | [WXPusher](http://wxpusher.zjiecode.com/admin/) App Token |
| `WXPUSHER_UIDS` | WXPusher 用户 UID，多个用逗号分隔 |
| `WXPUSHER_TOPIC_IDS` | WXPusher 主题 ID，多个用逗号分隔 |
| `DINGTALK_ACCESS_TOKEN` | 钉钉机器人 Access Token |
| `DINGTALK_SECRET` | 钉钉机器人加签密钥，可选 |
| `SMTP_HOST` | SMTP 服务器，例如 `smtp.qq.com` |
| `SMTP_PORT` | SMTP 端口，常用 `465` 或 `587` |
| `SMTP_USER` | SMTP 用户名 |
| `SMTP_PASS` | SMTP 授权码 |
| `SMTP_TO` | 收件人；不填时发给第一个签到账号 |

通知内容超过渠道长度限制时，程序会依次改发无截图报告和精简摘要。

### 运行参数（可选）

| 变量 | 说明 | 常用默认值 |
| --- | --- | --- |
| `RUN_MODE` | `schedule` 为进程内定时，`once` 为只跑一次 | Docker 定时模式使用 `schedule` |
| `SCHEDULE_TIME` | 定时执行时间，仅 `schedule` 模式有效 | `08:00` |
| `TZ` | 时区 | `Asia/Shanghai` |
| `DEBUG` | 是否输出调试日志 | `false` |
| `MAX_DELAY` | 多账号错峰启动的最大随机延时（秒） | `15` |
| `MAX_WORKERS` | 最大并发数 | `3` |
| `TIMEOUT` | 页面等待超时（毫秒） | `30000` |
| `CHECKIN_MAX_RETRIES` | 签到失败后的重试次数 | `2` |
| `DAILY_REWARD` | `points` 领取 500 积分，`lottery` 领取抽奖券 | `points` |
| `PROXY_API_URL` | 代理接口地址；不填则不走自建代理 | 空 |
| `SCREENSHOT_MODE` | `all` / `failed_only` / `none` | `failed_only` |
| `SCREENSHOT_QUALITY` | 截图 JPEG 质量上限，范围 10-100 | `35` |
| `TINYPNG_API_KEY` | [TinyPNG](https://tinypng.com/developers) Key；不填则本地压缩 | 空 |

### 代理（可选）

雨云可能拦截部分机房 IP。程序会先探测 `app.rainyun.com` 是否可直连；直连可用时优先直连，不可用时再尝试获取代理。国内网络本地运行通常可以直接访问。

如果要给每个账号单独指定代理，在 `.env` 中设置：

```bash
PROXY_API_URL=http://your-proxy-api.com/get?token=xxx
```

接口可以返回纯文本 `ip:port`、带协议的 URL，或包含 `ip` / `port` / `proxy` 字段的 JSON。每个账号签到前会单独取一次代理并检查连通性；获取失败时改用本机网络继续签到。

### 账号安全

- 账号和密码只放在环境变量或 GitHub Secrets 中，不要写进脚本。
- 建议使用单独的签到账号。

## 常见问题

**Actions 或海外主机提示连接失败、登录超时**

海外环境访问雨云可能被拒绝。程序会尝试更换代理并重试。如果多次失败，可以重新手动运行一次，或自行配置可用代理。

**提示账号或密码错误**

先到 [雨云登录页](https://app.rainyun.com/auth/login) 手动登录确认。手动登录正常但脚本仍失败时，请核对本仓库中的账号配置和运行日志。本仓库目前未开放 Issues。

**提示未配置雨云账号密码**

`RAINYUN_USERNAME` 或 `RAINYUN_PASSWORD` 为空。Docker 和 Linux 请检查 `.env`，GitHub Actions 请检查 Secrets。

**找不到元素或等待超时**

页面加载较慢时可能出现 `NoSuchElementException` 或 `TimeoutException`。可以增大 `TIMEOUT`，或换到网络更稳定的环境再试。

**签到停在验证步骤**

当前雨云签到会走 Cap 验证。程序默认使用干净浏览器模式，并在无桌面环境中配合虚拟显示运行。如果本机缺少显示环境，先确认 Docker、Actions 或 `xvfb-run` 是否按上面的方式启动。

## 致谢

### 项目演进

| 阶段 | 作者 | 仓库 | 说明 |
| --- | --- | --- | --- |
| 原版 | SerendipityR-2022 | [Rainyun-Qiandao](https://github.com/SerendipityR-2022/Rainyun-Qiandao) | 原始雨云签到实现 |
| 直接上游 | LeapYa | [Rainyun-Qiandao](https://github.com/LeapYa/Rainyun-Qiandao) | Docker、Actions 与后续功能维护 |
| 二次运维 | 本仓库维护者 | [Rainyun-Qiandao](https://github.com/RYAN-1201/Rainyun-Qiandao) | 我们在上游之上做二次运维 |

验证码识别相关思路源自 [RainyunCheckIn@FalseHappiness](https://github.com/FalseHappiness/RainyunCheckIn)，在此一并感谢。

代理来源的选取参考了 [freeproxy](https://github.com/CharlesPikachu/freeproxy)，感谢原作者开源。

分发或继续修改时，请保留上述出处和致谢。

## 免责声明

本项目仅供技术交流与学习参考，请遵守相关法律法规，不要用于商业或非法用途。请不要把本项目分享到雨云官方相关讨论社区或群组。使用本工具产生的后果由使用者自行承担。
