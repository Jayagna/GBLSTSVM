function [accuracy, ytest0, predicted_class, train_Time] = LS_GBLSTSVM(A, A_test, c, c3, use_imbalance, k, q)
% LS_GBLSTSVM  Large-scale GBLSTSVM: GBLSTSVM plus the regulariser c3/2 (|w|^2 + b^2), c1 = c2 = c.
if nargin < 7, q = 0; end
[accuracy, ytest0, predicted_class, train_Time] = run_model('LS-GBLSTSVM', A, A_test, [k use_imbalance c c c3 NaN NaN q]);
end
