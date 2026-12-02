function cfgs = model_configs(model, k_values, q_values)
% MODEL_CONFIGS  Every setting searched for a model, one row per setting:
%   [k  imbalance  c1  c2  c3  k_nn  gamma  q]
%   k      clusters per split in ball generation (0 for sample-based models)
%   imbalance 0/1 class weighting;  c1, c2 plane penalties (GBLSTSVM solver);
%   c   = c1 = c2 and c3 regulariser (LS solver; c2 is then equal to c1);
%   k_nn, gamma  fuzzy-weight parameters (NaN when the model has none);
%   q      kernel width, gamma_kernel = q / n_features (0 = linear).
C_GRID = 10.^(-3:3);
[ball_set, ~, solver, pgrid] = model_spec(model);
if strcmp(ball_set, 'samples'), k_values = 0; end
cfgs = zeros(0, 8);
for q = q_values
    for k = k_values
        for imb = [0 1]
            for p = 1:size(pgrid,1)
                for a = C_GRID
                    for b = C_GRID
                        if strcmp(solver, 'ls')
                            cfgs(end+1,:) = [k imb a a b pgrid(p,:) q]; %#ok<AGROW>
                        else
                            cfgs(end+1,:) = [k imb a b NaN pgrid(p,:) q]; %#ok<AGROW>
                        end
                    end
                end
            end
        end
    end
end
end
