function [ba, acc] = balanced_accuracy(y, scores)
% BALANCED_ACCURACY  (sensitivity + specificity) / 2 and plain accuracy, both in [0, 1],
% for each column of scores (prediction +1 when the score is > 0). NaN scores count as wrong.
y = y(:);
pred = 2*(scores > 0) - 1;
pred(isnan(scores)) = 0;
pos = y == 1; neg = ~pos;
Y = repmat(y, 1, size(scores,2));
correct = pred == Y;
if any(pos), sens = mean(correct(pos,:), 1); else, sens = zeros(1, size(scores,2)); end
if any(neg), spec = mean(correct(neg,:), 1); else, spec = zeros(1, size(scores,2)); end
ba = (sens + spec) / 2;
acc = mean(correct, 1);
end
