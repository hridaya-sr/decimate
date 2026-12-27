# Decimate: PDM-to-PCM audio filter, from Verilog to chip layout

A 4th-order CIC decimation filter that turns a 1-bit, 1.25 MHz microphone
stream into 16-bit samples at 39,062.5 Hz. Built on the Tiny Tapeout flow.

[Chip layout](images/chip_layout.png) | [3D viewer](https://hridaya-sr.github.io/decimate/) | [Frequency response](docs/frequency_response.png)

<img width="400" alt="chip_layout" src="https://github.com/user-attachments/assets/13d6b627-1018-4fcb-90da-8181e4c783ab" />

<img width="1350" height="750" alt="frequency_response" src="https://github.com/user-attachments/assets/2147db8f-8130-47df-898e-0cb7be348958" />

## How it works

PDM bits -> 4 integrators -> keep 1 of every 32 -> 4 combs -> 16-bit samples

- **No multipliers.** The whole filter is adders, subtractors and registers.
- **22-bit registers.** 2 bits for the +1/-1 input, plus 4 x log2(32) = 20 bits of growth.
- **Overflow is expected.** The integrators wrap around, and the combs' subtraction cancels it out.
- **16-bit output.** The lowest 6 bits are dropped, and each sample is read as two bytes.

## Results

| Check | Result |
| --- | --- |
| Sine wave, 200 samples | Matches the Python model exactly |
| Largest positive and negative input | Correct, no wrap-around at the output |
| Bug planted on purpose | Caught by both tests |
| Same tests on the final logic gates | Pass |
| Loss at 2 kHz / 10 kHz | 0.15 dB / 3.8 dB |
| Chip area used | 55.8% of two Tiny Tapeout tiles |
| Size | 2,565 cells, 198 flip-flops |

## Verified vs. not yet tested

| Verified in simulation | Not done |
| --- | --- |
| Filter output, bit for bit | Manufactured chip |
| Frequency response (Python model) | Test with a real microphone |

## Run it

    python3 -m venv .venv && source .venv/bin/activate
    pip install -r test/requirements.txt matplotlib
    cd test && make
    python plot_response.py

Needs [Icarus Verilog](https://github.com/steveicarus/iverilog).

## What I'd do next

- Add a compensation filter to fix the droop near 10 kHz
- Feed it from the microphone on Vireo, my race car telemetry board (in progress)

Built with AI help on the code and tests.
