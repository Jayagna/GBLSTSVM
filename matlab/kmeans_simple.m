function labels = kmeans_simple(X, k, init)
% KMEANS_SIMPLE  Plain k-means (Lloyd), so that no toolbox is needed.
%   labels = kmeans_simple(X, k)            % k-means++ start, seed 42 every call
%   labels = kmeans_simple(X, k, 'first')   % start from the first k distinct rows
%
%   Stands in for scikit-learn's KMeans(n_clusters=k, random_state=42, n_init=1)
%   in gen_ball.py. Like that call it is deterministic for a given input, but
%   the random start differs from scikit-learn's, so the clusters (and hence
%   the granular balls) can differ slightly from the Python run.
%   The global random state is saved and restored, so calling this function
%   does not change the noise or the cross-validation folds.
if nargin < 3, init = 'plusplus'; end
n = size(X,1);
if strcmp(init, 'first')
    [~, ia] = unique(X, 'rows', 'first');
    ia = sort(ia);
    C = X(ia(1:k), :);
else
    saved = rand('twister'); %#ok<RAND>
    rand('twister', 42); %#ok<RAND>
    C = zeros(k, size(X,2));
    C(1,:) = X(min(n, floor(rand*n)+1), :);
    d2 = sum((X - repmat(C(1,:), n, 1)).^2, 2);
    for j = 2:k
        if sum(d2) <= 0
            p = ones(n,1)/n;
        else
            p = d2 / sum(d2);
        end
        idx = find(rand <= cumsum(p), 1, 'first');
        if isempty(idx), idx = n; end
        C(j,:) = X(idx,:);
        d2 = min(d2, sum((X - repmat(C(j,:), n, 1)).^2, 2));
    end
    rand('twister', saved); %#ok<RAND>
end
labels = zeros(n,1);
for it = 1:300
    [~, new] = min(sq_dist(X, C), [], 2);
    if isequal(new, labels), break; end
    labels = new;
    for j = 1:k
        if any(labels == j)
            C(j,:) = mean(X(labels == j, :), 1);
        end
    end
end
end
