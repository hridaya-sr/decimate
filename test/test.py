import cocotb
import numpy as np
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, FallingEdge, ReadOnly, RisingEdge, Timer
from model import R, cic_model, pdm_modulate


def start_clock(dut):
    cocotb.start_soon(Clock(dut.clk, 800, unit="ns").start())  # 1.25 MHz


async def reset(dut):
    dut.ena.value = 1
    dut.ui_in.value = 0
    dut.uio_in.value = 0
    dut.rst_n.value = 0
    await ClockCycles(dut.clk, 5)
    await FallingEdge(dut.clk)
    dut.rst_n.value = 1


async def run_filter(dut, bits):
    """Send one bit per clock and collect every 16-bit sample."""
    got = []
    for b in bits:
        dut.ui_in.value = b                    # byte select 0 = high byte
        await RisingEdge(dut.clk)
        await ReadOnly()
        ready = dut.uio_out.value.to_unsigned() & 1
        hi = dut.uo_out.value.to_unsigned()
        await FallingEdge(dut.clk)
        if ready:
            dut.ui_in.value = 0b10 | b         # byte select 1 = low byte
            await Timer(1, unit="ns")
            v = (hi << 8) | dut.uo_out.value.to_unsigned()
            got.append(v - 65536 if v & 0x8000 else v)
    return got


def expected(bits):
    return [y >> 6 for y in cic_model(bits)]   # top 16 of 22 bits


@cocotb.test()
async def test_sine_matches_model(dut):
    """A sine wave must match the Python model exactly, sample by sample."""
    start_clock(dut)
    await reset(dut)
    n = R * 200
    sine = 0.5 * np.sin(2 * np.pi * np.arange(n) / (R * 40))
    bits = pdm_modulate(sine)
    got = await run_filter(dut, bits)
    assert len(got) == 200
    assert got == expected(bits)


@cocotb.test()
async def test_full_scale(dut):
    """All 1s and all 0s are the biggest inputs. The output must not wrap."""
    start_clock(dut)
    for bit, target in ((1, 16384), (0, -16384)):
        await reset(dut)
        bits = [bit] * (R * 20)
        got = await run_filter(dut, bits)
        assert got == expected(bits)
        assert got[-1] == target
