function [accuracy, ytest0, predicted_class, train_Time] = NAF_GBLSTSVM(A, A_test, c1, c2, use_imbalance, k, k_nn, gamma, q)
% NAF_GBLSTSVM  Neighbour-agreement fuzzy GBLSTSVM (proposed model 2).
%   GBLSTSVM solver (c1, c2) on ALL granular balls, each ball's error term
%   weighted by the count-weighted share of its own class among its k_nn
%   nearest balls, raised to gamma ('agreement', T7).
if nargin < 9, q = 0; end
[accuracy, ytest0, predicted_class, train_Time] = run_model('NAF-GBLSTSVM', A, A_test, [k use_imbalance c1 c2 NaN k_nn gamma q]);
end
