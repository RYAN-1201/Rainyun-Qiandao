<p align="center">
  <img src="docs/images/logo.png" alt="Rainyun-Qiandao" width="96" height="96" />
</p>

<h1 align="center">Rainyun-Qiandao</h1>

<p align="center">
  雨云每日自动签到<br />
  Docker 定时运行 · GitHub Actions · Linux 主机
</p>

用 Selenium 打开雨云页面完成签到，验证码由仓库内的识别逻辑处理。账号、通知和运行参数都通过环境变量配置。

> 本仓库由我们做二次运维。直接上游是 [LeapYa/Rainyun-Qiandao](https://github.com/LeapYa/Rainyun-Qiandao)，原始来源是 [SerendipityR-2022/Rainyun-Qiandao](https://github.com/SerendipityR-2022/Rainyun-Qiandao)。
> 本仓库不是雨云官方项目。页面或验证方式变更后，签到可能暂时失效。

---

## 目录

- [功能](#功能)
- [快速开始](#快速开始)
- [GitHub Actions](#github-actions)
- [Linux 主机](#linux-主机)
- [配置](#配置)
- [代理](#代理)
- [已知限制](#已知限制)
- [致谢](#致谢)
- [说明](#说明)

---

## 功能

| | |
| --- | --- |
| **签到** | 多账号并发执行；用户名和密码用 `\|` 分隔，顺序一一对应 |
| **部署** | Docker Compose 定时运行或单次运行；也可在宝塔面板 / Linux 上用计划任务执行 |
| **Actions** | 北京时间 `06:45` 运行一次，`12:00` 再兜底一次；当天已成功则跳过 |
| **通知** | PushPlus、WXPusher、钉钉、邮件；内容超长时自动改发精简报告 |
| **截图** | 可按全部、仅失败或不截图三种方式附在通知里，并压缩图片 |
| **代理** | 先探测 `app.rainyun.com` 能否直连；需要时可填写代理接口 |
| **奖励** | `DAILY_REWARD=points` 领取 500 积分，`lottery` 领取抽奖券 |

---

## 快速开始

拉取本仓库：

```bash
git clone --depth 1 https://github.com/RYAN-1201/Rainyun-Qiandao.git
cd Rainyun-Qiandao
```

复制配置文件：

```bash
cp .env.example .env
```

Windows PowerShell 使用：

```powershell
copy .env.example .env
```

编辑 `.env`，至少填写 `RAINYUN_USERNAME` 和 `RAINYUN_PASSWORD`。

### Docker Compose（推荐）

定时运行，默认每天 `08:00` 执行：

```bash
docker compose up -d rainyun-schedule
docker compose logs -f rainyun-schedule
```

停止：

```bash
docker compose down
```

只跑一次，用来检查账号配置：

```bash
docker compose --profile once up rainyun-once
```

日志写在 `logs/`，临时文件写在 `temp/`。

---

## GitHub Actions

在仓库 **Settings → Secrets and variables → Actions** 中添加：

- `RAINYUN_USERNAME`
- `RAINYUN_PASSWORD`

需要通知时，再添加对应的通知 Secrets。可选 Secrets 还包括 `DAILY_REWARD` 和 `SCREENSHOT_MODE`。

工作流名称是「雨云每日签到」。也可以在 Actions 页面手动触发；手动运行时可临时填写测试账号，留空则使用 Secrets。

如果这是一份新的 Fork，需要先打开 **Actions** 页面并启用工作流，再手动运行一次。公开仓库如果连续 60 天没有提交，GitHub 会停用定时工作流。本仓库的签到工作流会在最后一次提交距今达到 45 天时写入保活提交。

---

## Linux 主机

这条路径适合不能用 Docker 的环境。完整安装 Python 和 Chromium 大约需要 200MB 到 300MB 磁盘空间。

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

`script/run_bt.sh` 会读取项目根目录的 `.env`，并以单次模式执行签到。具体几点运行由计划任务决定。

无桌面的 Linux 环境需要可用的显示。Docker 镜像会自行处理；本机直接运行时可配合 `xvfb-run`。

---

## 配置

### 必填

| 变量 | 说明 |
| --- | --- |
| `RAINYUN_USERNAME` | 雨云账号，多个账号用 `\|` 分隔 |
| `RAINYUN_PASSWORD` | 对应密码，多个密码用 `\|` 分隔 |

### 通知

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

### 运行参数

| 变量 | 说明 | `.env.example` 中的值 |
| --- | --- | --- |
| `SCHEDULE_TIME` | 定时执行时间，仅 `schedule` 模式有效 | `08:00` |
| `TZ` | 时区 | `Asia/Shanghai` |
| `DEBUG` | 是否输出调试日志 | `false` |
| `MAX_DELAY` | 多账号错峰启动的最大随机延时（秒） | `15` |
| `MAX_WORKERS` | 最大并发数 | `3` |
| `TIMEOUT` | 页面等待超时（毫秒） | `30000` |
| `CHECKIN_MAX_RETRIES` | 签到失败后的重试次数 | `2` |
| `DAILY_REWARD` | `points` 或 `lottery` | 不填时按 `points` |
| `PROXY_API_URL` | 代理接口地址；不填则不走自建代理 | 空 |
| `SCREENSHOT_MODE` | `all` / `failed_only` / `none` | `failed_only` |
| `SCREENSHOT_QUALITY` | 截图 JPEG 质量上限，范围 10-100 | `35` |
| `TINYPNG_API_KEY` | [TinyPNG](https://tinypng.com/developers) Key；不填则本地压缩 | 空 |

`RUN_MODE` 由启动方式决定：Docker 定时服务使用 `schedule`，单次容器、Actions 和 `script/run_bt.sh` 使用 `once`。

账号和密码只放在 `.env` 或 GitHub Secrets 中，不要写进脚本。

---

## 代理

雨云可能拦截部分机房 IP，页面会表现为连接失败。程序会先探测直连；直连可用时优先直连，不可用时再尝试获取代理。国内网络本地运行通常可以直接访问。

如果要给每个账号单独指定代理，在 `.env` 中设置：

```bash
PROXY_API_URL=http://your-proxy-api.com/get?token=xxx
```

接口可以返回纯文本 `ip:port`、带协议的 URL，或包含 `ip` / `port` / `proxy` 字段的 JSON。每个账号签到前会单独取一次代理并检查连通性；获取失败时改用本机网络继续签到。

---

## 已知限制

- 当前签到会走 Cap 验证。程序默认使用干净浏览器模式，避免注入会被检测的脚本。
- 海外环境访问雨云可能被拒绝。程序会尝试更换代理并重试；多次失败时可重新运行，或自行配置可用代理。
- 提示账号或密码错误时，先到 [雨云登录页](https://app.rainyun.com/auth/login) 手动登录确认。
- `RAINYUN_USERNAME` 或 `RAINYUN_PASSWORD` 为空时，程序会直接报未配置账号密码。
- 页面加载较慢时，可能出现 `NoSuchElementException` 或 `TimeoutException`。可以增大 `TIMEOUT` 后重试。
- 本仓库目前未开放 Issues。

---

## 致谢

| 阶段 | 作者 | 仓库 | 说明 |
| --- | --- | --- | --- |
| 原版 | SerendipityR-2022 | [Rainyun-Qiandao](https://github.com/SerendipityR-2022/Rainyun-Qiandao) | 原始雨云签到实现 |
| 直接上游 | LeapYa | [Rainyun-Qiandao](https://github.com/LeapYa/Rainyun-Qiandao) | Docker、Actions 与后续功能维护 |
| 二次运维 | 本仓库维护者 | [Rainyun-Qiandao](https://github.com/RYAN-1201/Rainyun-Qiandao) | 我们在上游之上做二次运维 |

验证码识别相关思路源自 [RainyunCheckIn@FalseHappiness](https://github.com/FalseHappiness/RainyunCheckIn)。

代理来源的选取参考了 [freeproxy](https://github.com/CharlesPikachu/freeproxy)。

分发或继续修改时，请保留上述出处和致谢。

---

## 说明

本项目仅供技术交流与学习参考，请遵守相关法律法规，不要用于商业或非法用途。请不要把本项目分享到雨云官方相关讨论社区或群组。
