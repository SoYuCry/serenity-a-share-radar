#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
X (Twitter) 用户推文抓取脚本
============================

调用 X 内部 GraphQL 接口，按游标分页抓取指定用户的时间线推文，
保存为 JSON + CSV。适合对某个账号的历史推文做批量备份 / 分析。

------------------------------------------------------------------
【一、改这里：要抓谁】
------------------------------------------------------------------
把 SCREEN_NAME 改成目标用户的 @ 后面那串（不要带 @）即可抓别人。
例如要抓 https://x.com/elonmusk  ->  SCREEN_NAME = "elonmusk"

------------------------------------------------------------------
【二、改这里：填你自己的登录凭证 (token)】
------------------------------------------------------------------
X 现在不登录无法读取时间线，需要从你【已登录】的浏览器里取两个 cookie：

  1. 浏览器打开并登录 https://x.com
  2. 按 F12 打开开发者工具 -> 顶部选 "Application"(应用) 标签
  3. 左侧展开 "Cookies" -> 点 "https://x.com"
  4. 在右边列表里找到这两行，把它们的 Value 复制下来：
        auth_token   ->  填到下面 AUTH_TOKEN
        ct0          ->  填到下面 CT0
  5. 填好后直接运行：  python3 x_scraper.py

⚠️ 安全提示：
  - auth_token 等于你的登录令牌，相当于账号钥匙，【不要】把填好的脚本发给别人，
    分享时务必把 AUTH_TOKEN / CT0 改回占位符。
  - 用完建议去 X 设置 -> 安全 -> "应用以及会话" -> 登出其它会话，让该 token 失效。
  - 批量抓取属于个人备份/研究用途，请遵守 X 的服务条款，频率不要太高。

------------------------------------------------------------------
【三、BEARER 是什么？】
------------------------------------------------------------------
下面的 BEARER 是 X 网页前端写死的公开令牌（所有访客都一样，不是隐私），
一般不用改。X 偶尔会更新它；若脚本突然全部 401/403，可从浏览器开发者工具
Network 面板里任意一个 api 请求的 "authorization: Bearer ..." 里复制最新值替换。
"""

import json
import time

import requests

# ============================ 配置区 ============================

# (1) 要抓的用户名（@ 后面那串，不带 @）。换个人直接改这里。
SCREEN_NAME = "aleabitoreddit"

# (2) 你自己的登录 cookie（按上面【二】的步骤获取，别外泄）
AUTH_TOKEN = "在此粘贴你的 auth_token"
CT0        = "在此粘贴你的 ct0"

# (3) 抓多少页（每页约 16-20 条；X 时间线有深度上限，翻到底会自动停）
MAX_PAGES = 45

# (4) X 网页公开 Bearer（通常不用改）
BEARER = ("AAAAAAAAAAAAAAAAAAAAANRILgAAAAAAnNwIzUejRCOuH5E6I8xnZz4puTs%3D"
          "1Zv7ttfk8LF81IUq16cHjhLTvJu4FA33AGWWjCpTnA")

# 输出文件名（自动带上用户名）
OUT_JSON = f"tweets_{SCREEN_NAME}.json"
OUT_CSV  = f"tweets_{SCREEN_NAME}.csv"

# ===============================================================

# UserByScreenName / UserTweets 的 GraphQL query id（X 偶尔会变，失效时从
# 浏览器 Network 面板对应请求的 URL 里复制新的那串替换即可）
QID_USER_BY_NAME = "32pL5BWe9WKeSK1MoPvFQQ"
QID_USER_TWEETS  = "E3opETHurmVJflFsUBVuUQ"


def make_session() -> requests.Session:
    if "粘贴" in AUTH_TOKEN or "粘贴" in CT0:
        raise SystemExit(
            "请先在脚本配置区填入 AUTH_TOKEN 和 CT0（见文件顶部说明【二】）。")
    s = requests.Session()
    s.headers.update({
        "authorization": "Bearer " + BEARER,
        "x-csrf-token": CT0,
        "x-twitter-auth-type": "OAuth2Session",
        "x-twitter-active-user": "yes",
        "content-type": "application/json",
        "user-agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                       "AppleWebKit/537.36 (KHTML, like Gecko) "
                       "Chrome/120.0 Safari/537.36"),
    })
    s.cookies.set("auth_token", AUTH_TOKEN, domain=".x.com")
    s.cookies.set("ct0", CT0, domain=".x.com")
    return s


def get_user_id(s: requests.Session, screen_name: str) -> str:
    """用用户名换 user_id（rest_id）。"""
    variables = {"screen_name": screen_name}
    features = {
        "hidden_profile_subscriptions_enabled": True,
        "profile_label_improvements_pcf_label_in_post_enabled": True,
        "rweb_tipjar_consumption_enabled": True,
        "responsive_web_graphql_exclude_directive_enabled": True,
        "verified_phone_label_enabled": False,
        "subscriptions_verification_info_is_identity_verified_enabled": True,
        "subscriptions_verification_info_verified_since_enabled": True,
        "highlights_tweets_tab_ui_enabled": True,
        "responsive_web_twitter_article_notes_tab_enabled": True,
        "subscriptions_feature_can_gift_premium": True,
        "creator_subscriptions_tweet_preview_api_enabled": True,
        "responsive_web_graphql_skip_user_profile_image_extensions_enabled": False,
        "responsive_web_graphql_timeline_navigation_enabled": True,
    }
    url = f"https://x.com/i/api/graphql/{QID_USER_BY_NAME}/UserByScreenName"
    r = s.get(url, params={"variables": json.dumps(variables),
                           "features": json.dumps(features)}, timeout=30)
    if r.status_code != 200:
        raise SystemExit(f"获取 user_id 失败 HTTP {r.status_code}: {r.text[:300]}")
    u = r.json()["data"]["user"]["result"]
    leg = u.get("legacy", {})
    print(f"用户: {leg.get('name')} (@{leg.get('screen_name')}) | "
          f"推文数 {leg.get('statuses_count')} | 粉丝 {leg.get('followers_count')}")
    return u["rest_id"]


# UserTweets 需要的 features（X 要求传全，缺字段会 400）
TWEETS_FEATURES = {
    "rweb_video_screen_enabled": False,
    "profile_label_improvements_pcf_label_in_post_enabled": True,
    "rweb_tipjar_consumption_enabled": True,
    "responsive_web_graphql_exclude_directive_enabled": True,
    "verified_phone_label_enabled": False,
    "creator_subscriptions_tweet_preview_api_enabled": True,
    "responsive_web_graphql_timeline_navigation_enabled": True,
    "responsive_web_graphql_skip_user_profile_image_extensions_enabled": False,
    "premium_content_api_read_enabled": False,
    "communities_web_enable_tweet_community_results_fetch": True,
    "c9s_tweet_anatomy_moderator_badge_enabled": True,
    "responsive_web_grok_analyze_button_fetch_trends_enabled": False,
    "responsive_web_grok_analyze_post_followups_enabled": True,
    "responsive_web_jetfuel_frame": False,
    "responsive_web_grok_share_attachment_enabled": True,
    "articles_preview_enabled": True,
    "responsive_web_edit_tweet_api_enabled": True,
    "graphql_is_translatable_rweb_tweet_is_translatable_enabled": True,
    "view_counts_everywhere_api_enabled": True,
    "longform_notetweets_consumption_enabled": True,
    "responsive_web_twitter_article_tweet_consumption_enabled": True,
    "tweet_awards_web_tipping_enabled": False,
    "responsive_web_grok_show_grok_translated_post": False,
    "responsive_web_grok_analysis_button_from_backend": True,
    "creator_subscriptions_quote_tweet_preview_enabled": False,
    "freedom_of_speech_not_reach_fetch_enabled": True,
    "standardized_nudges_misinfo": True,
    "tweet_with_visibility_results_prefer_gql_limited_actions_policy_enabled": True,
    "longform_notetweets_rich_text_read_enabled": True,
    "longform_notetweets_inline_media_enabled": True,
    "responsive_web_grok_image_annotation_enabled": True,
    "responsive_web_enhance_cards_enabled": False,
}


def parse_page(data: dict, out: list) -> str | None:
    """从一页响应里抽取推文，追加到 out，返回下一页 cursor（无则 None）。"""
    cursor = None
    try:
        insts = data["data"]["user"]["result"]["timeline_v2"]["timeline"]["instructions"]
    except KeyError:
        try:
            insts = data["data"]["user"]["result"]["timeline"]["timeline"]["instructions"]
        except KeyError:
            return None
    for ins in insts:
        for e in ins.get("entries", []):
            eid = e.get("entryId", "")
            if eid.startswith("cursor-bottom"):
                cursor = e["content"]["value"]
            if not eid.startswith("tweet-"):
                continue
            try:
                res = e["content"]["itemContent"]["tweet_results"]["result"]
                if res.get("__typename") == "TweetWithVisibilityResults":
                    res = res["tweet"]
                leg = res["legacy"]
                # 长推正文在 note_tweet 里，优先取
                note = (res.get("note_tweet", {})
                           .get("note_tweet_results", {})
                           .get("result", {})
                           .get("text"))
                text = note or leg.get("full_text", "")
                out.append({
                    "id": leg.get("id_str"),
                    "date": leg.get("created_at"),
                    "text": text,
                    "likes": leg.get("favorite_count"),
                    "retweets": leg.get("retweet_count"),
                    "replies": leg.get("reply_count"),
                    "views": res.get("views", {}).get("count"),
                    "url": f"https://x.com/{SCREEN_NAME}/status/{leg.get('id_str')}",
                })
            except (KeyError, TypeError):
                pass
    return cursor


def fetch_timeline(s: requests.Session, user_id: str) -> list:
    all_tweets, cursor = [], None
    url = f"https://x.com/i/api/graphql/{QID_USER_TWEETS}/UserTweets"
    for page in range(MAX_PAGES):
        variables = {"userId": user_id, "count": 20, "includePromotedContent": False,
                     "withQuickPromoteEligibilityTweetFields": True, "withVoice": True}
        if cursor:
            variables["cursor"] = cursor
        try:
            r = s.get(url, params={"variables": json.dumps(variables),
                                   "features": json.dumps(TWEETS_FEATURES)}, timeout=30)
            if r.status_code != 200:
                print(f"page {page}: HTTP {r.status_code} {r.text[:150]} -> 停止")
                break
            before = len(all_tweets)
            new_cursor = parse_page(r.json(), all_tweets)
            got = len(all_tweets) - before
            print(f"page {page}: +{got} (累计 {len(all_tweets)})", flush=True)
            # 到底/无新内容/游标不变 -> 停止
            if not new_cursor or new_cursor == cursor or (got == 0 and page > 2):
                break
            cursor = new_cursor
            time.sleep(1.5)  # 温和限速，避免风控
        except Exception as e:
            print(f"page {page}: 异常 {e}，等待重试")
            time.sleep(3)
    return all_tweets


def save(tweets: list):
    json.dump(tweets, open(OUT_JSON, "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    # CSV（用 csv 模块正确转义换行/逗号）
    import csv
    with open(OUT_CSV, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["date", "likes", "retweets", "views", "text", "url"])
        for t in tweets:
            w.writerow([t["date"], t["likes"], t["retweets"], t["views"],
                        (t["text"] or "").replace("\n", " "), t["url"]])
    print(f"\n已保存 {len(tweets)} 条 -> {OUT_JSON} / {OUT_CSV}")
    if tweets:
        print(f"时间范围: {tweets[-1]['date']}  ~  {tweets[0]['date']}")


def main():
    s = make_session()
    uid = get_user_id(s, SCREEN_NAME)
    tweets = fetch_timeline(s, uid)
    save(tweets)


if __name__ == "__main__":
    main()
