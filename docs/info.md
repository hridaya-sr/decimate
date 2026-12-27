## How it works

A 4th-order CIC filter turns a 1-bit PDM microphone stream into 16-bit samples.
Four integrators run on every clock, a counter picks every 32nd clock, and four
combs subtract the previous values. At a 1.25 MHz clock, it outputs 39,062.5
samples per second. The registers are 22 bits wide: 2 for the input plus 20 for
growth (4 x log2(32)).

## How to test

Send one PDM bit per clock on ui[0]. When uio[0] goes high, a new sample is
ready. Read the high byte with ui[1] = 0, then the low byte with ui[1] = 1.
Run `make` in the test folder to check the design against the Python model.

## External hardware

A PDM microphone and a microcontroller to read the samples. This has only been
simulated so far.
