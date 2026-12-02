function mat_exact(dir)
tr = load(fullfile(dir,'train.txt')); te = load(fullfile(dir,'test.txt')); fold = load(fullfile(dir,'fold.txt'));
models = {'RF-GBLSTSVM','NAF-GBLSTSVM','LS-GBLSTSVM','GBLSTSVM','LSTSVM'};
R = evaluate_split(models, tr, te, fold, 2:6, 0, 'first');
f = fopen(fullfile(dir,'mat_configs.txt'),'w');
for m = 1:numel(R)
  for r = 1:size(R(m).cfgs,1)
    c = R(m).cfgs(r,:);
    fprintf(f, '%s\t%.17g\t%.17g\t%.17g\t%.17g\t%.17g\t%.17g\t%.17g\t%.17g\t%.17g\t%.17g\n', R(m).model, c(1), c(2), c(3), c(4), c(5), c(6), c(7), R(m).mean_cv(r), R(m).test_acc(r), R(m).test_bacc(r));
  end
end
fclose(f);
end
