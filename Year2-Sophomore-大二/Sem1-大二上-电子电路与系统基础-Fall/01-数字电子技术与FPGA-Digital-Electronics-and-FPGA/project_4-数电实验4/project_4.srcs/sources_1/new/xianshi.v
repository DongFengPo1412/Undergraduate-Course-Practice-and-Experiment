module display_control (
    input wire clk,                // System clock
    input wire rst,                // Reset signal
    input wire [31:0] ieee754_num, // IEEE 754 floating-point input number
    input wire [7:0] operator,     // Operator to display ('+', '-', '*', etc.)
    input wire [1:0] mode,         // Display mode: 0=input1, 1=operator, 2=input2, 3=result
    output reg [5:0] an,           // Anode control for 6 seven-segment displays
    output reg [7:0] seg           // Cathode control for seven-segment segments
);

    // Internal signals
    reg [3:0] digit[5:0];          // Digits to display (6 digits max)
    reg [19:0] refresh_counter;    // Counter for refreshing display
    reg [2:0] current_digit;       // Currently active digit (0-5)

    // Seven-segment encoding (0-F)
    reg [7:0] seg_encoding [15:0];
    initial begin
        seg_encoding[ 0] = 8'b11000000; // 0
        seg_encoding[ 1] = 8'b11111001; // 1
        seg_encoding[ 2] = 8'b10100100; // 2
        seg_encoding[ 3] = 8'b10110000; // 3
        seg_encoding[ 4] = 8'b10011001; // 4
        seg_encoding[ 5] = 8'b10010010; // 5
        seg_encoding[ 6] = 8'b10000010; // 6
        seg_encoding[ 7] = 8'b11111000; // 7
        seg_encoding[ 8] = 8'b10000000; // 8
        seg_encoding[ 9] = 8'b10010000; // 9
        seg_encoding[10] = 8'b10001000; // A
        seg_encoding[11] = 8'b10000011; // B
        seg_encoding[12] = 8'b11000110; // C
        seg_encoding[13] = 8'b10100001; // D
        seg_encoding[14] = 8'b10000110; // E
        seg_encoding[15] = 8'b10001110; // F
    end

    // Advance one digit per 2^20 clock cycles
    always @(posedge clk or posedge rst) begin
        if (rst)
            refresh_counter <= 0;
        else
            refresh_counter <= refresh_counter + 1;
    end

    // Determine active digit based on refresh counter
    always @(posedge clk or posedge rst) begin
        if (rst)
            current_digit <= 0;
        else if (refresh_counter == 0)
            current_digit <= current_digit == 5 ? 0 : current_digit + 1'b1;
    end

    // Anode control logic
    always @(*) begin
        an = 6'b111111; // Default all off
        case (current_digit)
            0: an = 6'b111110;
            1: an = 6'b111101;
            2: an = 6'b111011;
            3: an = 6'b110111;
            4: an = 6'b101111;
            5: an = 6'b011111;
        endcase
    end

    wire [31:0] integer_part, fractional_part;
    wire valid;
    ieee754_to_decimal convertor (
        .ieee754_num(ieee754_num),
        .integer_part(integer_part),
        .fractional_part(fractional_part),
        .valid(valid)
    );

    reg numeric, blank;
    integer i;
    always @(posedge clk or posedge rst) begin
        if (rst) begin
            blank <= 1;
            numeric <= 0;
            for (i = 0; i < 6; i = i + 1)
                digit[i] <= 0;
        end else if (mode == 2'b01) begin
            // The operator input is displayed as its hexadecimal code.
            blank <= 0;
            numeric <= 0;
            digit[0] <= operator[3:0];
            digit[1] <= operator[7:4];
            for (i = 2; i < 6; i = i + 1)
                digit[i] <= 0;
        end else begin
            blank <= !valid;
            numeric <= 1;
            digit[0] <= fractional_part % 10;
            digit[1] <= (fractional_part / 10) % 10;
            digit[2] <= fractional_part / 100;
            digit[3] <= integer_part % 10;
            digit[4] <= (integer_part / 10) % 10;
            digit[5] <= integer_part / 100;
        end
    end

    always @(*) begin
        seg = 8'hff;
        if (!blank) begin
            seg = seg_encoding[digit[current_digit]];
            if (numeric && current_digit == 3)
                seg[7] = 0; // active-low decimal point after the units digit
        end
    end
endmodule

// Six digits, no sign position. Truncate nonnegative binary32 values to
// thousandths and blank out-of-range values, including infinity and NaN.
module ieee754_to_decimal (
    input wire [31:0] ieee754_num,
    output wire [31:0] integer_part,
    output wire [31:0] fractional_part,
    output wire valid
);
    wire [7:0] exponent = ieee754_num[30:23];
    wire [33:0] scaled = {1'b1, ieee754_num[22:0]} * 34'd1000;
    assign valid = (ieee754_num[30:0] == 0) ||
                   (!ieee754_num[31] && ieee754_num[30:0] < 31'h447a0000);
    // binary32 normal value = significand * 2^(exponent - 150).
    // Exponents below 117 (including subnormals) cannot reach 0.001.
    wire [19:0] milli = valid && exponent >= 117 ?
                        scaled >> (8'd150 - exponent) : 20'd0;
    assign integer_part = milli / 1000;
    assign fractional_part = milli % 1000;
endmodule
