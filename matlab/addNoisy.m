function new = addNoisy(data, pre)
% ADDNOISY  Uniform label noise (port of addNoisy.py, recreat_data).
%   new = addNoisy(data, rate)
%
%   int(n * rate) labels are flipped in total, spread over the classes in
%   proportion to their size. In each class the first rows (in the current
%   row order) get the other class's label; the classes are then stacked and
%   the rows shuffled. Call rand('twister', seed) first for a fixed result.
[numSamples, numAttribute] = size(data);
samNums = fix(numSamples * pre);
y = data(:, numAttribute);
% classes in order of first appearance (as Python's Counter)
[~, first] = unique(y, 'first');
k_list = y(sort(first));
v_list = arrayfun(@(c) sum(y==c), k_list);
blocks = cell(numel(k_list),1);
for i = 1:numel(k_list)
    block = data(y == k_list(i), :);
    samNumsi = fix(samNums * (v_list(i) / numSamples));
    temp_k = k_list; temp_k(i) = [];
    temp_v = v_list; temp_v(i) = [];
    k = 0;
    for j = 1:numel(temp_k)
        samNumsij = fix(samNumsi * (temp_v(j) / sum(temp_v)));
        for l = k:samNumsij-1
            block(l+1, numAttribute) = temp_k(j);
            k = k + 1;
        end
    end
    blocks{i} = block;
end
new = vertcat(blocks{:});
new = new(randperm(size(new,1)), :);
end
