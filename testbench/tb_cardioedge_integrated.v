`timescale 1ns / 1ps

module tb_cardioedge_integrated;

    reg clk = 0;
    reg rst = 1;
    reg sample_valid = 0;
    reg signed [15:0] ecg_sample = 0;

    wire heartbeat;
    wire [15:0] beat_count;
    wire [15:0] bpm;
    wire bpm_valid;
    wire low_rate_alert;
    wire high_rate_alert;

    reg [15:0] ecg_memory [0:3599];

    integer i;
    integer detected_beats = 0;
    integer current_sample = -1;
    integer output_file;

    // Instantiate complete CardioEdge system
    cardioedge_top dut (
        .clk(clk),
        .rst(rst),
        .sample_valid(sample_valid),
        .ecg_sample(ecg_sample),
        .heartbeat(heartbeat),
        .beat_count(beat_count),
        .bpm(bpm),
        .bpm_valid(bpm_valid),
        .low_rate_alert(low_rate_alert),
        .high_rate_alert(high_rate_alert)
    );

    // 100 MHz simulation clock
    always #5 clk = ~clk;
    // Monitor registered outputs after each clock edge
always @(posedge clk) begin
    #2;

    if (!rst && heartbeat === 1'b1) begin
        detected_beats = detected_beats + 1;

        $display(
            "Heartbeat %0d at sample %0d | BPM = %0d",
            detected_beats,
            current_sample,
            bpm
        );

        if (output_file != 0) begin
            $fdisplay(
                output_file,
                "%0d,%f,%0d",
                current_sample,
                current_sample / 360.0,
                bpm
            );
        end
    end
end

    initial begin
        $display("====================================");
        $display(" CARDIOEDGE FULL SYSTEM SIMULATION");
        $display("====================================");

        $readmemh("dataset/ecg_samples.mem", ecg_memory);

        output_file = $fopen(
            "results/integrated_heartbeat_results.csv", "w"
        );

        if (output_file == 0) begin
            $display("ERROR: Cannot open output CSV");
            $finish;
        end

        $fdisplay(output_file, "sample,time_seconds,bpm");

        repeat (5) @(negedge clk);
        rst = 0;

        for (i = 0; i < 3600; i = i + 1) begin
        current_sample = i;

            @(negedge clk);
            sample_valid = 1;
            ecg_sample = ecg_memory[i];

            @(posedge clk);
            #1;

            @(negedge clk);
            sample_valid = 0;

        end

        repeat (10) @(posedge clk);

        $display("------------------------------------");
        $display("Total detected beats: %0d", detected_beats);
        $display("Final beat count: %0d", beat_count);
        $display("Final BPM: %0d", bpm);
        $display("Simulation completed.");
        $display("------------------------------------");

        $fclose(output_file);
        $finish;
    end

endmodule
