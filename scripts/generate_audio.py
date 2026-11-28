import argparse
import math
import os
import struct
import subprocess
import wave

SR = 44100


def write_wav(path: str, samples: list[float]):
    with wave.open(path, "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        frames = bytearray()
        for s in samples:
            clamped = max(-0.98, min(0.98, s))
            frames.extend(struct.pack("<h", int(clamped * 32767)))
        wf.writeframes(bytes(frames))


def to_mp3(wav_path: str, mp3_path: str):
    subprocess.run(
        ["ffmpeg", "-y", "-i", wav_path, "-b:a", "192k", mp3_path],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    os.remove(wav_path)


def generate_all(duration: float, out_dir: str):
    os.makedirs(out_dir, exist_ok=True)
    n_samples = int(SR * duration)
    bgm = [0.0] * n_samples
    # Warm documentary chord progression (Am7 - Fmaj7 - Cmaj7 - G6) in low-mid register
    chords = [
        [110.00, 164.81, 196.00, 261.63],
        [87.31,  130.81, 174.61, 220.00],
        [130.81, 196.00, 246.94, 329.63],
        [98.00,  146.83, 196.00, 246.94],
    ]

    for i in range(n_samples):
        t = i / SR
        bar_len = 2.5
        bar_idx = int(t / bar_len) % 4
        bar_pos = (t % bar_len) / bar_len
        chord = chords[bar_idx]

        # Smooth warm pad envelope (no sharp ticks or high "piw piw" arps)
        pad_env = 0.75 + 0.25 * math.sin(math.pi * bar_pos)
        pad = 0.0
        for idx, freq in enumerate(chord):
            weight = 0.14 if idx == 0 else 0.075
            pad += weight * math.sin(2 * math.pi * freq * t)

        # Snappy warm pulse (115 BPM, deep sub-bass without high "piw piw" notes)
        beat_pos = (t * (115.0 / 60.0)) % 1.0
        pulse_env = math.exp(-beat_pos * 8.5)
        pulse = 0.28 * pulse_env * math.sin(2 * math.pi * 60.0 * t)

        fade = min(1.0, t / 0.6) * min(1.0, (duration - t) / 1.0)
        bgm[i] = fade * (pad * pad_env + pulse)

    write_wav(os.path.join(out_dir, "bgm.wav"), bgm)
    to_mp3(os.path.join(out_dir, "bgm.wav"), os.path.join(out_dir, "bgm.mp3"))

    # Soft warm marimba tap (no high-pitched chirp)
    pop_samples = []
    for i in range(int(SR * 0.30)):
        t = i / SR
        env = math.exp(-t * 16.0)
        s = 0.42 * env * (math.sin(2 * math.pi * 392.0 * t) + 0.25 * math.sin(2 * math.pi * 588.0 * t))
        pop_samples.append(s)
    write_wav(os.path.join(out_dir, "sfx_pop.wav"), pop_samples)
    to_mp3(os.path.join(out_dir, "sfx_pop.wav"), os.path.join(out_dir, "sfx_pop.mp3"))

    # Deep low impact thud
    crash_samples = []
    for i in range(int(SR * 0.50)):
        t = i / SR
        env = math.exp(-t * 8.0)
        freq = 95.0 * math.exp(-t * 4.0) + 36.0
        crash_samples.append(0.65 * env * math.tanh(1.6 * math.sin(2 * math.pi * freq * t)))
    write_wav(os.path.join(out_dir, "sfx_crash.wav"), crash_samples)
    to_mp3(os.path.join(out_dir, "sfx_crash.wav"), os.path.join(out_dir, "sfx_crash.mp3"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=30.0)
    parser.add_argument("--out-dir", default="assets")
    args = parser.parse_args()
    generate_all(args.duration, args.out_dir)
