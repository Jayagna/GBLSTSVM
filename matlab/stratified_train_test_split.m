function [train, test] = stratified_train_test_split(data, test_size, seed)
% STRATIFIED_TRAIN_TEST_SPLIT  Reproducible stratified split (port of dataset_utils.py).
%   [train, test] = stratified_train_test_split(data, 0.30, seed)
%
%   Each class is split in the same proportion. The total test size is
%   ceil(test_size * n), as in scikit-learn. The random numbers differ from
%   scikit-learn's, so a given seed gives a different (but equally random)
%   split than the Python code.
if nargin < 2, test_size = 0.30; end
if nargin < 3, seed = 0; end
rand('twister', seed); %#ok<RAND>   % same generator in MATLAB and Octave
n = size(data,1);
y = data(:,end);
classes = unique(y);
n_test = ceil(test_size * n);
% share of the test rows per class, then fix rounding so the total is n_test
nc = arrayfun(@(c) sum(y==c), classes);
t = floor(nc * n_test / n);
rest = n_test - sum(t);
[~, order] = sort(nc * n_test / n - t, 'descend');
t(order(1:rest)) = t(order(1:rest)) + 1;
test_idx = [];
train_idx = [];
for i = 1:numel(classes)
    idx = find(y == classes(i));
    idx = idx(randperm(numel(idx)));
    test_idx = [test_idx; idx(1:t(i))]; %#ok<AGROW>
    train_idx = [train_idx; idx(t(i)+1:end)]; %#ok<AGROW>
end
train_idx = train_idx(randperm(numel(train_idx)));
test_idx = test_idx(randperm(numel(test_idx)));
train = data(train_idx,:);
test = data(test_idx,:);
end
