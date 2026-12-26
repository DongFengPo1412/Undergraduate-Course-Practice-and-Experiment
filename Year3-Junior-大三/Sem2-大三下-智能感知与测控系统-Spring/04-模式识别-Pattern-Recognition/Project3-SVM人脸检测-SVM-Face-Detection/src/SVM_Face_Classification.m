%% 1. 环境准备与路径添加
% 请确保该路径指向你解压后的 libsvm-matlab 文件夹
addpath(genpath('libsvm')); 

%% 2. 加载实验数据[cite: 1]
% 数据说明：train_data (N x 361), train_label (N x 1), test_data (420 x 361)
load('train_data.mat'); 
load('train_label.mat'); 
load('test_data.mat'); 

% 数据类型转换
train_label = double(train_label(:)); 
train_data = double(train_data); 
test_data = double(test_data); 

fprintf('--- 数据概览 ---\n');
fprintf('训练集大小: %d x %d\n', size(train_data,1), size(train_data,2));
fprintf('测试集大小: %d x %d\n', size(test_data,1), size(test_data,2));
fprintf('正样本(人脸): %d, 负样本(非人脸): %d\n', sum(train_label==1), sum(train_label==-1));

%% 3. 固定分层五折，所有参数组合使用相同的验证样本
fold_count = 5;
fold_id = zeros(size(train_label));
stream = RandStream('mt19937ar', 'Seed', 42);
for label = unique(train_label)'
    idx = find(train_label == label);
    idx = idx(randperm(stream, numel(idx)));
    fold_id(idx) = mod(0:numel(idx)-1, fold_count) + 1;
end

% 每折只从训练部分估计极值。验证值允许超出 [-1, 1]。
for k = 1:fold_count
    valid = fold_id == k;
    [folds(k).x, folds(k).x_valid] = scale_features(train_data(~valid,:), train_data(valid,:));
    folds(k).y = train_label(~valid);
    folds(k).y_valid = train_label(valid);
end

%% 4. 参数选择：网格搜索 (Grid Search) 与交叉验证
% 遵循 SVMguide.pdf 建议的指数增长序列进行参数寻优[cite: 2]
% C = 2^-5, 2^-3, ..., 2^15
% gamma = 2^-15, 2^-13, ..., 2^3
best_acc = -Inf;
best_c = 1; 
best_g = 1; 
log2c_list = -5:2:15; 
log2g_list = -15:2:3; 

fprintf('\n开始 5 折交叉验证寻找最优参数...\n'); 
for log2c = log2c_list
    for log2g = log2g_list
        c = 2^log2c; 
        g = 2^log2g; 
        cmd = sprintf('-s 0 -t 2 -c %.17g -g %.17g -q', c, g);
        correct = 0;
        for k = 1:fold_count
            fold_model = svmtrain(folds(k).y, folds(k).x, cmd);
            prediction = svmpredict(folds(k).y_valid, folds(k).x_valid, fold_model, '-q');
            correct = correct + nnz(prediction == folds(k).y_valid);
        end
        cv_acc = 100 * correct / numel(train_label);

        if cv_acc > best_acc
            best_acc = cv_acc; 
            best_c = c; 
            best_g = g; 
        end
    end
end
fprintf('\n最优参数结果: C = %f, gamma = %f, CV 准确率 = %.2f%%\n', best_c, best_g, best_acc);

%% 5. 训练最终模型并进行预测
% 使用寻优得到的最佳参数在全体训练集上进行训练[cite: 2]
[train_scaled, test_scaled] = scale_features(train_data, test_data);
final_cmd = sprintf('-s 0 -t 2 -c %.17g -g %.17g -q', best_c, best_g);
model = svmtrain(train_label, train_scaled, final_cmd); 

% 对测试集进行预测
dummy_label = zeros(size(test_scaled, 1), 1); 
[pred_label, ~, ~] = svmpredict(dummy_label, test_scaled, model, '-q'); 

fprintf('\n测试集预测完成！人脸(+1): %d, 非人脸(-1): %d\n', ...
        sum(pred_label==1), sum(pred_label==-1));

%% 6. 保存提交结果
% 格式要求：imageID (int) + " " (空格) + label (-1\1, int) + "\n"
result_file = 'task3_result.txt'; 
fid = fopen(result_file, 'w'); 
for i = 1:length(pred_label)
    fprintf(fid, '%d %d\n', i, pred_label(i)); 
end
fclose(fid); 

fprintf('结果文件已成功保存为: %s\n', result_file);

function [scaled_fit, scaled_other] = scale_features(fit_data, other_data)
    low = min(fit_data, [], 1);
    span = max(fit_data, [], 1) - low;
    span(span == 0) = 1;
    scaled_fit = 2 * (fit_data - low) ./ span - 1;
    scaled_other = 2 * (other_data - low) ./ span - 1;
end
