function D = sq_dist(X, Z)
% SQ_DIST  Squared Euclidean distances between the rows of X and the rows of Z.
D = repmat(sum(X.^2, 2), 1, size(Z,1)) + repmat(sum(Z.^2, 2)', size(X,1), 1) - 2 * (X * Z');
D = max(D, 0);
end
