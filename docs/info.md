## How it works

This is a 4-bit ALU (Arithmetic Logic Unit) supporting four operations selected by `uio_in[1:0]`:
- `00`: ADD (`A + B`)
- `01`: SUB (`A - B`)
- `10`: AND (`A & B`)
- `11`: OR (`A | B`)

Input `A` is on `ui_in[3:0]` and `B` is on `ui_in[7:4]`.
The 4-bit result is output on `uo_out[3:0]`, with Carry/Borrow flag on `uo_out[4]` and Zero flag on `uo_out[5]`. All outputs are registered on the rising edge of `clk` and cleared when `rst_n` is low.

## How to test

Set values on `ui_in[3:0]` (A) and `ui_in[7:4]` (B), select the operation via `uio_in[1:0]`, toggle `clk`, and observe the result and flags on `uo_out[5:0]`.

## External hardware

None
