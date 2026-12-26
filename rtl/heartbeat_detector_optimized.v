`timescale 1ns / 1ps

module heartbeat_detector_optimized #(
    parameter integer REFRACTORY_SAMPLES = 72,
    parameter integer MIN_THRESHOLD = 400,
    parameter integer MAX_THRESHOLD = 1200,
    parameter integer THRESHOLD_MULTIPLIER = 3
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

    wire signed [31:0] sample_extended;
    wire signed [31:0] baseline_next;
    wire signed [31:0] corrected_next;

    wire [31:0] magnitude_next;
    wire signed [31:0] magnitude_avg_next;

    wire [31:0] average_magnitude;
    wire [63:0] scaled_magnitude;
    wire [31:0] threshold_next;

    wire above_next;

    assign sample_extended = {{16{ecg_sample[15]}}, ecg_sample};

    assign baseline_next =
        baseline + sample_extended - (baseline >>> 8);

    assign corrected_next =
        sample_extended - (baseline_next >>> 8);

    assign magnitude_next =
        corrected_next[31] ? -corrected_next : corrected_next;

    assign magnitude_avg_next =
        magnitude_avg + $signed(magnitude_next)
        - (magnitude_avg >>> 8);

    assign average_magnitude = magnitude_avg_next >>> 8;

    assign scaled_magnitude =
        {32'b0, average_magnitude} * THRESHOLD_MULTIPLIER;

    assign threshold_next =
        (scaled_magnitude < MIN_THRESHOLD) ? MIN_THRESHOLD :
        (scaled_magnitude > MAX_THRESHOLD) ? MAX_THRESHOLD :
        scaled_magnitude[31:0];

    assign above_next = magnitude_next > threshold_next;

    always @(posedge clk) begin
        if (rst) begin
            heartbeat <= 0;
            beat_count <= 0;

            baseline <= 0;
            magnitude_avg <= 0;

            above_threshold <= 0;
            refractory_count <= 0;
        end
        else begin
            heartbeat <= 0;

            if (sample_valid) begin

                baseline <= baseline_next;
                magnitude_avg <= magnitude_avg_next;

                if (above_next &&
                    !above_threshold &&
                    refractory_count == 0) begin

                    heartbeat <= 1;
                    beat_count <= beat_count + 1'b1;
                    refractory_count <= REFRACTORY_SAMPLES;

                end
                else if (refractory_count > 0) begin
                    refractory_count <= refractory_count - 1'b1;
                end

                above_threshold <= above_next;
            end
        end
    end

endmodule
