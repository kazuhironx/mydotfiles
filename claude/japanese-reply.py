#!/usr/bin/env python3
"""Claude Code hook that keeps replies in Japanese.

  japanese-reply.py remind  -- UserPromptSubmit: add a reminder to the context
  japanese-reply.py stop    -- Stop: block an English reply and ask for a rewrite

Based on https://dev.classmethod.jp/articles/claude-code-hooks-prevent-english-reply/
"""
import json
import os
import re
import sys

# Short English snippets (command names, one-line status) are fine; only prose
# long enough to be a real reply is judged.
MIN_LATIN = int(os.environ.get("JAPANESE_REPLY_MIN_LATIN", "60"))
MAX_JA_RATIO = float(os.environ.get("JAPANESE_REPLY_MAX_JA_RATIO", "0.25"))

FENCE = re.compile(r"```.*?(```|\Z)", re.S)
INLINE_CODE = re.compile(r"`[^`\n]*`")
URL = re.compile(r"https?://\S+")
PATH = re.compile(r"(?<!\w)[~.]?/?[\w.-]+(?:/[\w.@:-]+)+")
JA = re.compile(r"[぀-ヿ㐀-鿿ｦ-ﾟ]")
LATIN = re.compile(r"[A-Za-z]")


def english_paragraph(text):
    text = FENCE.sub(" ", text)
    text = "\n".join(l for l in text.splitlines() if not l.lstrip().startswith(">"))
    text = INLINE_CODE.sub(" ", text)
    text = URL.sub(" ", text)
    text = PATH.sub(" ", text)
    # Judge each paragraph alone so a Japanese lead line cannot hide English below it.
    for para in re.split(r"\n\s*\n", text):
        latin = len(LATIN.findall(para))
        ja = len(JA.findall(para))
        if latin >= MIN_LATIN and ja / (ja + latin) < MAX_JA_RATIO:
            return para.strip()
    return None


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if os.environ.get("JAPANESE_REPLY_DISABLE") == "1":
        return
    if mode == "remind":
        print("返答は日本語で書く(コード・コマンド・識別子・英語のコミットメッセージは除く)。")
        return
    if mode != "stop":
        return
    data = json.load(sys.stdin)
    # The rewrite turn itself ends with Stop again; never block twice in a row.
    if data.get("stop_hook_active"):
        return
    hit = english_paragraph(data.get("last_assistant_message") or "")
    if hit:
        print(json.dumps({
            "decision": "block",
            "reason": "直前の返答が英語でした。同じ内容を日本語で書き直してください。"
                      "コード・コマンド・識別子はそのままでかまいません。"
                      f"英語と判定した段落の冒頭: {hit[:80]!r}",
        }, ensure_ascii=False))


if __name__ == "__main__":
    main()
