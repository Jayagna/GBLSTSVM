import numpy as np
class FirstKMeans:
    """deterministic Lloyd from the first k distinct rows (mirrors kmeans_simple(...,'first'))"""
    def __init__(self, n_clusters, **kw): self.k = n_clusters
    def fit(self, X):
        _, ia = np.unique(X, axis=0, return_index=True)
        C = X[np.sort(ia)[:self.k]].copy()
        lab = np.full(len(X), -1)
        for _ in range(300):
            d = (X**2).sum(1)[:, None] + (C**2).sum(1)[None, :] - 2 * X @ C.T
            new = np.argmin(np.maximum(d, 0), axis=1)
            if np.array_equal(new, lab): break
            lab = new
            for j in range(self.k):
                if np.any(lab == j): C[j] = X[lab == j].mean(0)
        self.labels_ = lab
        return self
