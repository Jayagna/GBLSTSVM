function scores = gb_decision_scores(X, w1, b1, w2, b2)
% GB_DECISION_SCORES  Signed score d2(x) - d1(x) (port of GBLSTSVM.py).
%   d_i = |x w_i + b_i| / |w_i|. Positive means x is closer to plane 1, so the
%   predicted class is +1 when the score is > 0 (nearest-plane rule).
n1 = norm(w1); if n1 < 1e-12, n1 = 1; end
n2 = norm(w2); if n2 < 1e-12, n2 = 1; end
d1 = abs(X * w1 + b1) / n1;
d2 = abs(X * w2 + b2) / n2;
scores = d2 - d1;
end
