# Packaging and retention — video-podcast-maker-lite

Loaded from SKILL.md Step 1 (angle and hook), Step 7 (title and cover) and
After publishing. A well-made video still gets few views if nobody clicks it
or everybody leaves in the first 30 seconds. These rules target those two
points. No rule here guarantees views; the review loop at the end is how a
channel finds out which ones work for its audience.

## Evidence this is based on (2026-12-06)

- **Search sample**: 200 YouTube results for nine searches matching this
  pipeline's topics (model releases, Claude Code, DeepSeek, quantization,
  local deployment; English and Chinese). The top videos fell into three
  groups:
  1. **Fast take with a point of view**: Fireship "DeepSeek is back... and
     Silicon Valley is terrified" (5 min, 1.25M), Two Minute Papers (5–7 min,
     300k+). Short, but each is built around one claim, not a spec list.
  2. **Mechanism explainer**: Welch Labs "How DeepSeek Rewrote the
     Transformer [MLA]" (18 min, 1.0M), bycloud "1-Bit LLM" (14 min, 400k).
     They explain why the thing works, with drawn diagrams.
  3. **Hands-on or tutorial**: 零度解说 "Qwen3.6…6G 显存都能跑！附部署教程"
     (11 min, 330k), 林亦LYi "本地 AI 拉完了，除非..." (10 min, 316k),
     马克的技术工作坊 "Claude Code 从 0 到 1 全攻略" (44 min, 410k). The
     viewer gets something they can do or a result someone measured.
- **Opening transcripts** (first 60 s of 9 of those videos). None opens with
  a channel greeting before its hook; the one that greets (零度解说) is
  into the claim within two seconds and shows a side-by-side demo before
  30 s. The openings use five moves, often two at once:
  - *Puzzle*: bycloud starts "随堂测验：有什么东西你可以看到、复制，甚至拥有，但却不能使用？"
    and answers it with the $400k hardware bill.
  - *Show it now*: Two Minute Papers shows the result in the first
    sentence ("瞧瞧，速度非常快"); 零度解说 says "大家可以先直接看一下效果".
  - *Open loop*: Two Minute Papers, at 0:15: "但这里有个陷阱，最后我会给你看。"
  - *Bold claim or paradox*: 硅谷101 "2026 年将会是世界模型全面爆发的一年"
    then "看起来无所不能……但仍然缺乏理解世界的能力".
  - *Promise and map*: 马克 "这个视频分为以下 4 个部分……只要你看完，我保证你能彻底吃透";
    AI with Alex "我将讨论论文中的三个主要要点".
- **Chapters**: the long videos label chapters as questions or claims
  (硅谷101: "LLM遇到瓶颈了吗？Yann LeCun直言'路线错了'"), not topics.
- **Speech rate**: the three Chinese-language videos run 251, 283 and 305
  Chinese characters per minute; this pipeline's 121 videos run a median of
  214 (Azure at +5%).
- **Covers**: the top covers each have one large subject (a face, a logo, a
  product), 2–6 giant words, and a dark or saturated background
  ("broken.", "RETURNS", "1 BIT LLM", "本地AI 没用？", "Qwen3.6 最强越狱模型").
  The pipeline's last 12 covers all share one template: pale pastel
  background, centered title, three or four lines of small detail and a
  date strip. At feed size they read as the same video, and they fade on
  a white feed background.
- **Titles and length**: this pipeline's videos ran a median 242 s, with
  titles that list specs ("2.4 万亿参数、4 项第一，价格还降了 25%"); the
  release-recap format matches none of the three groups above.
- **Platform guidance**: YouTube's retention report defines the intro metric
  as the share still watching at 30 s, and says a low value means the
  opening did not match what the title and thumbnail promised
  (support.google.com/youtube/answer/9314415). Its thumbnail guidance judges
  a cover by CTR on Home and Suggested in the first 24 hours
  (support.google.com/youtube/answer/12340300). No official Bilibili
  guidance turned up, and third-party claims about its recommendation
  weights conflict; its creator dashboard (播放、完播率、互动) is the
  reliable source.

## 1. Pick an angle before writing (Step 1)

Write one line at the top of `podcast.txt` as a comment:

```text
# angle: <who this is for> · <the one claim or result> · <type: take | mechanism | hands-on>
```

- A release alone is not an angle. "Qwen4-Max is out" is news every channel
  has within hours. An angle is a claim ("cheaper and more accurate, but only
  on agent tasks"), a mechanism ("how 3 values per weight keep 98% of the
  score"), or a result you produced ("ran it on a 24 GB Mac: 143 token/s").
- Prefer **hands-on** when the thing can be run locally or tried: one real
  measurement, demo or screenshot the viewer cannot get from the press
  release. Prefer **mechanism** when the idea is new. Use **take** only when
  the claim is strong enough to state in the first sentence.
- If none of the three fits, tell the user before writing: the topic may not
  be worth a video.

## 2. The first 15 seconds (hero section)

- **Sentence 1 is the hook**, built from one or two of the five moves above
  (puzzle, show it now, open loop, bold claim or paradox, promise and map),
  with its number. Examples:
  - Puzzle: "一个 27B 的模型，怎么塞进 5.9GB 还几乎不掉分？"
  - Show it now: "同样一行配置，在这个模型上快 2.87 倍，换个模型反而慢一半。"
  - Open loop (put it in the hero, pay it off in the last content section):
    "不过它有一个代价，官方没写在发布页上，最后讲。"
- **Then the promise**: what the viewer will know by the end, in one sentence.
- Greetings, channel name and "本期节目" go after the hook, or are dropped.
  If the project's `AGENTS.md` fixes a hero template that starts with a
  greeting, the project wins; point out the conflict to the user once rather
  than changing the template yourself.
- If the video has a demo or a visual result, show it inside the first
  30 s, even if it is explained later.
- The hook must be paid off in the video, and the cover and title must
  promise the same thing; a mismatch shows up as a low 30 s retention.

## 3. Keep them past the first minute (all sections)

- Open each content section with the question it answers, not a label
  ("为什么换个模型反而变慢？" rather than "接下来看第二个结果"). Use the
  same question as the section's chapter title in `publish_info.md`.
- Put the strongest number or demo in the first third, not the outro.
- Cut anything the viewer could read off a spec sheet faster than you can
  say it. A table of eight benchmarks becomes the two that support the angle.
- Length follows the angle: a take can be 3–5 min; a mechanism or hands-on
  video earns 8–15 min if every section answers a question.
- Pace: measure Chinese characters per minute after TTS
  (`len(CJK chars) / (total_duration / 60)`). The reference channels speak
  250–300; below about 230, raise the TTS rate (in this skill's `tts.py`,
  `--rate`, or the project's own setting) or cut words, and listen to the
  hero before deciding: a synthetic voice gets harder to follow past about
  +20%.

## 4. Title (Step 7)

Write three candidates of different types and let the user pick:

1. **Result or surprise**: "不换模型白拿 2.87 倍，换个模型反而慢一半"
2. **Question or tension**: "27B 模型塞进 5.9GB，代价是什么？"
3. **Practical**: "Gemma 4 本地实测：16G 显存能跑多快"

Rules: product name in the first half; at most one number; no list of more
than two specs; no "重磅", "一文看懂", "全面解析" unless the video really is
the full guide; the title must match the hook sentence.

## 5. Cover (Step 7)

- **One subject, large**: a logo, product image, chip, the key diagram, or
  a generated illustration, filling a third or more of the frame.
- **At most 8 Chinese characters** (or 4 English words) of giant text, in
  one or two lines. No tables, spec cards, date strips, footers or small
  print: nothing that cannot be read at 320 px wide.
- **Contrast against the feed**: either a dark or saturated background
  with a bright subject, or (the channel this skill was built for chose
  this, 2026-12-06) a light background whose logo and text carry saturated
  brand color. What fails is pale on pale: pastel text and small details on
  a pastel background disappear on a white feed.
- **Emotion or tension**: a question mark, a strike-through, a red/green
  contrast, a before→after arrow. "没用？" and "broken." outperform a list
  of facts.
- **Vary the layout**: do not reuse one template for every video. The cover
  text adds to the title instead of repeating it.
- Check it: downscale the 16x9 cover to 320 px wide and put it next to the
  previous three covers. If the text cannot be read or it looks like the
  others, redo it.

```bash
ffmpeg -y -i videos/{name}/thumbnail_remotion_16x9.png -vf scale=320:-1 /tmp/cover_small.png
```

## 6. After publishing: the review loop

Record numbers in `publish_info.md` under `## 数据复盘` at 48 hours and at
7 days, from the platform dashboard (the agent cannot read it; ask the user
to paste them):

| When | Views | CTR / 点击率 | Avg view duration | Retention at 30 s | Likes / coins / favs |
|---|---|---|---|---|---|

Every 5 videos, compare the rows: which angle type, hook move, title type
and cover style sat above the channel median. Fold what held up into the
project's `AGENTS.md` and drop what did not. A rule that never beat the
median is a guess, including the ones in this file.
