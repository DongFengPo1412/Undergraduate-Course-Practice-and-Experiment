% CRC-8 over 16-bit frames. Use the BER of 16-QAM for the binary channel.
model = 'CRC_Error_Control_Sim';
load_system(fullfile(fileparts(mfilename('fullpath')), [model '.slx']));
EbNo = 0:2:10;
ber = berawgn(EbNo, 'qam', 16);
pmissed = zeros(size(EbNo));
for ii = 1:numel(EbNo)
    in = Simulink.SimulationInput(model);
    in = in.setVariable('BIT', 16);
    in = in.setVariable('BER', ber(ii));
    out = sim(in);
    missed = out.MissedFrame;
    pmissed(ii) = missed(end) / numel(missed);
end
semilogy(EbNo, pmissed, '-ko');
title('Simulink CRC-8 检错性能')
xlabel('Eb/No');ylabel('漏检概率')
grid on;
