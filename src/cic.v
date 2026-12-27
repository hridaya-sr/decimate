`default_nettype none
// 4th-order CIC decimator: 1-bit PDM in, one 22-bit sample out every 32 clocks
module cic (
    input  wire               clk,
    input  wire               rst_n,
    input  wire               pdm_in,
    output reg  signed [21:0] y,
    output reg                out_valid
);
  // 1 becomes +1, 0 becomes -1
  wire signed [21:0] x = pdm_in ? 22'sd1 : -22'sd1;

  // Integrators: 4 running totals, updated every clock. Wrap-around is expected.
  reg signed [21:0] i1, i2, i3, i4;
  always @(posedge clk) begin
    if (!rst_n) begin
      i1 <= 0; i2 <= 0; i3 <= 0; i4 <= 0;
    end else begin
      i1 <= i1 + x;
      i2 <= i2 + i1;
      i3 <= i3 + i2;
      i4 <= i4 + i3;
    end
  end

  // Counter: strobe is high once every 32 clocks
  reg [4:0] cnt;
  wire strobe = (cnt == 5'd31);
  always @(posedge clk) begin
    if (!rst_n) cnt <= 0;
    else        cnt <= cnt + 5'd1;
  end

  // Combs: each subtracts its input's previous value, only on the strobe
  reg  signed [21:0] d1, d2, d3, d4;
  wire signed [21:0] c1 = i4 - d1;
  wire signed [21:0] c2 = c1 - d2;
  wire signed [21:0] c3 = c2 - d3;
  wire signed [21:0] c4 = c3 - d4;
  always @(posedge clk) begin
    if (!rst_n) begin
      d1 <= 0; d2 <= 0; d3 <= 0; d4 <= 0;
      y <= 0; out_valid <= 0;
    end else begin
      out_valid <= strobe;
      if (strobe) begin
        d1 <= i4; d2 <= c1; d3 <= c2; d4 <= c3;
        y  <= c4;
      end
    end
  end
endmodule
