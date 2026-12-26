
`timescale 1ns / 1ps

module cardioedge_top (
    input wire clk,
    input wire rst,
    input wire sample_valid,
    input wire signed [15:0] ecg_sample,

    output wire heartbeat,
    output wire [15:0] beat_count,
    output wire [15:0] bpm,
    output wire bpm_valid,
    output wire low_rate_alert,
    output wire high_rate_alert
);
// Internal filter signals
wire signed [15:0] filtered_sample;
wire filtered_valid;

// ECG noise reduction filter
ecg_filter filter_inst (
    .clk(clk),
    .rst(rst),
    .sample_valid(sample_valid),
    .ecg_sample(ecg_sample),
    .filtered_sample(filtered_sample),
    .filtered_valid(filtered_valid)
);

    // Heartbeat detection module
    heartbeat_detector_optimized detector (
        .clk(clk),
        .rst(rst),
        .sample_valid(filtered_valid),
        .ecg_sample(filtered_sample),
        .heartbeat(heartbeat),
        .beat_count(beat_count)
    );

    // Heart rate calculation module
    heart_rate_calculator calculator (
        .clk(clk),
        .rst(rst),
        .sample_valid(filtered_valid),
        .heartbeat(heartbeat),
        .bpm(bpm),
        .bpm_valid(bpm_valid),
        .low_rate_alert(low_rate_alert),
        .high_rate_alert(high_rate_alert)
    );

endmodule
