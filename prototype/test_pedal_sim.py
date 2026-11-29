import tempfile
import unittest
import wave
from pathlib import Path

import pedal_sim


class PedalSimTests(unittest.TestCase):
    def test_fixed_blocks_pad_and_trim_the_tail(self):
        blocks = []

        def observe_block(block):
            blocks.append(block)
            return pedal_sim.placeholder_effect(block)

        samples = [0.5] * 65
        output, timings = pedal_sim.process_blocks(samples, 64, observe_block)

        self.assertEqual([len(block) for block in blocks], [64, 64])
        self.assertEqual(blocks[1], [0.5] + [0.0] * 63)
        self.assertEqual(output, [0.4] * 65)
        self.assertEqual(len(timings), 2)
        self.assertTrue(all(elapsed >= 0 for elapsed in timings))

    def test_synthetic_pluck_decays(self):
        samples = pedal_sim.synthetic_pluck(48_000)

        self.assertEqual(len(samples), 48_000)
        self.assertGreater(max(samples[:4_800]), 0.1)
        self.assertLess(max(samples[-4_800:]), 0.02)

    def test_reads_16_bit_and_writes_24_bit_mono_pcm(self):
        with tempfile.TemporaryDirectory() as directory:
            input_path = Path(directory) / "input.wav"
            output_path = Path(directory) / "output.wav"
            with wave.open(str(input_path), "wb") as source:
                source.setparams((1, 2, 44_100, 0, "NONE", ""))
                source.writeframes(bytes.fromhex("0080 0000 0040"))

            rate, samples = pedal_sim.read_mono_wav(input_path)
            pedal_sim.write_mono_wav(output_path, rate, samples)

            self.assertEqual(rate, 44_100)
            self.assertEqual(samples, [-1.0, 0.0, 0.5])
            with wave.open(str(output_path), "rb") as destination:
                self.assertEqual(destination.getsampwidth(), 3)
            self.assertEqual(pedal_sim.read_mono_wav(output_path), (rate, samples))

    def test_rejects_stereo(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "stereo.wav"
            with wave.open(str(path), "wb") as source:
                source.setparams((2, 2, 48_000, 0, "NONE", ""))
                source.writeframes(bytes(4))

            with self.assertRaisesRegex(ValueError, "must be mono"):
                pedal_sim.read_mono_wav(path)


if __name__ == "__main__":
    unittest.main()
