import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles


@cocotb.test()
async def test_project(dut):
    dut._log.info("4-bit ALU テスト開始")

    # クロック信号を生成（10マイクロ秒周期）
    clock = Clock(dut.clk, 10, unit="us")
    cocotb.start_soon(clock.start())

    # 1. リセットのテスト
    dut.ena.value = 1
    dut.ui_in.value = 0
    dut.uio_in.value = 0
    dut.rst_n.value = 0
    await ClockCycles(dut.clk, 5)
    assert int(dut.uo_out.value) == 0, "リセット時に出力が0になっていません"

    # リセット解除
    dut.rst_n.value = 1

    # テスト用の便利関数（A, B, 演算モードを入れて期待値と比べる）
    async def check_alu(a, b, op, expected_result, expected_carry, expected_zero):
        # 入力ピンにセット（上位4ビットにB、下位4ビットにA）
        dut.ui_in.value = (b << 4) | a
        dut.uio_in.value = op
        # クロックを進めて回路の計算結果が確定するのを待つ
        await ClockCycles(dut.clk, 2)

        # 期待する8ビット出力を組み立てる
        expected_out = (expected_zero << 5) | (expected_carry << 4) | expected_result
        actual_out = int(dut.uo_out.value)
        assert actual_out == expected_out, (
            f"失敗: A={a}, B={b}, op={op} -> 期待={expected_out}, 実際={actual_out}"
        )

    # 2. 足し算 (ADD: op=0)
    await check_alu(a=3, b=5, op=0, expected_result=8, expected_carry=0, expected_zero=0)
    # 桁あふれ(Carry=1) かつ 結果が0(Zero=1) のケース: 10 + 6 = 16
    await check_alu(a=10, b=6, op=0, expected_result=0, expected_carry=1, expected_zero=1)

    # 3. 引き算 (SUB: op=1)
    await check_alu(a=9, b=4, op=1, expected_result=5, expected_carry=0, expected_zero=0)
    # 答えが0になるケース (Zero=1): 7 - 7 = 0
    await check_alu(a=7, b=7, op=1, expected_result=0, expected_carry=0, expected_zero=1)
    # マイナスになるケース (Borrow=1): 3 - 5 = -2 (4ビット表現で14)
    await check_alu(a=3, b=5, op=1, expected_result=14, expected_carry=1, expected_zero=0)

    # 4. AND (op=2): 1100(12) & 1010(10) = 1000(8)
    await check_alu(a=12, b=10, op=2, expected_result=8, expected_carry=0, expected_zero=0)

    # 5. OR (op=3): 1100(12) | 0011(3) = 1111(15)
    await check_alu(a=12, b=3, op=3, expected_result=15, expected_carry=0, expected_zero=0)

    dut._log.info("すべてのテストに合格しました！")
