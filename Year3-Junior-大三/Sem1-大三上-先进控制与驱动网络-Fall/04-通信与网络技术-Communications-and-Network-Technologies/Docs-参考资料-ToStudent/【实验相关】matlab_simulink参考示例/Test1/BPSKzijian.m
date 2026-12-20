% Use the adjacent T14 example (EbN0 input, ErrorVec output).
model = 'T14_Sim_BPSK_5';
load_system(fullfile(fileparts(mfilename('fullpath')), [model '.slx']));
EbN0_all = -10:2:10;
ber_sim = zeros(size(EbN0_all));
for i = 1:numel(EbN0_all)
    in = Simulink.SimulationInput(model);
    in = in.setVariable('EbN0', EbN0_all(i));
    % Some versions of Error Rate Calculation write directly to the workspace.
    clear ErrorVec
    out = sim(in);
    if ismember('ErrorVec', who(out))
        ErrorVec = out.ErrorVec;
    end
    ber_sim(i) = ErrorVec(1);
end
ber_theory = 1/2*erfc(sqrt(10.^(EbN0_all/10))); % AWGN信道下BPSK理论误码率
semilogy(EbN0_all, ber_sim, '-ko', EbN0_all, ber_theory, '-k*');
grid on;
title('BPSK 调制信号在AWGN 信道下的性能');
xlabel('Eb/N0'); ylabel('误比特率');
legend('仿真误比特率', '理论误比特率');