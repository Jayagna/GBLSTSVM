function out = make_noisy(train, rate, seed, kind)
% MAKE_NOISY  Label noise on the training part (port of noise_models.py).
%   out = make_noisy(train, rate, seed)            % uniform (addNoisy)
%   out = make_noisy(train, rate, seed, kind)
%
%   kind = 'uniform'    a share `rate` of all samples flipped, per class in
%                       proportion to its size (the noise of the GBLSTSVM paper)
%          'boundary'   same number of flips per class, but a sample is picked
%                       with probability ~ exp(-d / s): d = distance to the
%                       nearest sample of the other class, s = 0.5 * median d
%                       of its class. Borderline samples are flipped more often.
%          'asymmetric' a share `rate` of the majority class relabelled as the
%                       minority class; the minority class is untouched.
if nargin < 4 || isempty(kind), kind = 'uniform'; end
if rate <= 0
    out = train;
    return
end
rand('twister', seed); %#ok<RAND>
switch kind
    case 'uniform'
        out = addNoisy(train, rate);
        return
    case {'boundary', 'asymmetric'}
        mask = flipped_mask(train, rate, kind);
    otherwise
        error('unknown noise type %s', kind);
end
out = train;
classes = unique(train(:,end));
y = train(:,end);
out(mask & y == classes(1), end) = classes(end);
out(mask & y == classes(end), end) = classes(1);
end

function mask = flipped_mask(train, rate, kind)
X = train(:,1:end-1); y = train(:,end);
n = numel(y);
mask = false(n,1);
classes = unique(y);
counts = arrayfun(@(c) sum(y==c), classes);
BOUNDARY_SCALE = 0.5;
if strcmp(kind, 'boundary')
    total = fix(n * rate);
    d = nearest_enemy_distance(X, y);
    for i = 1:numel(classes)
        idx = find(y == classes(i));
        n_flip = min(fix(total * counts(i) / n), numel(idx));
        if n_flip == 0, continue; end
        dc = d(idx);
        fin = isfinite(dc);
        if any(fin), s = median(dc(fin)); else, s = 1; end
        p = exp(-dc / max(BOUNDARY_SCALE * s, 1e-12));
        mask(idx(weighted_sample(p, n_flip))) = true;
    end
else  % asymmetric
    [~, imax] = max(counts);
    idx = find(y == classes(imax));
    n_flip = fix(numel(idx) * rate);
    idx = idx(randperm(numel(idx)));
    mask(idx(1:n_flip)) = true;
end
end

function d = nearest_enemy_distance(X, y)
d = zeros(numel(y),1);
for c = unique(y)'
    own = y == c; other = ~own;
    if ~any(other), d(own) = inf; continue; end
    D = sq_dist(X(own,:), X(other,:));
    d(own) = sqrt(max(min(D, [], 2), 0));
end
end

function pick = weighted_sample(p, m)
% m indices drawn without replacement with probability proportional to p
p = p(:); pick = zeros(m,1); avail = true(size(p));
for t = 1:m
    q = p .* avail; q = q / sum(q);
    j = find(rand <= cumsum(q), 1, 'first');
    if isempty(j), j = find(avail, 1, 'last'); end
    pick(t) = j; avail(j) = false;
end
end
