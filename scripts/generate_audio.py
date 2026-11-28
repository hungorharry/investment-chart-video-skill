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
    chords = [
        [110.0, 164.81, 220.0, 261.63],
        [87.31, 130.81, 174.61, 220.0],
        [130.81, 196.00, 261.63, 329.63],
        [98.00, 146.83, 196.00, 246.94],
    ]

    for i in range(n_samples):
        t = i / SR
        beat_pos = (t * 2.0) % 1.0
        bar_idx = int(t / 2.0) % 4
        chord = chords[bar_idx]

        kick_env = math.exp(-beat_pos * 12.0)
        kick_freq = 48.0 + 75.0 * math.exp(-beat_pos * 28.0)
        kick = 0.36 * kick_env * math.sin(2 * math.pi * kick_freq * t)

        arp_idx = int(t * 8.0) % 4
        arp_pos = (t * 8.0) % 1.0
        arp_env = math.exp(-arp_pos * 5.0)
        arp = 0.14 * arp_env * math.sin(2 * math.pi * chord[arp_idx] * 2.0 * t)

        bass = 0.18 * math.sin(2 * math.pi * chord[0] * t)
        tick_pos = (t * 4.0) % 1.0
        tick_env = math.exp(-tick_pos * 45.0)
        tick = 0.06 * tick_env * math.sin(2 * math.pi * 1800.0 * t)

        fade = min(1.0, t / 0.4) * min(1.0, (duration - t) / 0.8)
        bgm[i] = fade * (kick + arp + bass + tick)

    write_wav(os.path.join(out_dir, "bgm.wav"), bgm)
    to_mp3(os.path.join(out_dir, "bgm.wav"), os.path.join(out_dir, "bgm.mp3"))

    pop_samples = []
    for i in range(int(SR * 0.35)):
        t = i / SR
        env = math.exp(-t * 14.0)
        freq = 660.0 + 440.0 * min(1.0, t / 0.08)
        pop_samples.append(0.55 * env * (math.sin(2 * math.pi * freq * t) + 0.3 * math.sin(2 * math.pi * freq * 1.5 * t)))
    write_wav(os.path.join(out_dir, "sfx_pop.wav"), pop_samples)
    to_mp3(os.path.join(out_dir, "sfx_pop.wav"), os.path.join(out_dir, "sfx_pop.mp3"))

    crash_samples = []
    for i in range(int(SR * 0.55)):
        t = i / SR
        env = math.exp(-t * 7.5)
        freq = 110.0 * math.exp(-t * 4.5) + 38.0
        crash_samples.append(0.72 * env * math.tanh(1.8 * math.sin(2 * math.pi * freq * t)))
    write_wav(os.path.join(out_dir, "sfx_crash.wav"), crash_samples)
    to_mp3(os.path.join(out_dir, "sfx_crash.wav"), os.path.join(out_dir, "sfx_crash.mp3"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=30.0)
    parser.add_argument("--out-dir", default="assets")
    args = parser.parse_args()
    generate_all(args.duration, args.out_dir)
