`timescale 1ns / 1ps

module Converter_tb;

    // 输入信号
    reg [5:0] original;       // 6位原码输入
    reg t;                    // 控制变量

    // 输出信号
    wire [11:0] bcd;         // BCD输出，12位
    wire [6:0] twos_complement; // 二进制补码输出，7位

    // 实例化Converter模块
    Converter uut (
        .original(original),
        .t(t),
        .bcd(bcd),
        .twos_complement(twos_complement)
    );

    // 穷举 64 个原码，包括符号不同的两个零以及两种输出模式。
    integer i, magnitude;
    reg [11:0] expected_bcd;
    reg [6:0] expected_signed;
    initial begin
        for (i = 0; i < 64; i = i + 1) begin
            original = i;
            magnitude = i % 32;
            expected_bcd = (i / 32) * 256 + (magnitude / 10) * 16 + magnitude % 10;
            expected_signed = i < 32 ? magnitude : -magnitude;
            t = 0;
            #1;
            if (bcd !== expected_bcd || twos_complement !== 0)
                $fatal(1, "BCD mismatch for %b", original);
            t = 1;
            #1;
            if (twos_complement !== expected_signed || bcd !== 0)
                $fatal(1, "Two's complement mismatch for %b", original);
        end
        $display("PASS: Converter 128 cases");
        $finish;
    end
endmodule
