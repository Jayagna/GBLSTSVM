function [data, meta] = load_binary_dataset(file_path, minority_positive)
% LOAD_BINARY_DATASET  Load a numeric two-class dataset (MATLAB port of dataset_utils.py).
%   [data, meta] = load_binary_dataset(file_path)
%   [data, meta] = load_binary_dataset(file_path, minority_positive)
%
%   The last column is the class label. Labels become +1 / -1. By default the
%   smaller class becomes +1, because the class-imbalance weight in GBLSTSVM
%   treats +1 as the minority class. Files may be separated by spaces, tabs or commas.
if nargin < 2
    minority_positive = true;
end
data = load(file_path);          % works for whitespace and comma separated text files
if isvector(data)
    data = data(:)';
end
if size(data,2) < 2
    error('%s: expected at least one feature and one label column', file_path);
end
if any(~isfinite(data(:)))
    error('%s: contains NaN or infinite values', file_path);
end
labels = data(:,end);
u = unique(labels);
if numel(u) ~= 2
    error('%s: expected exactly two label values in the last column', file_path);
end
counts = [sum(labels==u(1)), sum(labels==u(2))];
if minority_positive && counts(1) ~= counts(2)
    [~, i] = min(counts);
    positive_label = u(i);
elseif any(u == 1)
    positive_label = 1;
else
    positive_label = u(end);
end
negative_label = u(u ~= positive_label);
data(:,end) = 2*(labels == positive_label) - 1;

meta.path = file_path;
meta.samples = size(data,1);
meta.features = size(data,2) - 1;
meta.original_labels = u';
meta.original_counts = counts;
meta.positive_original_label = positive_label;
meta.negative_original_label = negative_label;
meta.positive_count = sum(data(:,end) == 1);
meta.negative_count = sum(data(:,end) == -1);
end
