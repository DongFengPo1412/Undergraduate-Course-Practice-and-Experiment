`timescale 1ns / 1ps

module Top(
    input clk,
    input rst,
    input [11:0] sw,
    input [3:0] col,
    output [3:0] row,
    output [11:0] led,
    output [7:0] seg,
    output [5:0] an
    );

wire clkout;
wire [15:0] btn_out;
wire [2:0] S;
wire [31:0] data1, data2, data_iee754_1, data_iee754_2, C;
wire error, ready;
assign led = 12'd0; // no LED function in this display experiment
// The original one-hot scanner has no ASCII decoder or calculation trigger.
wire start = 1'b0;

div50 div50(//分频，用于时钟消抖
    .clkin(clk),
    .clr(rst),
    .clkout(clkout)
);

v_ajxd uut_ajxd(    //调用按键消抖动IP
    .clk(clk),
    .btn_clk(clkout),
    .col(col),
    .row(row),
    .btn_out(btn_out)
 );

//数据转化，将输入的数转为浮点数,第一个数
input_parser inpu_data1(
    .clk(clk),
    .reset(rst),
    .key_code(btn_out),
    .float_output(data1),
    .operator(S)
);

input_parser inpu_data2(
    .clk(clk),
    .reset(rst),
    .key_code(btn_out),
    .float_output(data2)
);

float_to_ieee754 convert1
(
    .value(data1),
    .ieee754_val(data_iee754_1)
);

float_to_ieee754 convert2
(
    .value(data2),
    .ieee754_val(data_iee754_2)
);

ALU_float ALU_float( //计算模块，用于实现计算
        .clk(clk),
        .rst_n(!rst),//复位信号
        .start(start),
        .S(S[1:0]),
        .A(data_iee754_1),
        .B(data_iee754_2),
        .C(C),
        .error(error),
        .ready(ready)
);

float_display disp
(
    .float_in(C),
    .clk(clk),
    .seg(seg),
    .dig(an)
);

endmodule
