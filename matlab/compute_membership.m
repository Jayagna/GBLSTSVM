function s = compute_membership(name, centers, radii, labels, counts, param)
% COMPUTE_MEMBERSHIP  Ball-level fuzzy weights (MATLAB port of fuzzy_membership.py).
%   s = compute_membership(name, centers, radii, labels, counts, param)
%
%   centers (m x d) ball centres, radii (m x 1), labels (m x 1, +1/-1, +1 is
%   the minority class), counts (m x 1) samples per ball. Returns one weight
%   s_i in (0, 1] per ball, which multiplies that ball's error (slack) term:
%   a low weight lets the plane ignore the ball.
%
%   name        param          weight
%   'none'      -              1 for every ball
%   'centre'    -              T1: 1 - distance to own class centre / largest such distance
%   'entropy'   k              T2: 1 - class entropy of the k nearest balls (+1 balls keep 1)
%   'overlap'   lambda         T4: exp(-lambda * overlap with other-class balls / own radius)
%   'density'   gamma          T5: (samples per radius / class maximum)^gamma
%   'agreement' [k gamma]      T7 = NAF-GBLSTSVM: (count-weighted own-class share of the
%                              k nearest balls by centre distance)^gamma
%   'boundary'  [k gamma]      T7 discounted only when the neighbours agree with each other
%   'shrunk'    [k lambda]     T7 shrunk towards 1 by the ball's own size
%   'gapvote'   [k gamma]      RF-GBLSTSVM: neighbours = k smallest surface gaps
%                              g_ij = max(0, |c_i - c_j| - r_i - r_j); neighbour j votes
%                              with n_j * exp(-(g_ij / g_ik)^2); weight = (own-class share)^gamma
%   'relative'  [k gamma]      (E / (E + F))^gamma, F/E = mean gap to k nearest same/other-class balls
centers = double(centers); radii = double(radii(:)); labels = double(labels(:)); counts = double(counts(:));
if nargin < 6, param = []; end
switch name
    case 'none',      s = ones(numel(radii),1);
    case 'centre',    s = m_centre(centers, labels, counts);
    case 'entropy',   if isempty(param), param = 5; end;           s = m_entropy(centers, labels, counts, param);
    case 'overlap',   if isempty(param), param = 1.0; end;         s = m_overlap(centers, radii, labels, param);
    case 'density',   if isempty(param), param = 0.5; end;         s = m_density(radii, labels, counts, param);
    case 'agreement', if isempty(param), param = [10 1.0]; end;    s = m_agreement(centers, labels, counts, param, 1e-3);
    case 'boundary',  if isempty(param), param = [10 1.0]; end;    s = m_boundary(centers, labels, counts, param);
    case 'shrunk',    if isempty(param), param = [10 1.0]; end;    s = m_shrunk(centers, labels, counts, param);
    case 'gapvote',   if isempty(param), param = [10 1.0]; end;    s = m_gapvote(centers, radii, labels, counts, param);
    case 'relative',  if isempty(param), param = [5 1.0]; end;     s = m_relative(centers, radii, labels, param);
    otherwise, error('Unknown membership %s', name);
end
end

% ------------------------------------------------------------------------
function D = pair_dist(C)
D = sqrt(sq_dist(C, C));
end

function nn = nearest(D, k)
% indices of the k smallest entries of each row (diagonal already set to inf)
[~, order] = sort(D, 2);
nn = order(:, 1:k);
end

function s = m_centre(C, labels, counts)
s = ones(numel(labels),1);
for y = [-1 1]
    mk = labels == y;
    if ~any(mk), continue; end
    w = counts(mk) / sum(counts(mk));
    cc = sum(C(mk,:) .* repmat(w, 1, size(C,2)), 1);
    d = sqrt(sum((C(mk,:) - repmat(cc, sum(mk), 1)).^2, 2));
    s(mk) = 1 - d / (max(d) + 1e-6);
end
s = min(max(s, 1e-3), 1);
end

function s = m_entropy(C, labels, counts, k)
n = numel(labels); s = ones(n,1);
if n < 2, return; end
D = pair_dist(C); D(1:n+1:end) = inf;
k = min(k, n-1);
nn = nearest(D, k);
for i = 1:n
    if labels(i) == 1, continue; end
    w = counts(nn(i,:));
    p_pos = sum(w(labels(nn(i,:)) == 1)) / (sum(w) + 1e-12);
    p = [p_pos, 1 - p_pos]; p = p(p > 0);
    h = -sum(p .* log(p)) / log(2);
    s(i) = max(0.1, 1 - h);
end
end

function s = m_overlap(C, radii, labels, lam)
D = pair_dist(C);
ov = max(0, repmat(radii, 1, numel(radii)) + repmat(radii', numel(radii), 1) - D);
other = repmat(labels, 1, numel(labels)) ~= repmat(labels', numel(labels), 1);
depth = sum(ov .* other, 2) ./ (radii + 1e-6);
s = exp(-lam * depth);
end

function s = m_density(radii, labels, counts, g)
rho = counts ./ (radii + 1e-6);
s = ones(numel(radii),1);
for y = [-1 1]
    mk = labels == y;
    if any(mk), s(mk) = (rho(mk) / (max(rho(mk)) + 1e-12)).^g; end
end
s = min(max(s, 1e-3), 1);
end

function [agree, nn] = agreement_share(C, labels, counts, k)
n = numel(labels);
D = pair_dist(C); D(1:n+1:end) = inf;
nn = nearest(D, k);
w = counts(nn);
same = labels(nn) == repmat(labels, 1, k);
agree = sum(w .* same, 2) ./ (sum(w, 2) + 1e-12);
end

function s = m_agreement(C, labels, counts, param, floor_)
n = numel(labels);
if n < 2, s = ones(n,1); return; end
k = min(fix(param(1)), n-1);
agree = agreement_share(C, labels, counts, k);
s = min(max(agree .^ param(2), floor_), 1);
end

function s = m_boundary(C, labels, counts, param)
n = numel(labels);
if n < 2, s = ones(n,1); return; end
k = min(fix(param(1)), n-1);
[agree, nn] = agreement_share(C, labels, counts, k);
w = counts(nn);
nb = sum(w .* agree(nn), 2) ./ (sum(w, 2) + 1e-12);
s = min(max((1 - (1 - agree) .* nb) .^ param(2), 1e-3), 1);
end

function s = m_shrunk(C, labels, counts, param)
agree = m_agreement(C, labels, counts, [param(1) 1.0], 0);
own = max(counts - 1, 0);
s = min(max((own + param(2) * agree) ./ (own + param(2)), 1e-3), 1);
end

function s = m_gapvote(C, radii, labels, counts, param)
% RF-GBLSTSVM weight. Tied gaps (e.g. overlapping balls, gap 0) are broken by
% centre distance, then by ball index, as with TIE_BREAK = True in Python.
n = numel(labels);
if n < 2, s = ones(n,1); return; end
k = min(fix(param(1)), n-1);
D = pair_dist(C);
gap = max(0, D - repmat(radii, 1, n) - repmat(radii', n, 1));
gap(1:n+1:end) = inf;
nn = zeros(n, k); g = zeros(n, k);
for i = 1:n
    [~, order] = sortrows([gap(i,:)', D(i,:)', (1:n)']);
    nn(i,:) = order(1:k)';
    g(i,:) = gap(i, nn(i,:));
end
w = counts(nn) .* exp(-(g ./ repmat(g(:,end) + 1e-12, 1, k)).^2);
same = labels(nn) == repmat(labels, 1, k);
agree = sum(w .* same, 2) ./ (sum(w, 2) + 1e-12);
s = min(max(agree .^ param(2), 1e-3), 1);
end

function s = m_relative(C, radii, labels, param)
n = numel(labels);
if n < 2, s = ones(n,1); return; end
k = fix(param(1));
D = pair_dist(C);
gap = max(0, D - repmat(radii, 1, n) - repmat(radii', n, 1));
gap(1:n+1:end) = inf;
same = repmat(labels, 1, n) == repmat(labels', n, 1);
friend = mean_nearest(gap, same, k);
enemy = mean_nearest(gap, ~same, k);
m = enemy ./ (enemy + friend + 1e-12);
m(isnan(enemy)) = 1.0;
m(isnan(friend)) = 0.5;
m((enemy + friend) < 1e-12) = 0.5;
s = min(max(m .^ param(2), 1e-3), 1);
end

function v = mean_nearest(gap, mask, k)
G = gap; G(~mask) = inf;
G = sort(G, 2);
G = G(:, 1:min(k, size(G,2)));
ok = isfinite(G);
G(~ok) = 0;
v = sum(G, 2) ./ max(sum(ok, 2), 1);
v(~any(ok, 2)) = NaN;
end
