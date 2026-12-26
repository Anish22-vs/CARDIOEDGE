`timescale 1ns / 1ps

module tb_real_ecg_optimized;

    reg clk = 0;
    reg rst = 1;
    reg sample_valid = 0;
    reg signed [15:0] ecg_sample = 0;

    wire heartbeat;
    wire [15:0] beat_count;

    reg [15:0] ecg_memory [0:3599];

    integer i;
    integer file_handle;
    integer detected_count = 0;

    // Optimized heartbeat detector
    heartbeat_detector_optimized dut (
        .clk(clk),
        .rst(rst),
        .sample_valid(sample_valid),
        .ecg_sample(ecg_sample),
        .heartbeat(heartbeat),
        .beat_count(beat_count)
    );

    // 100 MHz simulation clock
    always #5 clk = ~clk;

    initial begin

        $display("====================================");
        $display("CardioEdge Real ECG RTL Verification");
        $display("====================================");

        $readmemh(
            "dataset/ecg_samples.mem",
            ecg_memory
        );

        file_handle = $fopen(
            "results/rtl_optimized_beats.csv",
            "w"
        );

        if (file_handle == 0) begin
            $display("ERROR: Cannot create CSV file");
            $finish;
        end

        $fdisplay(file_handle, "sample,time_seconds");

        repeat (5) @(negedge clk);
        rst = 0;

        for (i = 0; i < 3600; i = i + 1) begin

            @(negedge clk);

            ecg_sample = ecg_memory[i];
            sample_valid = 1;

            @(posedge clk);
            #1;

            if (heartbeat) begin

                detected_count = detected_count + 1;

                $fdisplay(
                    file_handle,
                    "%0d,%0f",
                    i,
                    i / 360.0
                );

                $display(
                    "Heartbeat %0d at sample %0d",
                    detected_count,
                    i
                );

            end

        end

        @(negedge clk);
        sample_valid = 0;

        $fclose(file_handle);

        $display("------------------------------------");
        $display("Total detected beats: %0d", detected_count);
        $display("RTL simulation completed successfully");
        $display("------------------------------------");

        $finish;

    end

endmodule
