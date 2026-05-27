# 国内 <1 元免邮 + 企业微信群 / Telegram 推送 MVP

这是一个 **MVP 代码骨架**，目标是：

- 抓取国内电商候选商品
- 过滤出 **普通用户可直接购买、实付 < 1 元、邮费 = 0** 的商品
- 去重后自动推送到 **企业微信群机器人** 和 / 或 **Telegram**
- 支持通过 **GitHub Actions 定时运行**

企业微信群机器人支持通过官方 webhook 向群中推送消息 [1](https://developer.work.weixin.qq.com/document/path/91770)。如果后续你要做更正式的多群分发，也可以升级为企业微信应用按 `chatid` 推送群聊 [2](https://developer.work.weixin.qq.com/document/path/90248)。Telegram Bot API 官方支持 bot 向群组、超级群组和频道发消息 [3](https://core.telegram.org/bots/api)。

## 1. MVP 范围

### 第一版做什么
- 支持多数据源适配器（京东 / 淘宝天猫 / 拼多多骨架）
- 标准化商品结构
- 严格规则过滤：
  - `final_price < 1.00`
  - `shipping_fee == 0`
  - 非新客价
  - 非会员专享
  - 非地区限制价
  - 有库存
- SQLite 去重
- 推送到企业微信群
- 推送到 Telegram
- GitHub Actions 定时运行

### 第一版不做什么
- 不做登录态
- 不做下单验证
- 不做购物车级别精确券后价
- 不做复杂动态反爬对抗
- 不做人工审核后台

## 2. 目录结构

```text
under1_wecom_mvp/
├── .github/workflows/
│   └── run-monitor.yml        # GitHub Actions 定时任务
├── app/
│   ├── config.py              # 配置加载
│   ├── models.py              # 数据模型
│   ├── filtering.py           # 严格规则过滤
│   ├── store.py               # SQLite 去重存储
│   ├── main.py                # 调度入口
│   ├── notifiers/
│   │   ├── wecom.py           # 企业微信群推送
│   │   └── telegram.py        # Telegram 推送
│   └── sources/
│       ├── base.py            # 采集器基类
│       ├── mock_source.py     # 可直接跑通的演示源
│       ├── jd.py              # 京东骨架
│       ├── taobao.py          # 淘宝/天猫骨架
│       └── pinduoduo.py       # 拼多多骨架
├── configs/
│   └── targets.example.yaml   # 目标配置示例
├── data/
│   ├── app.db                 # 去重状态库（GitHub Actions 会回写）
│   └── sample_candidates.json # 演示数据
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## 3. 本地运行

```bash
cd under1_wecom_mvp
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
cp configs/targets.example.yaml configs/targets.yaml
python -m app.main --dry-run
```

如果 dry-run 正常，再把 `.env` 中的推送配置填好：

```env
WECOM_WEBHOOK=https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=你的key
TELEGRAM_BOT_TOKEN=你的bot token
TELEGRAM_CHAT_ID=你的chat id
DRY_RUN=false
```

然后执行：

```bash
python -m app.main
```

## 4. GitHub Actions 部署

这个项目已经内置 workflow：

- 文件：`.github/workflows/run-monitor.yml`
- 触发方式：
  - 手动触发 `workflow_dispatch`
  - 定时触发 `*/15 * * * *`

### 你需要在 GitHub 仓库 Secrets 里设置：

- `WECOM_WEBHOOK`
- `TELEGRAM_BOT_TOKEN`
- `TELEGRAM_CHAT_ID`

### GitHub Actions 运行逻辑

1. checkout 仓库
2. 安装 Python 依赖
3. 检查 `data/app.db` 是否存在，不存在就初始化
4. 执行 `python -m app.main`
5. 如果 `data/app.db` 有变化，则自动 commit 回仓库

### 为什么要回写 `data/app.db`

因为 GitHub Actions runner 是临时环境，不会自动保留 SQLite 状态。为了保留“已推送去重记录”，这个 MVP 采用：

- **把 `data/app.db` 回写到仓库**

这样下次定时跑时还能记得哪些商品已经发过。

> 注意：这只是 MVP 方案。生产化建议改成单独的数据库或 KV 存储。

## 5. Telegram 配置说明

Telegram Bot API 官方支持 bot 发送消息到群组 / 超级群组 / 频道 [3](https://core.telegram.org/bots/api)。

### 基本流程
1. 用 `@BotFather` 创建 bot
2. 把 bot 拉进群
3. 获取 `bot token`
4. 获取目标群 `chat_id`
5. 填入 GitHub Secrets

## 6. 企业微信群配置说明

企业微信群机器人可直接提供 webhook，向该地址 `POST` 文本消息即可 [1](https://developer.work.weixin.qq.com/document/path/91770)。

### 基本流程
1. 在企业微信群里添加机器人
2. 拿到 webhook 地址
3. 填入 GitHub Secrets 的 `WECOM_WEBHOOK`

## 7. 严格规则定义

满足以下条件才推送：

- `final_price < 1`
- `shipping_fee == 0`
- `is_new_user_only == False`
- `is_membership_only == False`
- `is_region_locked == False`
- `stock_status == in_stock`

另外标题命中过滤词也会拦截，例如：
- 新客
- 首单
- 会员专享
- 试用
- 补差价
- 优惠券
- 运费券
- 券包

## 8. 推荐落地顺序

1. **先接 1 个最稳的数据源**（建议京东活动页 / 某类目列表 / 自有候选接口）
2. 跑通过滤、去重、推送
3. 再补淘宝/拼多多适配器
4. 最后增加人工审核与分类分群

## 9. 下一步建议

你可以基于这个骨架继续做：

1. 接入真实平台接口/页面解析
2. 增加人工审核后台
3. 做多群分发（按类目）
4. 把 GitHub Actions 的 SQLite 状态迁移到外部 DB

## 引用

- [1](https://developer.work.weixin.qq.com/document/path/91770) 企业微信官方消息推送配置说明
- [2](https://developer.work.weixin.qq.com/document/path/90248) 企业微信官方应用推送消息
- [3](https://core.telegram.org/bots/api) Telegram Bot API
