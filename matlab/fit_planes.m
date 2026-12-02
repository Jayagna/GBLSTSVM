function [w1, b1, w2, b2] = fit_planes(bs, memb, solver, c1, c2, c3, use_imbalance)
% FIT_PLANES  Train GBLSTSVM-type planes on one ball set (port of run_fuzzy_cv.fit_planes
% and run_baselines.lsgb_scores).
%   solver 'gb': GBLSTSVM, penalties c1, c2, ridge 1e-4 (c3 unused)
%   solver 'ls': LS-GBLSTSVM, c1 = c2 = c (pass c as c1), regulariser c3 -> ridge c3 / c
%   use_imbalance: the +1 (minority) balls are weighted by n_majority / n_minority
%   memb: fuzzy weight per ball; it multiplies the error (slack) term only.
pos = bs.labels == 1;
neg = ~pos;
if use_imbalance
    w_pos = sum(bs.counts(neg)) / max(sum(bs.counts(pos)), 1e-12);
else
    w_pos = 1;
end
w1 = w_pos * ones(sum(pos),1);
w2 = ones(sum(neg),1);
if strcmp(solver, 'ls')
    c2 = c1; reg = c3 / c1;
else
    reg = 1e-4;
end
[w1, b1, w2, b2] = solve_gb_planes(bs.centers(pos,:), bs.radii(pos), bs.centers(neg,:), bs.radii(neg), ...
    c1, c2, w1, w1 .* memb(pos), w2, w2 .* memb(neg), reg);
end
