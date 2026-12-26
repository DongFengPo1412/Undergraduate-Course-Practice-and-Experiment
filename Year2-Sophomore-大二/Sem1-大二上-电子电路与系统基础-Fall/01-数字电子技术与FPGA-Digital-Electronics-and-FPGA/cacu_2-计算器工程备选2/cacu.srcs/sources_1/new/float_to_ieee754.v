// The parser's integer path supplies an unsigned 32-bit magnitude.
// Normalize with a bounded scan and truncate after the 23 stored fraction bits.
module float_to_ieee754 (
    input [31:0] value,
    output reg [31:0] ieee754_val
);
    integer i;
    reg [7:0] exponent;
    reg [31:0] normalized;

    always @(*) begin
        exponent = 0;
        normalized = 0;
        for (i = 0; i < 32; i = i + 1) begin
            if (value[i]) begin
                exponent = 127 + i;
                normalized = value << (31 - i);
            end
        end
        ieee754_val = {1'b0, exponent, normalized[30:8]};
    end
endmodule
