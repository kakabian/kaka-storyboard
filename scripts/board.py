"""Check and compile a straight-cut kaka storyboard. No network or third-party packages."""
import argparse
import html
import json
import re
from decimal import Decimal as D
from pathlib import Path
from itertools import groupby

PROTOCOL = ("_::~OUTPUT_START::~_", "_::~FIELD::~_", "_::~OUTPUT_END::~_")


def check(ok, error):
    if not ok:
        raise ValueError(error)


def clean(obj, key):
    s = obj[key]
    check(isinstance(s, str) and s.strip(), f"{key} 需要非空文本")
    return s


def number(value, label, zero=False):
    check(type(value) in {int, float, D}, f"{label} 需要数字")
    d = D(str(value))
    check(d.is_finite() and d <= 10000000 and (d >= 0 if zero else d > 0), f"{label} 数值不合适")
    return d


def sec(n):
    return format(D(str(n)).normalize(), "f")


def unique_pairs(items):
    result = {}
    for key, value in items:
        check(key not in result, f"JSON 键重复 {key}")
        result[key] = value
    return result


def unique(items, label):
    ids = [clean(i, "id") for i in items]
    check(len(set(ids)) == len(ids), f"{label} 编号重复")
    return ids


def check_source(source, lines, beats):
    # Deliberately restricted to scripts that reserve “…” for all speech.
    spoken = re.findall("“([^“”]*)”", source)
    check(len(spoken) == source.count("“") == source.count("”"), "原稿双引号未配对或嵌套")
    check(len(spoken) == len(lines), f"原稿有 {len(spoken)} 处引语，台词表有 {len(lines)} 条")
    for i, (s, line) in enumerate(zip(spoken, lines), 1):
        check(s == line["text"], f"原稿第 {i} 句与 {line['id']} 不同")
    cursor = 0
    for bid, phrase in beats.items():
        at = source.find(phrase, cursor)
        check(at >= 0, f"{bid} 事件原文未找到或顺序不符")
        cursor = at + len(phrase)


def append_audio(parts, cues, start, end, offset, first):
    """Place the cue at its opening beat, with one carry note on a cut."""
    for cue in cues:
        a, b = cue["start"], cue["end"]
        if start <= a < end:
            parts.append(f"{sec(offset+a)}–{sec(offset+b)}秒 {cue['phrase']}")
        elif first and a < start < b:
            parts.append(f"{cue['who']}原声延续至{sec(offset+b)}秒。")


def compile_board(plan, source=None, preview_only=False):
    title = clean(plan, "title")
    style = "" if preview_only else clean(plan, "style")
    lines, beats, segments = plan["lines"], plan["beats"], plan["segments"]
    voices, state = plan.get("voices", {}), dict(plan.get("state", {}))
    ids = unique(lines, "台词")
    check(segments and isinstance(segments, list), "缺少生成段")
    unique(segments, "段")
    unique([shot for seg in segments for shot in seg["shots"]], "全局镜号")
    check(isinstance(beats, dict) and all(clean(beats, k) for k in beats), "beats 需要原文片段表")
    by_id = {line["id"]: line for line in lines}
    for line in lines:
        for key in ("who", "kind", "text"):
            clean(line, key)
        if not preview_only:
            check(line["who"] in voices, f"{line['id']} 缺声线 {line['who']}")
            clean(voices, line["who"])
    if source is not None:
        check_source(source, lines, beats)
    total = D(0)
    rows, prompts, spoken, covered, report = [], [], [], [], []
    for seg in segments:
        sid = seg["id"]
        shots = seg["shots"]
        check(shots, f"{sid} 空段")
        length = number(shots[-1]["end"], sid)
        for field in ("limit", "platform_limit"):
            if field in plan:
                check(length <= number(plan[field], field), f"{sid} 超过 {field} 上限，当前 {length} 秒")
        if "fixed_segment" in plan:
            check(length == number(plan["fixed_segment"], "fixed_segment"), f"{sid} 不满足固定段长")
        cues, voice_map = [], {}
        for cue in seg.get("audio", []):
            ref = clean(cue, "line")
            check(ref in by_id, f"{sid} 未登记的台词 {ref}")
            line = by_id[ref]
            who = line["who"]
            if not preview_only:
                voice_map[who] = voices[who]
            start = number(cue["start"], ref, True)
            end = number(cue["end"], ref)
            check(start < end <= length, f"{sid} {ref} 发声窗越界或为空")
            if cues:
                check(start >= cues[-1]["start"], f"{sid} 音轨须按开口先后填写")
            for prev in cues:
                if prev["end"] > start:
                    check(cue.get("mix") is True and who != prev["who"], f"{sid} {ref} 发声相撞，核对说话者及原文抢话")
            text = clean(cue, "part") if "part" in cue else line["text"]
            spoken.append((ref, text))
            if "recorded" in cue:
                duration = number(cue["recorded"], ref)
                check(duration <= end - start, f"{ref} 录音超过声窗")
                stat = f"输入录音时长 {sec(duration)} 秒"
            else:
                pause = number(cue.get("pause", 0), ref, True)
                cps = number(cue.get("cps", plan.get("cps", 4)), ref)
                net = end - start - pause
                check(net > 0, f"{ref} 停顿占满声窗")
                if "units" in cue:
                    count = cue["units"]
                    check(type(count) is int and count > 0, f"{ref} units 需正整数")
                else:
                    check(not re.search(r"[^\u3400-\u9fff\W_]", text), f"{ref} 非纯汉语，需 units 或 recorded")
                    count = len(re.findall(r"[\u3400-\u9fff]", text))
                    check(count > 0, f"{ref} 请标实际读音单位 units")
                capacity = int(net * cps)
                check(count <= capacity, f"{sid} {ref} 发声超量，{count} 个单位，容量 {capacity}，净 {sec(net)} 秒")
                stat = f"{count}/{capacity} 个发音单位，净 {sec(net)} 秒 × {sec(cps)}"
            report.append(f"{sid} {ref} {who}（{line['kind']}）{sec(start)}–{sec(end)} 秒，{stat}")
            reading = "，" + cue["read"] if cue.get("read") else ""
            phrase = f"{who}（{line['kind']}{reading}）“{text}”"
            cues.append(dict(start=start, end=end, who=who, phrase=phrase))
        video = [] if preview_only else [style, clean(seg, "context")]
        if voice_map:
            video.append("【声线】" + "  ".join(f"{who}（{voice}）" for who, voice in voice_map.items()))
        start = D(0)
        for shot in shots:
            name = shot["id"]
            end = number(shot["end"], name)
            check(start < end, f"{name} 累计镜尾必须递增")
            for key, required in shot.get("need", {}).items():
                check(key in state and state[key] == required, f"{name} 状态不接，{key} 要求 {required}，前态 {state.get(key, '未登记')}")
            state.update(shot.get("set", {}))
            covered.extend(shot.get("beats", []))
            preview, execution = [clean(shot, "camera")], [shot["camera"]]
            if isinstance(shot["action"], list):
                beat_start = start
                for beat in shot["action"]:
                    beat_end = number(beat["end"], name)
                    check(beat_start < beat_end <= end, f"{name} 镜内节拍倒序或越界")
                    for parts, offset in ((execution, D(0)), (preview, total)):
                        parts.append(f"\n{sec(beat_start+offset)}–{sec(beat_end+offset)}秒 " + clean(beat, "text"))
                        append_audio(parts, cues, beat_start, beat_end, offset, beat_start == start)
                    beat_start = beat_end
                check(beat_start == end, f"{name} 镜内节拍未覆盖至镜尾")
            else:
                for parts in (preview, execution):
                    parts.append(clean(shot, "action"))
            if shot.get("sound"):
                for parts in (preview, execution):
                    parts.append(shot["sound"])
            if not isinstance(shot["action"], list):
                append_audio(execution, cues, start, end, D(0), True)
                append_audio(preview, cues, start, end, total, True)
            if shot.get("tail"):
                for parts in (preview, execution):
                    parts.append(shot["tail"])
            rows.append(dict(seg=sid, id=name, start=float(total+start), end=float(total+end), focus=" ".join(preview)))
            video.append(f"【镜{name}｜{sec(start)}–{sec(end)}秒】" + " ".join(execution))
            start = end
        if preview_only:
            total += length
            continue
        text = "\n".join(video)
        if "max_chars" in plan:
            check(len(text) <= number(plan["max_chars"], "max_chars"), f"{sid} 视频正文超字符，当前 {len(text)}")
        image = clean(seg, "image")
        check(not any(token in (image + text) for token in PROTOCOL), f"{sid} 正文含双字段保留符，请改用其他格式")
        prompts.append(dict(id=sid, image=image, video=text))
        report.append(f"{sid} 全局 {sec(total)}–{sec(total+length)} 秒，视频正文 {len(text)} 字符")
        total += length
    actual = [(k, "".join(v for _, v in group)) for k, group in groupby(spoken, key=lambda item: item[0])]
    check([k for k, _ in actual] == ids, "台词漏用、重复或顺序变化，请核对每个编号")
    for key, text in actual:
        check(text == by_id[key]["text"], f"{key} 分片还原不符，核对重字、漏字与标点")
    check(covered == list(beats), f"事件首次覆盖缺失、重复或错序，实际 {covered}，应为 {list(beats)}")
    if "total" in plan:
        check(total == number(plan["total"], "total"), f"总长应为 {plan['total']} 秒，当前 {total}")
    if "max_total" in plan:
        check(total <= number(plan["max_total"], "max_total"), f"超过整片上限，当前 {total}")
    result = dict(title=title, total=float(total), rows=rows, segments=prompts)
    result["markdown"] = overview(result)
    result["check"] = "\n".join([
        f"{title}｜{len(segments)} 段，{len(rows)} 镜，计划 {sec(total)} 秒",
        f"{len(ids)} 条原话，{len(beats)} 个已登记事件。",
        "已对原稿中文双引号内文本和登记事件摘录。" if source is not None else "未传原稿，仅核对内部登记表。",
        "结构校验仅覆盖已登记内容。声源、镜头语义和动作连续性须人工审阅。没有测量成片。", "", *report])
    return result


def overview(data):
    def cell(value):
        return html.escape(value, quote=False).replace("|", "&#124;").replace("\n", "<br>")
    md = [f"# {cell(data['title'])}", "",
          f"{len({row['seg'] for row in data['rows']})} 段 · {len(data['rows'])} 镜 · 预计 {sec(data['total'])} 秒",
          "", "| 分镜号 | 时间 | 镜长 | 画面重点 |", "| --- | --- | --- | --- |"]
    for r in data["rows"]:
        a, b = D(str(r["start"])), D(str(r["end"]))
        md.append(f"| {cell(r['seg'])}/{cell(r['id'])} | {sec(a)}–{sec(b)}秒 | {sec(b-a)}秒 | {cell(r['focus'])} |")
    return "\n".join(md) + "\n"


def export(data, folder):
    template = (Path(__file__).resolve().parent.parent / "assets" / "board.html").read_text(encoding="utf-8")
    check(template.count("{{DATA}}") == 1, "母版占位符异常")
    public = {k: v for k, v in data.items() if k != "check"}
    serialized = (json.dumps(public, ensure_ascii=False)
                  .replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026"))
    a, field, b = PROTOCOL
    pairs, full = [], []
    for item in data["segments"]:
        pairs.append("\n".join((a, item["image"], field, item["video"], b)))
        full.append(f"## 第 {item['id']} 段\n\n### 首帧\n\n{item['image']}\n\n### 视频\n\n{item['video'].replace(chr(10), chr(10)*2)}")
    contents = {
        "预览.html": template.replace("{{DATA}}", serialized),
        "时间总览.md": data["markdown"],
        "完整提示词.md": "# " + data["title"] + "\n\n" + "\n\n".join(full) + "\n",
        "双字段.txt": "\n\n".join(pairs) + "\n",
        "核对结果.txt": data["check"] + "\n",
    }
    if not data["segments"]:
        contents = {k: v for k, v in contents.items() if k in ("预览.html", "时间总览.md")}
    folder.mkdir(parents=True, exist_ok=True)
    for file in contents:
        check(not (folder / file).exists(), f"已存在 {file}，请换一个输出目录")
    for file, text in contents.items():
        with (folder / file).open("x", encoding="utf-8", newline="\n") as f:
            f.write(text)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--source", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--preview-only", action="store_true", help="只输出四列预览，不内嵌执行稿")
    args = parser.parse_args()
    try:
        plan = json.loads(args.plan.read_text(encoding="utf-8-sig"), parse_float=D, object_pairs_hook=unique_pairs)
        source = args.source.read_text(encoding="utf-8-sig") if args.source else None
        data = compile_board(plan, source, args.preview_only)
        if args.out:
            export(data, args.out)
        print(data["check"])
    except (ArithmeticError, KeyError, TypeError, ValueError, AttributeError, OSError) as err:
        parser.exit(1, f"校验或导出失败，{err}\n")


if __name__ == "__main__":
    main()
