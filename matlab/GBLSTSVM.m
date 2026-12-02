function [accuracy, ytest0, predicted_class, train_Time] = GBLSTSVM(A, A_test, c1, c2, use_imbalance, k, q)
% GBLSTSVM  Granular-ball LSTSVM (Quadir & Tanveer). Single-point balls are deleted.
if nargin < 7, q = 0; end
[accuracy, ytest0, predicted_class, train_Time] = run_model('GBLSTSVM', A, A_test, [k use_imbalance c1 c2 NaN NaN NaN q]);
end
