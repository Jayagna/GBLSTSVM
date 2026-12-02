function K = rbf_kernel(X, Z, gamma)
% RBF_KERNEL  Gaussian kernel exp(-gamma |x - z|^2) between the rows of X and of Z.
K = exp(-gamma * sq_dist(X, Z));
end
