function sets = build_ball_sets(train, k, kmeans_init)
% BUILD_BALL_SETS  The ball sets of one training set for one k (port of run_fuzzy_cv.py).
%   sets.gb      granular balls without single-point balls (as GBLSTSVM)
%   sets.gb_all  all granular balls
%   sets.samples every sample a ball of radius 0 (LSTSVM)
%   A set that lacks one of the two classes is returned as [].
if nargin < 3, kmeans_init = 'plusplus'; end
sets.samples = ball_set_from_samples(train);
if k > 0
    all_balls = gen_ball(train, 0.985, 1, k, kmeans_init);
    keep = all_balls.counts >= 2;
    gb.centers = all_balls.centers(keep,:);
    gb.radii = all_balls.radii(keep); gb.labels = all_balls.labels(keep);
    gb.counts = all_balls.counts(keep); gb.purity = all_balls.purity(keep);
    sets.gb_all = rmfield(all_balls, 'index');
    sets.gb = gb;
else
    sets.gb_all = []; sets.gb = [];
end
for f = {'samples', 'gb', 'gb_all'}
    bs = sets.(f{1});
    if ~isempty(bs) && ~(any(bs.labels == 1) && any(bs.labels == -1))
        sets.(f{1}) = [];
    end
end
end
