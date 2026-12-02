function bs = ball_set_from_samples(data)
% BALL_SET_FROM_SAMPLES  Every sample is its own ball with radius 0, which turns GBLSTSVM into LSTSVM.
n = size(data,1);
bs.centers = data(:,1:end-1);
bs.radii = zeros(n,1);
bs.labels = data(:,end);
bs.counts = ones(n,1);
bs.purity = ones(n,1);
end
