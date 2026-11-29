"""[In Progress] Offline block processing for the pedal's gain placeholder."""

import argparse
import math
import time
import wave
from collections.abc import Callable
from pathlib import Path


DEFAULT_SAMPLE_RATE = 48_000
BLOCK_SIZES = (64, 128)
OUTPUT_SAMPLE_WIDTH = 3
BlockEffect = Callable[[list[float]], list[float]]


def read_mono_wav(path: Path) -> tuple[int, list[float]]:
    """Read mono integer PCM samples normalized to [-1, 1)."""
    with wave.open(str(path), "rb") as source:
        if source.getnchannels() != 1:
            raise ValueError("Input WAV must be mono.")
        sample_rate = source.getframerate()
        width = source.getsampwidth()
        frame_count = source.getnframes()
        data = source.readframes(frame_count)

    if not data or len(data) != frame_count * width:
        raise ValueError("Input WAV is empty or has incomplete sample data.")

    # WAV stores 8-bit PCM as unsigned. Wider PCM samples are signed.
    signed = width != 1
    offset = 0 if signed else 128
    scale = 1 << (8 * width - 1)
    samples = [
        (int.from_bytes(data[index : index + width], "little", signed=signed) - offset)
        / scale
        for index in range(0, len(data), width)
    ]
    return sample_rate, samples


def write_mono_wav(path: Path, sample_rate: int, samples: list[float]) -> None:
    """Write normalized samples as 24-bit integer PCM."""
    scale = 1 << (8 * OUTPUT_SAMPLE_WIDTH - 1)
    frames = bytearray()
    for sample in samples:
        value = max(-scale, min(scale - 1, round(sample * scale)))
        frames.extend(value.to_bytes(OUTPUT_SAMPLE_WIDTH, "little", signed=True))

    with wave.open(str(path), "wb") as destination:
        destination.setparams((1, OUTPUT_SAMPLE_WIDTH, sample_rate, 0, "NONE", ""))
        destination.writeframes(frames)


def synthetic_pluck(sample_rate: int) -> list[float]:
    """Generate a second of a decaying low E with two harmonics."""
    samples = []
    for index in range(sample_rate):
        seconds = index / sample_rate
        phase = math.tau * 82.41 * seconds
        tone = (
            0.55 * math.sin(phase)
            + 0.20 * math.sin(2 * phase)
            + 0.08 * math.sin(3 * phase)
        )
        samples.append(tone * math.exp(-5 * seconds))
    return samples


def placeholder_effect(block: list[float]) -> list[float]:
    """[In Progress] Apply clean attenuation as a stand-in for DSP or inference."""
    return [0.8 * sample for sample in block]


def process_blocks(
    samples: list[float], block_size: int, effect: BlockEffect = placeholder_effect
) -> tuple[list[float], list[int]]:
    """Run the effect on fixed-length blocks and collect callback times in ns."""
    if block_size < 1:
        raise ValueError("Block size must be positive.")

    output = []
    timings_ns = []
    for start in range(0, len(samples), block_size):
        block = samples[start : start + block_size]
        valid_samples = len(block)
        block.extend([0.0] * (block_size - valid_samples))

        started = time.perf_counter_ns()
        rendered = effect(block)
        timings_ns.append(time.perf_counter_ns() - started)

        if len(rendered) != block_size:
            raise ValueError("The effect must return one sample per input sample.")
        output.extend(rendered[:valid_samples])
    return output, timings_ns


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, nargs="?", help="Optional mono PCM WAV.")
    parser.add_argument("--output", type=Path, help="Write the result to a 24-bit WAV.")
    parser.add_argument("--block-size", type=int, choices=BLOCK_SIZES, default=64)
    args = parser.parse_args()

    try:
        if args.input is None:
            sample_rate = DEFAULT_SAMPLE_RATE
            samples = synthetic_pluck(sample_rate)
        else:
            sample_rate, samples = read_mono_wav(args.input)
        output, timings_ns = process_blocks(samples, args.block_size)

        if args.output is not None:
            if (
                args.input is not None
                and args.output.exists()
                and args.output.samefile(args.input)
            ):
                raise ValueError("Choose an output WAV path distinct from the input.")
            write_mono_wav(args.output, sample_rate, output)
    except (OSError, ValueError, wave.Error, EOFError) as error:
        parser.error(str(error) or "Could not read the WAV header.")

    interval_ms = args.block_size / sample_rate * 1_000
    mean_ms = sum(timings_ns) / len(timings_ns) / 1_000_000
    maximum_ms = max(timings_ns) / 1_000_000
    print(f"Processed {len(output):,} mono samples at {sample_rate:,} Hz.")
    print(
        f"Simulated stream uses {len(timings_ns):,} blocks of {args.block_size} samples "
        f"({interval_ms:.3f} ms nominal buffer duration)."
    )
    print(f"Desktop gain hook time per block averaged {mean_ms:.4f} ms (max {maximum_ms:.4f} ms).")


if __name__ == "__main__":
    main()
