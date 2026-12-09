`default_nettype none

module tt_um_example (
    input  wire [7:0] ui_in,    // 入力専用ピン (8本)
    output wire [7:0] uo_out,   // 出力専用ピン (8本)
    input  wire [7:0] uio_in,   // 双方向ピン：入力側 (8本)
    output wire [7:0] uio_out,  // 双方向ピン：出力側 (8本)
    output wire [7:0] uio_oe,   // 双方向ピンの向き設定 (0=入力, 1=出力)
    input  wire       ena,      // 電源ON中は常に1
    input  wire       clk,      // クロック信号（時計）
    input  wire       rst_n     // リセット信号（0のときリセット）
);

  // 1. 入力の電線にわかりやすい名前をつける
  wire [3:0] a  = ui_in[3:0];   // 数値A (0〜15)
  wire [3:0] b  = ui_in[7:4];   // 数値B (0〜15)
  wire [1:0] op = uio_in[1:0];  // 演算モード (00:ADD, 01:SUB, 10:AND, 11:OR)

  // 2. 計算機本体（組み合わせ回路）
  reg [4:0] alu_out; // 5ビット幅（一番上のビットがCarry/Borrowフラグになる）

  always @(*) begin
    case (op)
      2'b00:   alu_out = {1'b0, a} + {1'b0, b}; // 足し算
      2'b01:   alu_out = {1'b0, a} - {1'b0, b}; // 引き算
      2'b10:   alu_out = {1'b0, a & b};         // AND
      2'b11:   alu_out = {1'b0, a | b};         // OR
      default: alu_out = 5'b00000;
    endcase
  end

  // 3. クロックに合わせて結果を記憶する部分（順序回路：フリップフロップ）
  reg [3:0] result_reg;
  reg       carry_reg;
  reg       zero_reg;

  always @(posedge clk) begin
    if (!rst_n) begin
      // リセットが押されたらすべて0に戻す
      result_reg <= 4'b0000;
      carry_reg  <= 1'b0;
      zero_reg   <= 1'b0;
    end else begin
      // クロックの立ち上がりで計算結果を確定して保存
      result_reg <= alu_out[3:0];
      carry_reg  <= alu_out[4];
      zero_reg   <= (alu_out[3:0] == 4'b0000);
    end
  end

  // 4. 出力ピンへの配線
  assign uo_out  = {2'b00, zero_reg, carry_reg, result_reg};
  assign uio_out = 8'b0000_0000;
  assign uio_oe  = 8'b0000_0000; // uioピンはすべて「入力」として使う

  // 使っていない信号の警告を防ぐためのおまじない
  wire _unused = &{ena, uio_in[7:2], 1'b0};

endmodule
