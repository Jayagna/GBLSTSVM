function R = evaluate_split(models, train, test, fold, k_values, q_values, kmeans_init)
% EVALUATE_SPLIT  Both tuning protocols for one train/test split (used by the main script).
%   fold(i) = cross-validation fold of training row i (see stratified_kfold).
%   R(m).cv_acc, cv_bacc      test scores of the setting with the best mean CV balanced accuracy
%   R(m).oracle_acc, oracle_bacc  best test score over all settings
%   R(m).config               the chosen setting [k imb c1 c2 c3 k_nn gamma q]
%   R(m).cfgs, mean_cv, test_acc, test_bacc  the same for every setting (all in %)
if nargin < 7, kmeans_init = 'plusplus'; end
folds = max(fold);
cv_sum = cell(numel(models),1);
for part = 1:folds
    B_t = train(fold == part, :);          % validation part
    Data = train(fold ~= part, :);         % training part
    [~, S] = all_scores(models, Data, {B_t(:,1:end-1)}, k_values, q_values, kmeans_init);
    for m = 1:numel(models)
        ba = balanced_accuracy(B_t(:,end), S{m}{1});
        ba(any(isnan(S{m}{1}), 1)) = 0;    % setting not available on this fold scores 0
        if part == 1, cv_sum{m} = ba; else, cv_sum{m} = cv_sum{m} + ba; end
    end
end
tic
[cfgs, S] = all_scores(models, train, {test(:,1:end-1)}, k_values, q_values, kmeans_init);
time = toc;
for m = 1:numel(models)
    [te_ba, te_acc] = balanced_accuracy(test(:,end), S{m}{1});
    mean_cv = cv_sum{m} / folds;
    best = find(mean_cv > max(mean_cv) - 1e-12, 1, 'first');   % first best setting
    R(m).model = models{m}; %#ok<AGROW>
    R(m).cv_acc = 100*te_acc(best);   R(m).cv_bacc = 100*te_ba(best);
    R(m).oracle_acc = 100*max(te_acc); R(m).oracle_bacc = 100*max(te_ba);
    R(m).config = cfgs{m}(best,:);
    R(m).cfgs = cfgs{m}; R(m).mean_cv = 100*mean_cv(:);
    R(m).test_acc = 100*te_acc(:); R(m).test_bacc = 100*te_ba(:);
    R(m).time = time;
end
end
