# X 推文抓取工具 + @aleabitoreddit 推文存档

## 文件说明

| 文件 | 内容 |
|---|---|
| `x_scraper.py` | 抓取脚本。改用户名 + 填自己的 cookie 即可抓任意账号 |
| `tweets_aleabitoreddit_readable.txt` | 732 条推文，按时间正序，人类可读 |
| `tweets_aleabitoreddit.csv` | 同上，表格版（Excel 可开，含赞/转/阅量/链接） |
| `tweets_aleabitoreddit.json` | 同上，结构化数据，便于二次分析 |

存档时间范围（北京时间）：2026-03-23 ~ 2026-06-08，约 2.5 个月、732 条。
（X 时间线接口有深度上限，再往前翻不到；要更早的需用搜索接口按关键词补抓。）

## 怎么用脚本抓别人

1. **改要抓的人**：打开 `x_scraper.py`，把第 53 行的
   `SCREEN_NAME = "aleabitoreddit"` 改成目标用户名（@ 后那串，不带 @）。

2. **填你自己的登录 cookie**（脚本顶部注释【二】有图文步骤）：
   - 浏览器登录 https://x.com → F12 → Application → Cookies → https://x.com
   - 复制 `auth_token` 和 `ct0` 两个值，填到脚本的 `AUTH_TOKEN` / `CT0`。

3. **运行**：`pip install requests` 后 `python3 x_scraper.py`
   会生成 `tweets_<用户名>.json` 和 `.csv`。

## ⚠️ 安全须知

- `auth_token` 是你的登录令牌，等于账号钥匙。**分享脚本前务必把 AUTH_TOKEN / CT0 改回占位符**，别把填了真值的版本发出去。
- 用完建议去 X → 设置 → 安全 → "应用以及会话" → 登出其它会话，让 token 失效。
- 仅作个人备份/研究，遵守 X 服务条款，抓取频率别太高（脚本已内置 1.5s 限速）。
- query id / Bearer 偶尔会被 X 更新导致失效，脚本注释里写了如何替换。
