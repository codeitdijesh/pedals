# Pedal Architecture

## Real-time audio and inference

[Target] Process mono audio at 48 kHz with a 24-bit converter path and under 10 ms analog jack-to-jack latency. Converter bit depth and model precision are independent design choices.

[Evaluating] The buffer interval is `block size / sample rate`. These figures are calculated from the target sample rate.

| Status | Block size | One block interval | Example with one full block queued on each side |
| --- | --- | --- | --- |
| [Evaluating] | 64 samples | 1.33 ms | 2.67 ms |
| [Evaluating] | 128 samples | 2.67 ms | 5.33 ms |

[Evaluating] Smaller blocks reduce buffer delay and increase callback frequency. A synchronous DSP and inference callback has one block interval to finish each block, with margin for interrupts and scheduling jitter. Actual input and output queue depths, converter filter delay, and algorithmic lookahead contribute to jack-to-jack latency. A model that waits for multiple blocks adds delay even if its compute fits the callback budget.

[Evaluating] Start with a small causal model and compare float and INT8 on the same input clips. Account for weights, peak activation and scratch memory, runtime overhead, and audio buffers. Quantization can reduce weight size, but speed depends on the target kernels and output quality needs a listening check.

[Planned] Measure the analog input and output on separate capture channels with the effect enabled. Check latency and buffer underruns while inference and controls are active.

[Evaluating] TODO: Choose the AI effect, model or checkpoint, inference runtime, and precision. Set flash and peak RAM budgets.

## Compute candidates

- [Evaluating] **Electrosmith Daisy Seed / STM32H7.** Onboard 24-bit audio and an SDRAM-equipped variant simplify audio bring-up and provide room for experiments. Profile the model on the actual board because external memory access can affect the time available inside the callback. [Daisy Seed datasheet](https://daisy.nyc3.cdn.digitaloceanspaces.com/products/seed/Daisy_Seed_datasheet_v1-1-5.pdf)
- [Evaluating] **PJRC Teensy 4.1.** A Cortex-M7 and digital audio interfaces make it a candidate for custom DSP. PJRC's stock Audio Library uses 16-bit, 44.1 kHz audio. The target format would require a compatible codec and a custom or adapted audio path. [Teensy 4.1](https://www.pjrc.com/store/teensy41.html) · [PJRC Audio Library](https://www.pjrc.com/teensy/td_libs_Audio.html)
- [Evaluating] **Raspberry Pi Zero 2 W / embedded Linux.** Extra RAM and a Linux userspace make it easier to try model runtimes. Budget for an external audio interface, 5 V regulation, boot time, and scheduling jitter under load. [Raspberry Pi Zero documentation](https://www.raspberrypi.com/documentation/computers/zero.html)

[Evaluating] TODO: Select the compute board revision and ADC/DAC or codec. Record the clocking and audio buffer configuration.

## Analog front end and 9 V power

- [Evaluating] **Input and output.** Start with a high-impedance buffer in the 1 MΩ range to limit loading of passive pickups. Evaluate the TI OPA1652 as a FET-input candidate. On a single supply, bias the analog path and check input common-mode range, codec full-scale level, and clipping headroom. Plan input protection, coupling and filtering, and an output driver sized for the downstream load. [OPA1652](https://www.ti.com/product/OPA1652) · [TLV320AIC3204 codec](https://www.ti.com/product/TLV320AIC3204)
- [Planned] **Supply.** Start from a nominal 9 V pedalboard feed with reverse-polarity protection. Budget peak digital current and regulator heat, and evaluate a filtered or separately regulated analog rail. Decouple the codec and processor at their supply pins and check the noise floor with a shared pedalboard supply during bench validation.
- [Planned] **Ground and chassis.** Use placement and short return paths to keep converter clocks and regulator switching currents away from the input buffer. Start with a continuous, low-impedance reference plane, follow the chosen codec's layout guidance, and evaluate where the jack sleeves and enclosure bond. [Analog Devices grounding guidance](https://www.analog.com/en/resources/analog-dialogue/articles/staying-well-grounded.html)

Mechanical candidates are listed in the [starter BOM](bom.csv). [Taiwan Alpha footswitch](https://www.taiwanalpha.com/downloads?id=242&target=products) · [Bourns PTV09](https://www.bourns.com/products/potentiometers/product-detail/commercial-panel-controls/ptv09) · [REAN NYS229](https://www.rean-connectors.com/en/product/nys229-1) · [Hammond 1590 series](https://www.hammfg.com/electronics/small-case/diecast/1590)
