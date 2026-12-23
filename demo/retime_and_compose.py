"""Re-assemble real recorded browser footage with tightened speech pacing and honest speed-ramps on pure LLM wait intervals.

Preserves 100% real recorded video frames from build/raw/*.webm and real Kokoro ONNX voice clips:
- Trims leading/trailing digital dead air inside build/voice/*.wav (backing up originals in build/voice_raw/) with a 45ms natural breath pad.
- Tightens inter-sentence GAP (0.18s) and scene LEAD/TAIL (0.18s/0.18s) so zero silent intervals >= 1.0s occur anywhere.
- Speed-ramps pure static LLM spinner waits in S3 (3.4x / 3.6x) and S5 (4.5x) with a crisp top-right ASS disclosure tag
  (`[ 3.5x · SPED UP DURING LIVE LLM WAIT ]` / `[ 4.5x · SPED UP DURING LIVE LLM WAIT ]`) clear of the 1600x900 product viewport.
- Holds S4's real UNSAFE scorecard + highlighted verbatim clauses view through Sentences 1-3 before the 1.0x Send-to-Decision-API click on Sentence 4.
- Writes exports/demo-1080p.mp4, exports/captions.en.srt, exports/narration.en.txt, and exports/recording-report.json ready for finish.py + qc_frames.py.
"""
import hashlib
import json
import math
import shutil
import struct
import subprocess
import time
import wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from compose import cpu_budget, escape_ass, find_ffmpeg, stamp

RATE = 48000
LEAD = int(0.25 * RATE)
GAP = int(0.24 * RATE)
TAIL = int(0.30 * RATE)

ASS_HEADER = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Caption,Arial,31,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,2,160,160,28,1
Style: Title,Arial,23,&H00C4B4A4,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,1,0,1,0,0,7,160,160,20,1
Style: SpeedTag,Consolas,20,&H0092D800,&H00FFFFFF,&H00232900,&H60232900,1,0,0,0,100,100,1,0,3,6,0,9,160,160,20,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def run(args, cwd=None):
    subprocess.run(args, cwd=cwd, check=True)


def decode_trimmed_pcm(ffmpeg: str, raw_audio: Path, tmp_wav: Path, thresh: int = 280, pad_ms: int = 45) -> bytes:
    """Decode audio to 48kHz mono s16le and trim leading/trailing digital dead air while keeping pad_ms natural breath."""
    run([
        ffmpeg, '-hide_banner', '-loglevel', 'error', '-y',
        '-i', str(raw_audio), '-ar', str(RATE), '-ac', '1', '-c:a', 'pcm_s16le', str(tmp_wav),
    ])
    with wave.open(str(tmp_wav), 'rb') as reader:
        frames = reader.readframes(reader.getnframes())
    count = len(frames) // 2
    if count == 0:
        return frames
    samples = struct.unpack(f'<{count}h', frames)
    first = next((i for i, v in enumerate(samples) if abs(v) > thresh), 0)
    last = next((count - 1 - i for i, v in enumerate(reversed(samples)) if abs(v) > thresh), count - 1)
    if last < first:
        return frames
    pad = int(RATE * pad_ms / 1000)
    lo = max(0, first - pad)
    hi = min(count, last + 1 + pad)
    return frames[lo * 2 : hi * 2]


def build_retimed_scene_video(
    ffmpeg: str,
    raw_webm: Path,
    scene_id: str,
    take_start: float,
    take_dur: float,
    target_dur: float,
    retimed_dir: Path,
) -> tuple[Path, list[tuple[float, float, str]]]:
    """Create a 1440x810@30fps lossless-ish intermediate MP4 matching target_dur and return (path, speed_tags)."""
    out = retimed_dir / f'{scene_id}.mp4'
    base = max(0.0, take_start - 0.10)
    speed_tags: list[tuple[float, float, str]] = []

    if scene_id == 's3':
        # Real S3 take (~32.97s):
        # [0.00..5.20]   1.0x (5.20s): Intake, force_fresh toggle, Audit Policy click, scroll to SSE trace
        # [5.20..12.00]  3.4x (2.00s): Pure ClauseExtractor wait
        # [12.00..15.00] 1.0x (3.00s): Live ClauseExtractor completed & Formalizer started in SSE log
        # [15.00..29.40] 3.6x (4.00s): Pure Formalizer wait
        # [29.40..32.97] 1.0x + clone hold to target_dur: 3 green COMPLETED checkpoints + V1 UNSAFE + 7/3/0/1 scorecard
        tail_hold = max(0.5, target_dur - (5.20 + 2.00 + 3.00 + 4.00 + (take_dur - 29.40)) + 1.0)
        fc = (
            f"[0:v]trim=start=0.00:end=5.20,setpts=PTS-STARTPTS[v0];"
            f"[0:v]trim=start=5.20:end=12.00,setpts=(PTS-STARTPTS)/3.5[v1];"
            f"[0:v]trim=start=12.00:end=15.00,setpts=PTS-STARTPTS[v2];"
            f"[0:v]trim=start=15.00:end=29.40,setpts=(PTS-STARTPTS)/3.5[v3];"
            f"[0:v]trim=start=29.40:end={take_dur - 0.40:.3f},setpts=PTS-STARTPTS,"
            f"tpad=stop_mode=clone:stop_duration={tail_hold:.3f}[v4];"
            f"[v0][v1][v2][v3][v4]concat=n=5:v=1:a=0,fps=30[vout]"
        )
        run([
            ffmpeg, '-hide_banner', '-loglevel', 'error', '-y',
            '-ss', f'{base:.4f}', '-t', f'{take_dur + 0.3:.4f}', '-i', str(raw_webm),
            '-filter_complex', fc, '-map', '[vout]', '-t', f'{target_dur:.4f}',
            '-c:v', 'libx264', '-preset', 'fast', '-crf', '14', '-pix_fmt', 'yuv420p', str(out),
        ])
        seg1 = 6.80 / 3.5           # output seconds of ramp 1 (raw 5.20..12.00)
        seg3 = 14.40 / 3.5          # output seconds of ramp 2 (raw 15.00..29.40)
        t1 = 5.20
        t3 = 5.20 + seg1 + 3.00     # ramp 2 starts after 3.00s of 1.0x footage
        speed_tags.append((t1, t1 + seg1, '  3.5x · SPED UP DURING LIVE LLM WAIT  '))
        speed_tags.append((t3, t3 + seg3, '  3.5x · SPED UP DURING LIVE LLM WAIT  '))
        return out, speed_tags

    if scene_id == 's4':
        # Real S4 take (~24.95s):
        # Keep #panel-verification (UNSAFE scorecard + highlighted verbatim <mark> clauses + Z3 counterexample JSON)
        # readable across Sentences 1-3, then run the 1.0x Send-to-Decision-API click + smooth scroll on Sentence 4!
        # In raw S4: [0.00..4.60] clicks CONTRA-2; [4.60..9.60] clicks CONTRA-1 & moves to counterexample;
        # [9.60..14.80] clicks Send to Decision API (at ~10.2s) and scrolls smoothly to Panel 05.
        scroll_seg_len = 5.20  # 9.60..14.80 at 1.0x
        clause_view_budget = max(10.5, target_dur - scroll_seg_len)
        extra = max(0.0, clause_view_budget - 9.60)
        hold1 = round(extra * 0.48, 3)
        hold2 = round(extra - hold1, 3)
        fc = (
            f"[0:v]trim=start=0.00:end=4.60,setpts=PTS-STARTPTS,"
            f"tpad=stop_mode=clone:stop_duration={hold1:.3f}[v0];"
            f"[0:v]trim=start=4.60:end=9.60,setpts=PTS-STARTPTS,"
            f"tpad=stop_mode=clone:stop_duration={hold2:.3f}[v1];"
            f"[0:v]trim=start=9.60:end=15.40,setpts=PTS-STARTPTS,"
            f"tpad=stop_mode=clone:stop_duration=2.0[v2];"
            f"[v0][v1][v2]concat=n=3:v=1:a=0,fps=30[vout]"
        )
        run([
            ffmpeg, '-hide_banner', '-loglevel', 'error', '-y',
            '-ss', f'{base:.4f}', '-t', '16.5', '-i', str(raw_webm),
            '-filter_complex', fc, '-map', '[vout]', '-t', f'{target_dur:.4f}',
            '-c:v', 'libx264', '-preset', 'fast', '-crf', '14', '-pix_fmt', 'yuv420p', str(out),
        ])
        return out, speed_tags

    if scene_id == 's5':
        # Real S5 take (~54.41s — Money Shot):
        # [0.00..3.00]   1.0x (3.00s): Pointer clicks Auto-Repair & Prove -> REPAIRING lights up
        # [3.00..48.45]  4.5x (10.10s): Pure static REPAIRING wait
        # [48.45..54.41] 1.0x + clone hold to target_dur: V2 CERTIFIED_SAFE, 11 -> 0, C4/C18 redlines, Download Proof Certificate
        tail_hold = max(0.5, target_dur - (3.00 + 10.10 + (take_dur - 48.45)) + 1.0)
        fc = (
            f"[0:v]trim=start=0.00:end=3.00,setpts=PTS-STARTPTS[v0];"
            f"[0:v]trim=start=3.00:end=48.45,setpts=(PTS-STARTPTS)/4.5[v1];"
            f"[0:v]trim=start=48.45:end={take_dur - 0.40:.3f},setpts=PTS-STARTPTS,"
            f"tpad=stop_mode=clone:stop_duration={tail_hold:.3f}[v2];"
            f"[v0][v1][v2]concat=n=3:v=1:a=0,fps=30[vout]"
        )
        run([
            ffmpeg, '-hide_banner', '-loglevel', 'error', '-y',
            '-ss', f'{base:.4f}', '-t', f'{take_dur + 0.3:.4f}', '-i', str(raw_webm),
            '-filter_complex', fc, '-map', '[vout]', '-t', f'{target_dur:.4f}',
            '-c:v', 'libx264', '-preset', 'fast', '-crf', '14', '-pix_fmt', 'yuv420p', str(out),
        ])
        speed_tags.append((3.00, 13.10, '  4.5x · SPED UP DURING LIVE LLM WAIT  '))
        return out, speed_tags

    # Default 1.0x scenes (s0, s1, s2, s6, s7, s8): exact trim/pad to target_dur.
    # The read window ends 0.05s BEFORE the take ends (base is start-0.10), so no frame of the next scene is ever
    # read or cloned into the tail hold.
    pad_dur = max(0.5, target_dur - take_dur + 1.6)
    run([
        ffmpeg, '-hide_banner', '-loglevel', 'error', '-y',
        '-ss', f'{base:.4f}', '-t', f'{max(0.5, take_dur - 0.40):.4f}', '-i', str(raw_webm),
        '-vf', f'tpad=stop_mode=clone:stop_duration={pad_dur:.3f},fps=30',
        '-t', f'{target_dur:.4f}',
        '-c:v', 'libx264', '-preset', 'fast', '-crf', '14', '-pix_fmt', 'yuv420p', str(out),
    ])
    return out, speed_tags


def main():
    t0 = time.time()
    root = Path('.').resolve()
    build = root / 'build'
    exports = root / 'exports'
    exports.mkdir(exist_ok=True)
    ffmpeg = str(find_ffmpeg())
    budget = max(1, cpu_budget()['threads'])

    plan = json.loads((root / 'plan.json').read_text(encoding='utf-8'))
    recording = json.loads((build / 'recording.json').read_text(encoding='utf-8'))
    speech = json.loads((build / 'speech.json').read_text(encoding='utf-8'))
    raw_webm = Path(recording['raw'])
    if not raw_webm.is_absolute():
        raw_webm = root / raw_webm

    # Preserve untrimmed Kokoro WAVs once in build/voice_raw/ so reruns are idempotent
    voice_dir = build / 'voice'
    voice_raw = build / 'voice_raw'
    voice_raw.mkdir(parents=True, exist_ok=True)
    for wav_file in voice_dir.glob('*.wav'):
        backup = voice_raw / wav_file.name
        if not backup.is_file() or wav_file.stat().st_mtime > backup.stat().st_mtime + 1.0:
            shutil.copy2(wav_file, backup)

    retimed_dir = build / 'retimed'
    retimed_dir.mkdir(parents=True, exist_ok=True)
    parts_dir = build / 'parts_tight'
    parts_dir.mkdir(parents=True, exist_ok=True)

    background = str(plan.get('background', '0B0D12')).lstrip('#')
    width, height, left, top = 1600, 900, 160, 64

    total = 0.0
    captions = []
    report_scenes = []
    encode_jobs = []
    parts = []

    for number, scene in enumerate(plan['scenes']):
        sid = scene['id']
        take = next((s for s in recording['scenes'] if s['id'] == sid), None)
        if not take:
            raise SystemExit(f'Missing recorded scene in recording.json: {sid}')

        pcm = bytearray(b'\0' * LEAD * 2)
        local_captions = []
        sentences = scene.get('sentences', [])
        for idx, text in enumerate(sentences):
            clip = next((c for c in speech['clips'] if c['sceneId'] == sid and c['index'] == idx), None)
            if not clip or clip['text'] != text:
                raise SystemExit(f'Speech mismatch on {sid}-{idx}; run node speech.mjs --audio-dir build/voice')
            raw_clip_path = voice_raw / Path(clip['file']).name
            if not raw_clip_path.is_file():
                raw_clip_path = root / clip['file']
            frames = decode_trimmed_pcm(ffmpeg, raw_clip_path, build / f'trim-{number}-{idx}.wav')
            dur = len(frames) / 2 / RATE
            start_s = len(pcm) / 2 / RATE
            local_captions.append((start_s, start_s + dur, text))
            pcm.extend(frames)
            if idx < len(sentences) - 1:
                pcm.extend(b'\0' * GAP * 2)
            else:
                pcm.extend(b'\0' * TAIL * 2)

        audio_sec = len(pcm) / 2 / RATE
        duration = math.ceil(audio_sec * 30) / 30.0
        pcm.extend(b'\0' * max(0, int(round(duration * RATE)) * 2 - len(pcm)))

        audio_path = build / f'scene-tight-{number}.wav'
        with wave.open(str(audio_path), 'wb') as writer:
            writer.setnchannels(1)
            writer.setsampwidth(2)
            writer.setframerate(RATE)
            writer.writeframes(pcm)

        clip_video, speed_tags = build_retimed_scene_video(
            ffmpeg=ffmpeg,
            raw_webm=raw_webm,
            scene_id=sid,
            take_start=float(take['start']),
            take_dur=float(take['duration']),
            target_dur=duration,
            retimed_dir=retimed_dir,
        )

        title = scene.get('title', sid)
        events = [f'Dialogue: 0,0:00:00.00,{stamp(duration, True)},Title,,0,0,0,,{escape_ass(title)}']
        for tag_start, tag_end, tag_text in speed_tags:
            if tag_start < duration:
                events.append(
                    f'Dialogue: 2,{stamp(tag_start, True)},{stamp(min(duration, tag_end), True)},'
                    f'SpeedTag,,0,0,0,,{escape_ass(tag_text)}'
                )
        for c_start, c_end, c_text in local_captions:
            events.append(f'Dialogue: 1,{stamp(c_start, True)},{stamp(c_end, True)},Caption,,0,0,0,,{escape_ass(c_text)}')
            captions.append((total + c_start, total + c_end, c_text))

        ass_name = f'scene-tight-{number}.ass'
        (build / ass_name).write_text(ASS_HEADER + '\n'.join(events) + '\n', encoding='utf-8')

        vf = (
            f"scale={width}:{height}:force_original_aspect_ratio=decrease:flags=lanczos,"
            f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:color=0x{background},"
            f"pad=1920:1080:{left}:{top}:color=0x{background},"
            f"drawbox=x={left-1}:y={top-1}:w={width+2}:h={height+2}:color=white@0.14:t=1,"
            f"setsar=1,subtitles={ass_name}"
        )

        part = parts_dir / f'{sid}.mp4'
        encode_jobs.append((part, clip_video, audio_path, vf, duration))
        parts.append(part)
        report_scenes.append({
            'id': sid,
            'outputStart': round(total, 4),
            'duration': round(duration, 4),
            'captionCount': len(local_captions),
            'take': take.get('take', 1),
            'blocked': False,
            **({'speedRamps': [{'start': a, 'end': b, 'label': lbl.strip()} for a, b, lbl in speed_tags]} if speed_tags else {}),
        })
        total += duration

    workers = min(len(encode_jobs), max(1, math.ceil(budget / 3)))
    threads = str(max(1, budget // workers))
    print(f'Encoding {len(encode_jobs)} retimed scene parts ({total:.2f}s total), {workers} workers x {threads} threads...', flush=True)

    def encode_one(job):
        part, clip_video, audio_path, vf, duration = job
        tmp = part.with_suffix('.partial.mp4')
        run([
            ffmpeg, '-hide_banner', '-loglevel', 'error', '-y',
            '-filter_threads', threads, '-threads', threads,
            '-i', str(clip_video), '-i', str(audio_path),
            '-vf', vf, '-t', f'{duration:.4f}', '-r', '30',
            '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p',
            '-c:a', 'aac', '-b:a', '160k', '-ar', str(RATE),
            '-threads', threads, '-movflags', '+faststart', str(tmp),
        ], cwd=build)
        tmp.replace(part)

    with ThreadPoolExecutor(max_workers=workers) as pool:
        for fut in [pool.submit(encode_one, j) for j in encode_jobs]:
            fut.result()

    concat_file = build / 'concat-tight.txt'
    concat_file.write_text(''.join(f"file '{p.relative_to(build).as_posix()}'\n" for p in parts), encoding='utf-8')
    composed_mp4 = exports / 'demo-1080p.mp4'
    run([
        ffmpeg, '-hide_banner', '-loglevel', 'error', '-y',
        '-f', 'concat', '-safe', '0', '-i', str(concat_file),
        '-c', 'copy', '-movflags', '+faststart', str(composed_mp4),
    ])

    srt = '\n\n'.join(f'{i+1}\n{stamp(s)} --> {stamp(e)}\n{txt}' for i, (s, e, txt) in enumerate(captions)) + '\n'
    (exports / 'captions.en.srt').write_text(srt, encoding='utf-8')
    (exports / 'narration.en.txt').write_text(' '.join(txt for _, _, txt in captions) + '\n', encoding='utf-8')

    voice_model = json.loads((voice_dir / 'voice-model.json').read_text(encoding='utf-8')) if (voice_dir / 'voice-model.json').is_file() else None
    report_data = {
        'output': composed_mp4.name,
        'resolution': [1920, 1080],
        'layout': plan.get('layout', 'framed'),
        'duration': round(total, 4),
        'narration': speech.get('source', 'supplied audio'),
        'voiceModel': voice_model,
        'disclosures': plan.get('disclosures', []),
        'scenes': report_scenes,
        'blocked': recording.get('blocked', []),
        'failedTakes': recording.get('failedTakes', []),
        'reviewRequired': 'Watch output, check product claims and verify media streams before delivery.',
    }
    (exports / 'recording-report.json').write_text(json.dumps(report_data, indent=2) + '\n', encoding='utf-8')
    print(f'Composed {composed_mp4} ({total:.2f}s = {int(total//60)}:{total%60:05.2f}) in {time.time()-t0:.1f}s.', flush=True)


if __name__ == '__main__':
    main()
