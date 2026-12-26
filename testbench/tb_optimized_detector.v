`timescale 1ns / 1ps

module tb_optimized_detector;

    reg clk = 0;
    reg rst = 1;
    reg sample_valid = 0;
    reg signed [15:0] ecg_sample = 0;

    wire heartbeat;
    wire [15:0] beat_count;

    heartbeat_detector_optimized dut (
        .clk(clk),
        .rst(rst),
        .sample_valid(sample_valid),
        .ecg_sample(ecg_sample),
        .heartbeat(heartbeat),
        .beat_count(beat_count)
    );

    always #5 clk = ~clk;

    task send_sample;
        input signed [15:0] value;
        begin
            @(negedge clk);
            ecg_sample = value;
            sample_valid = 1;

            @(negedge clk);
            sample_valid = 0;
        end
    endtask

    integer i;

    initial begin
        $display("Starting optimized CardioEdge detector test");

        repeat (3) @(negedge clk);
        rst = 0;

        send_sample(0);
        send_sample(2000);
        send_sample(0);

        for (i = 0; i < 100; i = i + 1)
            send_sample(0);

        send_sample(2000);
        send_sample(0);

        repeat (3) @(negedge clk);

        if (beat_count == 2) begin
            $display("PASS: Two heartbeats detected");
        end
        else begin
            $display("FAIL: Expected 2 beats, got %0d", beat_count);
            $fatal(1, "Optimized detector test failed");
        end

        $finish;
    end

endmodule
