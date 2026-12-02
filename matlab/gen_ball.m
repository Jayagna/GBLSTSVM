function B = gen_ball(data, pur, delbals, k_clusters, kmeans_init)
% GEN_BALL  Granular-ball generation (MATLAB port of gen_ball.py).
%   B = gen_ball(data)                          % pur = 0.985, delbals = 2, k = 2
%   B = gen_ball(data, pur, delbals, k_clusters)
%
%   data : training matrix [features, label], labels +1 / -1.
%   pur  : a ball is split while its purity (share of its majority label)
%          is below pur and it holds more than one sample.
%   delbals    : balls with fewer samples than this are deleted at the end
%                (2 = GBLSTSVM's deletion of single-point balls, 1 = keep all).
%   k_clusters : an impure ball is split into k parts by k-means.
%
%   B.centers (m x d), B.radii, B.labels (+1/-1), B.counts, B.purity (m x 1)
%   B.index   (n x 1): the ball each training sample ends in (0 = deleted).
%   The radius is the mean distance of the members to the centre.
if nargin < 2 || isempty(pur), pur = 0.985; end
if nargin < 3 || isempty(delbals), delbals = 2; end
if nargin < 4 || isempty(k_clusters), k_clusters = 2; end
if nargin < 5, kmeans_init = 'plusplus'; end
X = data(:,1:end-1);
y = data(:,end);
n = size(X,1);

balls = {(1:n)'};                 % each ball = row indices into data
info = ball_info(X, y, balls{1});
i = 1;
ll = 1;
while true
    if info(i).purity < pur && info(i).num > 1
        parts = split_ball(X, balls{i}, k_clusters, kmeans_init);
        if numel(parts) > 1
            balls{i} = parts{1};
            info(i) = ball_info(X, y, parts{1});
            for p = 2:numel(parts)
                balls{end+1} = parts{p}; %#ok<AGROW>
                info(end+1) = ball_info(X, y, parts{p}); %#ok<AGROW>
            end
            ll = numel(balls);
        else
            i = i + 1;
        end
    else
        i = i + 1;
    end
    if i > ll
        break
    end
end

keep = [info.num] >= delbals;
balls = balls(keep);
info = info(keep);
m = numel(balls);
B.centers = zeros(m, size(X,2));
B.radii = zeros(m,1); B.labels = zeros(m,1); B.counts = zeros(m,1); B.purity = zeros(m,1);
B.index = zeros(n,1);
for b = 1:m
    B.centers(b,:) = info(b).center;
    B.radii(b) = info(b).r;
    B.labels(b) = 2*(info(b).label == 1) - 1;
    B.counts(b) = info(b).num;
    B.purity(b) = info(b).purity;
    B.index(balls{b}) = b;
end
end

function s = ball_info(X, y, idx)
% centre, radius, majority label and purity of the ball with rows idx
P = X(idx,:);
s.num = numel(idx);
s.center = mean(P, 1);
s.r = mean(sqrt(sum((P - repmat(s.center, s.num, 1)).^2, 2)));
labs = y(idx);
[u, first] = unique(labs, 'first');
cnt = arrayfun(@(c) sum(labs == c), u);
best = find(cnt == max(cnt));
[~, j] = min(first(best));        % tie: the label seen first in the ball (as Python's Counter)
s.label = u(best(j));
s.purity = max(cnt) / s.num;
end

function parts = split_ball(X, idx, k, kmeans_init)
% split one ball into k sub-balls by k-means; halves as a fallback
num = numel(idx);
if num < 2
    parts = {idx};
    return
end
P = X(idx,:);
actual_k = min([k, size(unique(P, 'rows'), 1), num]);
if actual_k < 2
    mid = floor(num/2);
    parts = {idx(1:mid), idx(mid+1:end)};
    return
end
lab = kmeans_simple(P, actual_k, kmeans_init);
parts = {};
for c = 1:actual_k
    if any(lab == c)
        parts{end+1} = idx(lab == c); %#ok<AGROW>
    end
end
if numel(parts) > 1
    return
end
mid = max(1, floor(num/2));
parts = {idx(1:mid), idx(mid+1:end)};
end
