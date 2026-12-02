function [ball_set, membership, solver, param_grid] = model_spec(model)
% MODEL_SPEC  What each model is made of (the names used in the report).
%
%   ball_set   'samples' every training sample is a ball of radius 0
%              'gb'      granular balls, single-point balls deleted (GBLSTSVM)
%              'gb_all'  granular balls, all kept
%   membership fuzzy weight from compute_membership ('none' = no weight)
%   solver     'gb' GBLSTSVM solver: c1, c2 free, fixed ridge 1e-4
%              'ls' LS-GBLSTSVM solver: c1 = c2 = c, regulariser c3 (ridge c3 / c)
%   param_grid one row per value of the membership parameter (k_nn, gamma)
%
%   Python names (results files): RF-GBLSTSVM = LS-keep+gapvote, NAF-GBLSTSVM = T7-agree.
AGREE_GRID = [5 1; 5 3; 10 1; 10 3];        % (k nearest balls, gamma)
switch model
    case 'LSTSVM',       ball_set = 'samples'; membership = 'none';      solver = 'gb'; param_grid = [NaN NaN];
    case 'FKNN-LSTSVM',  ball_set = 'samples'; membership = 'agreement'; solver = 'gb'; param_grid = AGREE_GRID;
    case 'GBLSTSVM',     ball_set = 'gb';      membership = 'none';      solver = 'gb'; param_grid = [NaN NaN];
    case 'LS-GBLSTSVM',  ball_set = 'gb';      membership = 'none';      solver = 'ls'; param_grid = [NaN NaN];
    case 'GB-keep',      ball_set = 'gb_all';  membership = 'none';      solver = 'gb'; param_grid = [NaN NaN];
    case 'LS-keep',      ball_set = 'gb_all';  membership = 'none';      solver = 'ls'; param_grid = [NaN NaN];
    case 'NAF-GBLSTSVM', ball_set = 'gb_all';  membership = 'agreement'; solver = 'gb'; param_grid = AGREE_GRID;
    case 'RF-GBLSTSVM',  ball_set = 'gb_all';  membership = 'gapvote';   solver = 'ls'; param_grid = AGREE_GRID;
    otherwise, error('Unknown model %s', model);
end
end
