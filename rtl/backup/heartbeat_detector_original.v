
`timescale 1ns / 1ps

module heartbeat_detector #(
    parameter signed [15:0] THRESHOLD = 16'sd500,
    parameter REFRACTORY_SAMPLES = 72
)(
    input wire clk,
    input wire rst,
    input wire sample_valid,
    input wire signed [15:0] ecg_sample,
    output reg heartbeat,
    output reg [15:0] beat_count
);

    reg above_threshold;
    reg [15:0] refractory_count;

    always @(posedge clk) begin
        if (rst) begin
            heartbeat <= 0;
            beat_count <= 0;
            above_threshold <= 0;
            refractory_count <= 0;
        end
        else begin
            heartbeat <= 0;

            if (sample_valid) begin
                if (refractory_count > 0)
                    refractory_count <= refractory_count - 1'b1;

                if ((ecg_sample > THRESHOLD) &&
                    !above_threshold &&
                    (refractory_count == 0)) begin

                    heartbeat <= 1;
                    beat_count <= beat_count + 1'b1;
                    refractory_count <= REFRACTORY_SAMPLES;
                end

                above_threshold <= (ecg_sample > THRESHOLD);
            end
        end
    end

endmodule
