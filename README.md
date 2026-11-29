# AI Guitar Effects Pedal

This is a personal guitar effects pedal project exploring how [Planned] on-device AI can work alongside conventional digital signal processing (DSP) in a pedalboard signal chain. The [In Progress] Python prototype runs offline and provides a place to try block sizes and effect algorithms before choosing the hardware.

## Project Status: Early Development (Architecture & Software Prototyping)

- **Available now** [In Progress] The signal-chain design, candidate parts list, and runnable Python prototype with a simple gain effect.
- **Next** [Planned] Choose the first AI effect and evaluate it offline, then select a compute board and codec for bench bring-up.
- **Hardware and validation** [Planned] Hardware assembly, schematics, PCB layout, enclosure CAD, and round-trip latency measurements. The current software timing comes from the desktop placeholder effect.

## Planned signal chain

```mermaid
flowchart LR
    Guitar["[Planned] Guitar Input"] --> Buffer["[Planned] High-Z Preamp / Buffer"]
    Buffer --> ADC["[Planned] ADC"]
    ADC --> Compute["[Planned] Edge Compute<br/>DSP + Lightweight AI Inference"]
    Compute --> DAC["[Planned] DAC"]
    DAC --> Output["[Planned] Output / Bypass"]
    Guitar -. Bypass path .-> Output
    Power["[Planned] 9 V Power Isolation<br/>Protection, regulation, filtering"] -.-> Buffer
    Power -.-> ADC
    Power -.-> Compute
    Power -.-> DAC
    Controls["[Planned] Physical Controls<br/>Footswitch, pots / encoders"] -.-> Compute
    Controls -.-> Output
```

## Target Engineering Constraints

| Area | Status | Constraint |
| --- | --- | --- |
| Round-trip latency | [Target] | Under 10 ms from the analog input jack to the analog output jack with the effect active. |
| Conversion | [Target] | 48 kHz sample rate and 24-bit ADC/DAC audio. |
| Model memory and precision | [Evaluating] | Fit weights in the available memory and leave working RAM for activations, runtime scratch space, and audio buffers. Compare float and INT8 paths on the selected platform. |
| Ground and power noise | [Target] | Keep converter, processor, and switching regulator noise out of the analog path through rail filtering, local decoupling, and controlled return-current paths. |

## Milestone Roadmap

| Phase | Status | Milestone |
| --- | --- | --- |
| 1. Offline DSP/AI prototype | [In Progress] | Exercise the block loop with a gain placeholder, then implement an initial AI effect and check its output quality and resource needs. |
| 2. Breadboard and MCU/SoC bring-up | [Planned] | Bring up audio I/O and basic controls on the selected platform. Measure analog round-trip latency, check for buffer underruns, and characterize noise on the pedalboard supply. |
| 3. PCB and enclosure | [Planned] | Use bench results to design the PCB and enclosure, then assemble and validate the first revision. |

## Repository layout

| Path | Contents |
| --- | --- |
| [docs/architecture.md](docs/architecture.md) | [In Progress] Timing budget, platform trade-offs, and analog design notes. |
| [docs/bom.csv](docs/bom.csv) | [Evaluating] Candidate parts with an `Evaluating` or `Planned` status in each row. |
| [hardware/](hardware/) | [Planned] KiCad and enclosure CAD workspace with a schematic block outline. |
| [prototype/](prototype/) | [In Progress] Standard-library Python simulator and tests. |

## Run the local prototype

[In Progress] The prototype uses Python 3.12 or newer and has zero third-party dependencies. Run it from the repository root.

```sh
# Generate a synthetic guitar-like pluck at 48 kHz with 64-sample blocks.
python prototype/pedal_sim.py

# Process a mono integer PCM WAV at its original sample rate.
python prototype/pedal_sim.py input.wav --block-size 128 --output pedal-output.wav

# Run the tests.
python -m unittest discover -s prototype -v
```

[In Progress] The block loop applies a fixed gain, pads the final block for processing, and trims the padding before writing optional 24-bit PCM output. It prints the nominal buffer duration and the mean and maximum desktop wall-clock time spent in the gain hook. The timing excludes file I/O, converter delay, and hardware buffering.

## License

[MIT](LICENSE).
