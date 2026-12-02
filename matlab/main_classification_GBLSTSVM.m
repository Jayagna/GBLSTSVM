% MAIN_CLASSIFICATION_GBLSTSVM  Runs RF-GBLSTSVM, NAF-GBLSTSVM and the GBLSTSVM
% baselines on the benchmark datasets under both tuning protocols of the report
% (MATLAB version of experiments/run_baselines.py and run_fuzzy_cv.py).
%
% For every dataset, noise level and split:
%   1. stratified 70/30 split (seed = split number), z-scored with training statistics
%   2. label noise on the training part only
%   3. 5-fold stratified cross-validation on the (noisy) training part over every
%      setting of the model (see model_configs.m), scored by balanced accuracy
%   4. the best setting is refitted on the whole training part and tested once
%      -> cv_acc, cv_bacc ("honest" protocol)
%   5. the best test score over all settings -> oracle_acc, oracle_bacc
%      (the "tune on the test set" protocol of the published GBLSTSVM results)
% One line per (dataset, noise, split, model) is appended to result_GBLSTSVM.txt.
clc;
clear all;
close all;

%% ---------------- settings (change here) ----------------
models = {'RF-GBLSTSVM', 'NAF-GBLSTSVM', 'LS-GBLSTSVM', 'GBLSTSVM', 'LSTSVM'};
noise_levels = [0 0.05 0.1 0.15 0.2 0.3];   % share of training labels flipped
noise_kind = 'uniform';                     % 'uniform', 'boundary' or 'asymmetric'
max_trial = 10;                             % number of random splits (seeds 0..max_trial-1)
no_part = 5;                                % folds of the cross-validation
use_kernel = false;                         % true: Gaussian kernel, q in {0.25, 1, 4}
if use_kernel
    k_values = [2 4 6];                     % clusters per split in ball generation
    q_values = [0.25 1 4];                  % kernel width, gamma = q / n_features
else
    k_values = 2:6;
    q_values = 0;                           % 0 = linear
end

here = fileparts(mfilename('fullpath'));
if isempty(here), here = pwd; end
addpath(here);
data_dir = fullfile(here, 'Data');                          % datasets next to this file
if ~exist(data_dir, 'dir')                                  % or the repository's data folder
    data_dir = fullfile(here, '..', 'Data', 'LSTSVM_benchmarks');
end

file1 = fopen(fullfile(here, 'result_GBLSTSVM.txt'), 'a+');
fprintf(file1, '%s\n', date);
fprintf(file1, 'dataset\tnoise\tsplit\tmodel\ttrain_size\ttest_size\tcv_acc\tcv_bacc\toracle_acc\toracle_bacc\tk\timb\tc1\tc2\tc3\tk_nn\tgamma\tq\ttime\n');

for load_file = 1:35
    %% to load file
    switch load_file
        case 1,  file = 'sonar';
        case 2,  file = 'cleve';
        case 3,  file = 'heart-stat';
        case 4,  file = 'bupa or liver-disorders';
        case 5,  file = 'iono';
        case 6,  file = 'wdbc';
        case 7,  file = 'pima';
        case 8,  file = 'ger';
        case 9,  file = 'haberman';
        case 10, file = 'transfusion';
        case 11, file = 'vehicle2';
        case 12, file = 'wpbc';
        case 13, file = 'new-thyroid1';
        case 14, file = 'ecoli2';
        case 15, file = 'yeast3';
        case 16, file = 'yeast-2_vs_4';
        case 17, file = 'yeast-0-5-6-7-9_vs_4';
        case 18, file = 'ecoli4';
        case 19, file = 'glass4';
        case 20, file = 'abalone9-18';
        case 21, file = 'yeast1vs7';
        case 22, file = 'monk2';
        case 23, file = 'monk3';
        case 24, file = 'ecoli-0-1_vs_5';
        case 25, file = 'ecoli-0-1-4-6_vs_5';
        case 26, file = 'ecoli-0-1-4-7_vs_2-3-5-6';
        case 27, file = 'ecoli3';
        case 28, file = 'fertility';
        case 29, file = 'glass2';
        case 30, file = 'glass5';
        case 31, file = 'led7digit-0-2-4-5-6-7-8-9_vs_1';
        case 32, file = 'vehicle 1';
        case 33, file = 'yeast-0-2-5-6_vs_3-7-8-9';
        case 34, file = 'yeast-0-2-5-7-9_vs_3-6-8';
        case 35, file = 'brwisconsin';
        otherwise
            continue;
    end
    % labels become +1 (minority class) and -1 (majority class)
    A_all = load_binary_dataset(fullfile(data_dir, [file '.txt']));

    for noise = noise_levels
        for trial = 0:max_trial-1
            %% split, normalise, add noise
            [train, test] = stratified_train_test_split(A_all, 0.30, trial);
            [train, test] = standardize_train_test(train, test);
            train = make_noisy(train, noise, trial, noise_kind);
            y1 = train(:,end);
            n_min = min(sum(y1 == 1), sum(y1 == -1));
            folds = max(2, min(no_part, n_min));
            fold = stratified_kfold(y1, folds, trial);

            %% cross-validation over every setting, refit, test (evaluate_split.m)
            R = evaluate_split(models, train, test, fold, k_values, q_values);
            for m = 1:numel(models)
                fprintf(file1, '%s\t%g\t%d\t%s\t%d\t%d\t%.4f\t%.4f\t%.4f\t%.4f\t%g\t%g\t%g\t%g\t%g\t%g\t%g\t%g\t%.3f\n', ...
                    file, noise, trial, models{m}, size(train,1), size(test,1), ...
                    R(m).cv_acc, R(m).cv_bacc, R(m).oracle_acc, R(m).oracle_bacc, R(m).config, R(m).time);
                fprintf('%s noise %g split %d %s: cv acc %.2f, oracle acc %.2f\n', ...
                    file, noise, trial, models{m}, R(m).cv_acc, R(m).oracle_acc);
            end
        end
    end
end
fclose(file1);
