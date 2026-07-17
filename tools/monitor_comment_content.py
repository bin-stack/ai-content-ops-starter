import argparse
import json
import re
from pathlib import Path


BUY_WORDS = ("多少钱", "价格", "问价", "怎么买", "购买", "下单", "上链接", "链接", "私信", "主页", "报价")
CUSTOM_WORDS = ("做一个", "做个", "定制", "设计", "按照", "喜欢的样子", "能做", "方案", "需求")
POSITIVE_WORDS = ("好看", "质感", "喜欢", "支持", "卖爆", "上头", "不错", "漂亮", "高级")
RISK_WORDS = ("法规", "不允许", "违法", "侵权", "交警", "安全吗", "会不会", "偷")

NOISE_LINES = {
    "分享", "回复", "举报", "全部评论", "留下你的精彩评论吧", "大家都在搜：",
    "展开", "收起", "作者", "已关注", "播放中",
}
NOISE_CONTAINS = (
    "用户服务协议", "隐私政策", "账号找回", "联系我们", "营业执照", "下载抖音",
    "违法和不良信息举报", "feedback@douyin.com", "京ICP备", "京公网安备",
    "推荐视频", "相关推荐", "广告投放", "下载客户端",
)


def load_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")


def clean_line(line: str) -> str:
    line = line.strip()
    line = re.sub(r"\s+", " ", line)
    return line


def extract_comments(text: str) -> list[str]:
    marker = "全部评论"
    if marker not in text:
        return []
    text = text.split(marker, 1)[1]
    end_markers = ("暂时没有更多评论", "广告投放", "用户服务协议", "热门：")
    for marker in end_markers:
        if marker in text:
            text = text.split(marker, 1)[0]

    comments: list[str] = []
    last = ""
    for raw in text.splitlines():
        line = clean_line(raw)
        if not line or line == "..." or line in NOISE_LINES:
            continue
        if any(noise in line for noise in NOISE_CONTAINS):
            continue
        if re.fullmatch(r"\d+", line):
            continue
        if re.search(r"\d+\s*(秒|分钟|小时|天|周|月)前", line):
            continue
        if "·" in line and len(line) <= 12:
            continue
        if len(line) < 2:
            continue
        if line == last:
            continue
        comments.append(line)
        last = line
    return comments[:80]


def count_matches(comments: list[str], words: tuple[str, ...]) -> tuple[int, list[str]]:
    hits = []
    for comment in comments:
        if any(word.lower() in comment.lower() for word in words):
            hits.append(comment)
    return len(hits), hits[:8]


def entity_hits(comments: list[str], entities: tuple[str, ...]) -> dict[str, int]:
    result: dict[str, int] = {}
    for comment in comments:
        for entity in entities:
            if entity.lower() in comment.lower():
                result[entity] = result.get(entity, 0) + 1
    return dict(sorted(result.items(), key=lambda item: item[1], reverse=True))


def load_signal_config(path: Path | None) -> tuple[tuple[str, ...], tuple[str, ...]]:
    if path is None:
        return CUSTOM_WORDS, ()
    data = json.loads(load_text(path))
    custom_words = tuple(str(item) for item in data.get("custom_words", CUSTOM_WORDS) if str(item).strip())
    entities = tuple(str(item) for item in data.get("entities", ()) if str(item).strip())
    return custom_words, entities


def summarize_video(
    video_dir: Path,
    custom_words: tuple[str, ...] = CUSTOM_WORDS,
    entities: tuple[str, ...] = (),
) -> dict:
    page_text = video_dir / "page_text.txt"
    video_data = video_dir / "video_data.json"
    text = load_text(page_text) if page_text.exists() else ""
    comments = extract_comments(text)

    title = ""
    url = ""
    if video_data.exists():
        try:
            data = json.loads(load_text(video_data))
            title = data.get("page_title", "")
            url = data.get("url", "")
        except json.JSONDecodeError:
            pass

    buy_count, buy_examples = count_matches(comments, BUY_WORDS)
    custom_count, custom_examples = count_matches(comments, custom_words)
    positive_count, positive_examples = count_matches(comments, POSITIVE_WORDS)
    risk_count, risk_examples = count_matches(comments, RISK_WORDS)
    mentions = entity_hits(comments, entities)

    score = buy_count * 3 + custom_count * 2 + sum(mentions.values()) * 2 + positive_count - risk_count
    if score >= 12:
        verdict = "强内容信号：适合追更同类题材，并优先承接咨询/成交"
    elif score >= 6:
        verdict = "中等内容信号：有互动线索，适合优化标题和评论区引导"
    elif comments:
        verdict = "弱内容信号：评论有反馈但商业/选题信号不足"
    else:
        verdict = "暂无评论信号：先观察播放和完播"

    return {
        "video_id": video_dir.name,
        "url": url,
        "title": title,
        "comment_count_visible": len(comments),
        "comment_signal_score": score,
        "verdict": verdict,
        "signals": {
            "purchase_intent": {"count": buy_count, "examples": buy_examples},
            "customization_request": {"count": custom_count, "examples": custom_examples},
            "positive_feedback": {"count": positive_count, "examples": positive_examples},
            "risk_or_objection": {"count": risk_count, "examples": risk_examples},
            "entity_mentions": mentions,
        },
        "top_comments": comments[:12],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze visible Douyin comment content for content-planning signals.")
    parser.add_argument("videos_dir", type=Path, help="Directory containing per-video evidence folders.")
    parser.add_argument("--out", type=Path, default=None, help="Output JSON path.")
    parser.add_argument("--signal-config", type=Path, default=None, help="Optional project JSON with custom_words and entities.")
    args = parser.parse_args()

    custom_words, entities = load_signal_config(args.signal_config)
    results = []
    for video_dir in sorted(args.videos_dir.iterdir()):
        if video_dir.is_dir() and (video_dir / "page_text.txt").exists():
            results.append(summarize_video(video_dir, custom_words=custom_words, entities=entities))

    output = {
        "source_dir": str(args.videos_dir),
        "videos": sorted(results, key=lambda item: item["comment_signal_score"], reverse=True),
    }
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
