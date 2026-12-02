function oct_check(dir)
tr = load(fullfile(dir,'train.txt')); te = load(fullfile(dir,'test.txt'));
d = size(tr,2)-1;
for k = [2 3 5]
  P = load(fullfile(dir, sprintf('balls_k%d.txt', k)));
  B = gen_ball(tr, 0.985, 1, k, 'first');
  M = [B.centers B.radii B.labels B.counts];
  if ~isequal(size(M), size(P)), printf('k=%d: ball count differs %d vs %d\n', k, size(M,1), size(P,1)); continue; end
  printf('k=%d: %d balls, max diff %.2e\n', k, size(M,1), max(abs(M(:)-P(:))));
end
P = load(fullfile(dir,'balls_k3.txt'));
C = P(:,1:d); R = P(:,d+1); L = P(:,d+2); N = P(:,d+3);
names = {'none','centre','entropy','overlap','density','agreement','agreement','boundary','shrunk','gapvote','gapvote','relative'};
params = {[],[],5,1.0,0.5,[5 1],[10 3],[10 1],[5 4],[5 1],[10 3],[3 1]};
Mp = load(fullfile(dir,'memb.txt'));
for j = 1:numel(names)
  s = compute_membership(names{j}, C, R, L, N, params{j});
  printf('%-10s %-6s max diff %.2e\n', names{j}, mat2str(params{j}), max(abs(s - Mp(:,j))));
end
bs.centers = C; bs.radii = R; bs.labels = L; bs.counts = N;
memb = compute_membership('gapvote', C, R, L, N, [10 1]);
Sp = load(fullfile(dir,'scores.txt'));
cf = {{'gb',0.1,10,NaN,0},{'gb',1,1,NaN,1},{'ls',10,10,0.01,1},{'ls',0.01,0.01,100,0}};
for j = 1:4
  c = cf{j};
  if strcmp(c{1},'ls'), w = memb; else, w = ones(size(memb)); end
  [w1,b1,w2,b2] = fit_planes(bs, w, c{1}, c{2}, c{3}, c{4}, c{5});
  s = gb_decision_scores(te(:,1:end-1), w1,b1,w2,b2);
  printf('planes %s c1=%g c2=%g c3=%g imb=%d: max score diff %.2e, same predictions %d/%d\n', c{1},c{2},c{3},c{4},c{5}, max(abs(s-Sp(:,j))), sum((s>0)==(Sp(:,j)>0)), numel(s));
end
g = 1/d; bk = bs; bk.centers = rbf_kernel(C, C, g); Xk = rbf_kernel(te(:,1:end-1), C, g);
[w1,b1,w2,b2] = fit_planes(bk, memb, 'ls', 1, 1, 1, 0);
s = gb_decision_scores(Xk, w1,b1,w2,b2);
printf('kernel LS: max score diff %.2e, same predictions %d/%d\n', max(abs(s-Sp(:,5))), sum((s>0)==(Sp(:,5)>0)), numel(s));
end
