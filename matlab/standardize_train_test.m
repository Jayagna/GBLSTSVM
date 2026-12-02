function [train, test] = standardize_train_test(train, test)
% STANDARDIZE_TRAIN_TEST  Z-score the features with training statistics only
% (port of dataset_utils.py). The label column is left unchanged.
mu = mean(train(:,1:end-1), 1);
sd = std(train(:,1:end-1), 1, 1);      % population std, as numpy's default
sd(sd < 1e-12) = 1;
train(:,1:end-1) = (train(:,1:end-1) - repmat(mu, size(train,1), 1)) ./ repmat(sd, size(train,1), 1);
test(:,1:end-1)  = (test(:,1:end-1)  - repmat(mu, size(test,1), 1))  ./ repmat(sd, size(test,1), 1);
end
