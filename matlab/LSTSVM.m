function [accuracy, ytest0, predicted_class, train_Time] = LSTSVM(A, A_test, c1, c2, use_imbalance, q)
% LSTSVM  Least squares twin SVM on the samples (every sample a ball of radius 0).
%   q > 0: Gaussian kernel exp(-(q / n_features) |x - z|^2) against the training samples.
if nargin < 6, q = 0; end
[accuracy, ytest0, predicted_class, train_Time] = run_model('LSTSVM', A, A_test, [0 use_imbalance c1 c2 NaN NaN NaN q]);
end
