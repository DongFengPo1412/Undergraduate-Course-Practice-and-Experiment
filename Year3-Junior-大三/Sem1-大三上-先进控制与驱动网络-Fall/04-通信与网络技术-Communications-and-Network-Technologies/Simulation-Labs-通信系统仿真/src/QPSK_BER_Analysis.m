% QPSK symbol error rate (SER). One complex sample per symbol.
model = 'QPSK_Carrier_Transmission_Sim';
load_system(fullfile(fileparts(mfilename('fullpath')), [model '.slx']));
channel = [model sprintf('/AWGN\nChannel\nEb//N0=0dB')];
EsN0_all = -10:2:10;
ser_sim = zeros(size(EsN0_all));
for i = 1:numel(EsN0_all)
    % The saved block uses SNR mode. Override its active field for this run only.
    in = Simulink.SimulationInput(model);
    in = in.setBlockParameter(channel, 'SNRdB', num2str(EsN0_all(i)));
    % Skip display-only sinks during the batch sweep. Keep the saved model intact.
    for block = {'Constellation Diagram', 'Constellation Diagram1', 'Scope1'}
        in = in.setBlockParameter([model '/' block{1}], 'Commented', 'on');
    end
    % Some versions of Error Rate Calculation write directly to the workspace.
    clear ErrorVec
    out = sim(in);
    if ismember('ErrorVec', who(out))
        ErrorVec = out.ErrorVec;
    end
    ser_sim(i) = ErrorVec(1);
end
snr = 10.^(EsN0_all/10); % 信噪比转为线性值
ser_theory = erfc(sqrt(snr/2)).*(1 - erfc(sqrt(snr/2))/4); % AWGN 信道下 QPSK 理论误符号率
semilogy(EsN0_all,ser_sim,'-ko',EsN0_all,ser_theory,'-k*');
grid on;
title('QPSK 调制信号在 AWGN 信道下的性能');
xlabel('Es/N0'); ylabel('误符号率');
legend('仿真误符号率','理论误符号率');