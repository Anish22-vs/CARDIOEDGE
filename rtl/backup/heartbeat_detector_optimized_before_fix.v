`timescale 1ns / 1ps

module heartbeat_detector_optimized #(
    parameter signed [15:0] THRESHOLD = 16'sd500,
    parameter REFACTORY_SAMPLES = 72
)(
    input wire clk,
    input wire rst,
    input wire sample_valid,
    input wire signed [15:0] ecg_sample,

    output reg heartbeat,
    output reg [15:0] beat_count
);

    reg signed [31:0] baseline;
    reg signed [31:0] magnitude_avg;

    reg above_threshold;
    reg [15:0] refractory_count;

    reg signed [31:0] corrected;
    reg [31:0] magnitude;
    reg [31:0] adaptive_threshold;

    always @(posedge clk) begin
        if (rst) begin
            heartbeat <= 0;
            beat_count <= 0;

            baseline <= 0;
            magnitude_avg <= 0;

            above_threshold <= 0;
            refractory_count <= 0;

            corrected <= 0;
            magnitude <= 0;
            adaptive_threshold <= 0;
        end
        else begin
            heartbeat <= 0;

            if (sample_valid) begin

                baseline <= baseline
                    + ecg_sample
                    - (baseline >>> 8);

                corrected <= ecg_sample
                    - (baseline >>> 8);

                magnitude <= corrected[31]
                    ? -corrected
                    : corrected;

                magnitude_avg <= magnitude_avg
                    + magnitude
                    - (magnitude_avg >>> 8);

                adaptive_threshold <=
                    ((magnitude_avg >>> 8) * 3 < 400)
                    ? 400 :
                    (((magnitude_avg >>> 8) * 3 > 1200)
                    ? 1200
                    : ((magnitude_avg >>> 8) * 3));

                if (refractory_count > 0)
                    refractory_count <= refractory_count - 1'b1;

                if (
                    magnitude > adaptive_threshold &&
                    !above_threshold &&
                    refractory_count == 0
                ) begin
                    heartbeat <= 1;
                    beat_count <= beat_count + 1'b1;
                    refractory_count <= REFACTORY_SAMPLES;
                end

                above_threshold <=
                    (magnitude > adaptive_threshold);
            end
        end
    end

endmodule
