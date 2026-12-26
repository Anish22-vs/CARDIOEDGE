
`timescale 1ns / 1ps

module ecg_filter (
    input wire clk,
    input wire rst,
    input wire sample_valid,
    input wire signed [15:0] ecg_sample,

    output reg signed [15:0] filtered_sample,
    output reg filtered_valid
);

    reg signed [15:0] delay1;
    reg signed [15:0] delay2;
    reg signed [15:0] delay3;

    wire signed [17:0] sum;

    assign sum =
        {{2{ecg_sample[15]}}, ecg_sample} +
        {{2{delay1[15]}}, delay1} +
        {{2{delay2[15]}}, delay2} +
        {{2{delay3[15]}}, delay3};

    always @(posedge clk) begin

        if (rst) begin

            delay1 <= 0;
            delay2 <= 0;
            delay3 <= 0;

            filtered_sample <= 0;
            filtered_valid <= 0;

        end else begin

            filtered_valid <= 0;

            if (sample_valid) begin

                delay1 <= ecg_sample;
                delay2 <= delay1;
                delay3 <= delay2;

                filtered_sample <= sum >>> 2;
                filtered_valid <= 1;

            end
        end
    end

endmodule
