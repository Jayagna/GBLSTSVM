function [cfgs, S] = all_scores(models, train, Xs, k_values, q_values, kmeans_init)
% ALL_SCORES  Train every setting of every model on one training set and score
% the points in each matrix of Xs (port of run_baselines.all_scores).
%   [cfgs, S] = all_scores({'RF-GBLSTSVM','LSTSVM'}, train, {X_val}, 2:6, 0)
%   cfgs{m}    settings of model m (rows, see model_configs)
%   S{m}{x}    n_x by n_settings matrix of signed scores (> 0 means class +1);
%              a setting whose ball set lacks a class gets NaN scores.
%   The balls are generated once per k and shared by all models.
if nargin < 6, kmeans_init = 'plusplus'; end
if ischar(models), models = {models}; end
warning('off', 'all');
d = size(train,2) - 1;
cfgs = cell(numel(models),1); S = cell(numel(models),1); pidx = cell(numel(models),1);
for m = 1:numel(models)
    cfgs{m} = model_configs(models{m}, k_values, q_values);
    S{m} = cellfun(@(X) nan(size(X,1), size(cfgs{m},1)), Xs, 'UniformOutput', false);
    [~, ~, ~, pgrid] = model_spec(models{m});
    pidx{m} = zeros(size(cfgs{m},1),1);
    for p = 1:size(pgrid,1)
        same = (cfgs{m}(:,6) == pgrid(p,1) | (isnan(cfgs{m}(:,6)) & isnan(pgrid(p,1)))) & ...
               (cfgs{m}(:,7) == pgrid(p,2) | (isnan(cfgs{m}(:,7)) & isnan(pgrid(p,2))));
        pidx{m}(same) = p;
    end
end
ks = unique([0, k_values]);
for k = ks
    sets = build_ball_sets(train, k, kmeans_init);
    for m = 1:numel(models)
        [ball_set, membership, solver, pgrid] = model_spec(models{m});
        if strcmp(ball_set, 'samples') ~= (k == 0), continue; end
        bs = sets.(ball_set);
        if isempty(bs), continue; end
        % fuzzy weights, always from the balls in the input space
        W = cell(size(pgrid,1),1);
        for p = 1:size(pgrid,1)
            if strcmp(membership, 'none')
                W{p} = ones(numel(bs.labels),1);
            else
                W{p} = compute_membership(membership, bs.centers, bs.radii, bs.labels, bs.counts, pgrid(p,:));
            end
        end
        for q = q_values
            if q > 0   % kernel: centres and test points become kernel values against the centres
                g = q / d;
                bk = bs; bk.centers = rbf_kernel(bs.centers, bs.centers, g);
                Xk = cellfun(@(X) rbf_kernel(X, bs.centers, g), Xs, 'UniformOutput', false);
            else
                bk = bs; Xk = Xs;
            end
            pos = bk.labels == 1; neg = ~pos;
            H = [bk.centers(pos,:), ones(sum(pos),1)];      % +1 balls
            G = [bk.centers(neg,:), ones(sum(neg),1)];      % -1 balls
            e1R = 1 + bk.radii(pos); e2R = 1 + bk.radii(neg);
            I = eye(size(H,2));
            for imb = [0 1]
                if imb, w_pos = sum(bk.counts(neg)) / max(sum(bk.counts(pos)), 1e-12); else, w_pos = 1; end
                HPH = w_pos * (H' * H);                     % proximity terms (class weight only)
                GPG = G' * G;
                for p = 1:size(pgrid,1)
                    % the same matrices serve every c1, c2, c3 below (solve_gb_planes, rearranged)
                    G_Q2 = G' .* repmat(W{p}(neg)', size(G,2), 1);
                    H_Q1 = w_pos * (H' .* repmat(W{p}(pos)', size(H,2), 1));
                    GQG = G_Q2 * G; HQH = H_Q1 * H;
                    rhs1 = -(G_Q2 * e2R); rhs2 = H_Q1 * e1R;
                    rows = find(cfgs{m}(:,1) == k & cfgs{m}(:,8) == q & cfgs{m}(:,2) == imb & pidx{m} == p)';
                    for r = rows
                        c = cfgs{m}(r,:);
                        if strcmp(solver, 'ls'), c1 = c(3); c2 = c(3); reg = c(5) / c(3);
                        else, c1 = c(3); c2 = c(4); reg = 1e-4; end
                        z1 = (GQG + (1/c1) * HPH + reg * I) \ rhs1;
                        z2 = (HQH + (1/c2) * GPG + reg * I) \ rhs2;
                        if any(~isfinite([z1; z2])), continue; end
                        for x = 1:numel(Xs)
                            S{m}{x}(:, r) = gb_decision_scores(Xk{x}, z1(1:end-1), z1(end), z2(1:end-1), z2(end));
                        end
                    end
                end
            end
        end
    end
end
end
