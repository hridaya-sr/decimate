/*
 * Copyright (c) 2026 Hridaya
 * SPDX-License-Identifier: Apache-2.0
 */
`default_nettype none

module tt_um_hridaya_sr_decimate (
    input  wire [7:0] ui_in,    // [0] PDM data, [1] byte select
    output wire [7:0] uo_out,   // selected byte of the sample
    input  wire [7:0] uio_in,
    output wire [7:0] uio_out,  // [0] sample ready
    output wire [7:0] uio_oe,
    input  wire       ena,
    input  wire       clk,
    input  wire       rst_n
);
  wire signed [21:0] y;
  wire               valid;

  cic u_cic (
      .clk(clk), .rst_n(rst_n), .pdm_in(ui_in[0]), .y(y), .out_valid(valid)
  );

  // Keep the top 16 of 22 bits. 8 output pins, so send one byte at a time.
  wire [15:0] sample = y[21:6];
  assign uo_out  = ui_in[1] ? sample[7:0] : sample[15:8];
  assign uio_out = {7'b0, valid};
  assign uio_oe  = 8'b0000_0001;

  wire _unused = &{ena, ui_in[7:2], uio_in, y[5:0], 1'b0};
endmodule
