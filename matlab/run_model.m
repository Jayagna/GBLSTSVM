function [accuracy, ytest0, predicted_class, train_Time, details] = run_model(model, A, A_test, cfg)
% RUN_MODEL  Train one model with one setting and test it (same outputs as NonL_LSTWSVM.m).
%   [accuracy, ytest0, predicted_class, train_Time] = run_model(model, A, A_test, cfg)
%   A, A_test : [features, label], labels +1 / -1
%   cfg       : [k imbalance c1 c2 c3 k_nn gamma q] as in model_configs
%   accuracy in %, details.balanced_accuracy in %, details.scores, details.n_balls.
tic
[ball_set, membership, solver] = model_spec(model);
k = cfg(1); if strcmp(ball_set, 'samples'), k = 0; end
sets = build_ball_sets(A, k);
bs = sets.(ball_set);
if isempty(bs), error('%s: the training balls hold only one class', model); end
if strcmp(membership, 'none')
    memb = ones(numel(bs.labels),1);
else
    memb = compute_membership(membership, bs.centers, bs.radii, bs.labels, bs.counts, cfg(6:7));
end
xtest0 = A_test(:,1:end-1); ytest0 = A_test(:,end);
q = cfg(8);
if q > 0
    g = q / (size(A,2) - 1);
    Xt = rbf_kernel(xtest0, bs.centers, g);
    bs.centers = rbf_kernel(bs.centers, bs.centers, g);
else
    Xt = xtest0;
end
[w1, b1, w2, b2] = fit_planes(bs, memb, solver, cfg(3), cfg(4), cfg(5), cfg(2));
train_Time = toc;
scores = gb_decision_scores(Xt, w1, b1, w2, b2);
predicted_class = 2*(scores > 0) - 1;
accuracy = 100 * mean(predicted_class == ytest0);
details.balanced_accuracy = 100 * balanced_accuracy(ytest0, scores);
details.scores = scores;
details.n_balls = numel(bs.labels);
details.membership = memb;
end
