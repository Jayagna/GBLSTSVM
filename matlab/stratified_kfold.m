function fold = stratified_kfold(y, n_folds, seed)
% STRATIFIED_KFOLD  Fold number (1..n_folds) of every sample, each class spread
% evenly over the folds after a seeded shuffle (as scikit-learn's StratifiedKFold
% with shuffle=True; the random numbers differ from Python's).
rand('twister', seed + 1000); %#ok<RAND>
y = y(:);
fold = zeros(numel(y),1);
offset = 0;
for c = unique(y)'
    idx = find(y == c);
    idx = idx(randperm(numel(idx)));
    fold(idx) = mod((0:numel(idx)-1)' + offset, n_folds) + 1;
    offset = offset + numel(idx);
end
end
