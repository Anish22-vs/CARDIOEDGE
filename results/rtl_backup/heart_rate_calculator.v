
`timescale 1ns / 1ps

module heart_rate_calculator #(
    parameter SAMPLE_RATE = 360,
    parameter LOW_BPM = 60,
    parameter HIGH_BPM = 100
)(
    input wire clk,
    input wire rst,
    input wire sample_valid,
    input wire heartbeat,

    output reg [15:0] bpm,
    output reg bpm_valid,
    output reg low_rate_alert,
    output reg high_rate_alert
);

    reg [31:0] sample_count;
    reg [31:0] previous_beat;
    reg first_beat;

    wire [31:0] rr_interval;
    wire [31:0] calculated_bpm;

    assign rr_interval = sample_count - previous_beat;

    assign calculated_bpm =
        (rr_interval != 0) ?
        (60 * SAMPLE_RATE) / rr_interval : 0;

    always @(posedge clk) begin
        if (rst) begin
            sample_count <= 0;
            previous_beat <= 0;
            first_beat <= 1;
            bpm <= 0;
            bpm_valid <= 0;
            low_rate_alert <= 0;
            high_rate_alert <= 0;
        end
        else begin
            bpm_valid <= 0;

            if (sample_valid)
                sample_count <= sample_count + 1;

            if (heartbeat) begin
                if (!first_beat && rr_interval != 0) begin
                    bpm <= calculated_bpm;
                    bpm_valid <= 1;

                    low_rate_alert <=
                        (calculated_bpm < LOW_BPM);

                    high_rate_alert <=
                        (calculated_bpm > HIGH_BPM);
                end

                previous_beat <= sample_count;
                first_beat <= 0;
            end
        end
    end

endmodule
