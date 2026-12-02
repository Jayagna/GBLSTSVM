function [accuracy, ytest0, predicted_class, train_Time] = RF_GBLSTSVM(A, A_test, c, c3, use_imbalance, k, k_nn, gamma, q)
% RF_GBLSTSVM  Radius-aware fuzzy GBLSTSVM (proposed model 1).
%   LS-GBLSTSVM solver (c1 = c2 = c, regulariser c3) on ALL granular balls,
%   each ball's error term weighted by the radius-aware vote ('gapvote').
%   A, A_test: [features, label] with labels +1 / -1.
%   k: clusters per split; k_nn, gamma: fuzzy weight; q: kernel width (0 = linear).
if nargin < 9, q = 0; end
[accuracy, ytest0, predicted_class, train_Time] = run_model('RF-GBLSTSVM', A, A_test, [k use_imbalance c c c3 k_nn gamma q]);
end
