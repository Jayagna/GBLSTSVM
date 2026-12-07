function [accuracy,ytest0,predicted_class,train_Time]=RF_GBLSTSVM(A,A_test,c,c3,k,k_nn,gam,imb,mew)
% RF_GBLSTSVM  Radius-aware Fuzzy GBLSTSVM (proposed model 1).
%   [accuracy,ytest0,predicted_class,train_Time] = RF_GBLSTSVM(A,A_test,c,c3,k,k_nn,gam,imb,mew)
%
%   A, A_test : training / test data, [features, label], labels +1 (minority) / -1
%   c         : penalty on the errors of both planes (c1 = c2 = c)
%   c3        : regulariser on w and b (LS-GBLSTSVM), c3/2 (|w|^2 + b^2)
%   k         : clusters used by k-means when an impure granular ball is split
%   k_nn, gam : radius-aware fuzzy weight: k_nn neighbouring balls vote, gam = sharpness
%   imb       : 1 = weight the minority (+1) balls by n_majority / n_minority, 0 = off
%   mew       : 0 = linear; > 0 = Gaussian kernel exp(-|x-z|^2 / (2 mew^2)) against the ball centres
%
%   Steps: (1) granular balls of the training data, single-point balls KEPT;
%   (2) fuzzy weight s_i of every ball from a soft vote of its k_nn nearest balls,
%   nearest by surface gap g_ij = max(0, |c_i - c_j| - r_i - r_j), vote weight
%   n_j exp(-(g_ij / g_ik)^2), s_i = (share of the ball's own class)^gam;
%   (3) the two LS-GBLSTSVM planes, s_i multiplying each ball's error term;
%   (4) a test point goes to the class of the nearer plane.
if nargin < 8, imb = 1; end
if nargin < 9, mew = 0; end
[m,n]=size(A);[m_test,n_test]=size(A_test);
x0=A(:,1:n-1);y0=A(:,n);
xtest0=A_test(:,1:n_test-1);ytest0=A_test(:,n_test);
%----------------Training-------------
tic
[Cn,Rd,Lb,Nm]=granular_balls(x0,y0,k);          % centres, radii, labels, sample counts
s=gapvote_weight(Cn,Rd,Lb,Nm,k_nn,gam);          % fuzzy weight of every ball
P=Lb==1;Q=Lb==-1;                                % +1 balls and -1 balls
if mew>0                                         % kernel: centres -> kernel values
    mew1=1/(2*mew*mew);
    X=exp(-mew1*sqdist(Cn,Cn));
else
    X=Cn;
end
H=[X(P,:) ones(sum(P),1)];G=[X(Q,:) ones(sum(Q),1)];
R1=Rd(P);R2=Rd(Q);
if imb
    w_pos=sum(Nm(Q))/max(sum(Nm(P)),1e-12);      % minority (+1) balls weighted up
else
    w_pos=1;
end
D1=w_pos*ones(sum(P),1);D2=ones(sum(Q),1);       % class weights
S1=D1.*s(P);S2=D2.*s(Q);                         % class weight x fuzzy weight (error terms)
I=eye(size(H,2));reg=c3/c;
% plane 1 close to the +1 balls, plane 2 close to the -1 balls
u1=-(G'*diag(S2)*G+(1/c)*H'*diag(D1)*H+reg*I)\(G'*diag(S2)*(1+R2));
u2=(H'*diag(S1)*H+(1/c)*G'*diag(D2)*G+reg*I)\(H'*diag(S1)*(1+R1));
train_Time=toc;
%---------------Testing---------------
if mew>0
    K=exp(-mew1*sqdist(xtest0,Cn));
else
    K=xtest0;
end
K=[K ones(size(K,1),1)];
n1=norm(u1(1:end-1));if n1<1e-12,n1=1;end
n2=norm(u2(1:end-1));if n2<1e-12,n2=1;end
preY1=abs(K*u1)/n1;preY2=abs(K*u2)/n2;
predicted_class=ones(size(K,1),1);
predicted_class(preY2-preY1<=0)=-1;              % nearer plane decides the class
err = sum(predicted_class ~= ytest0);
accuracy=(size(K,1)-err)/(size(K,1))*100;
return
end

function s=gapvote_weight(Cn,Rd,Lb,Nm,k_nn,gam)
% radius-aware vote; tied gaps (overlapping balls, gap 0) broken by centre distance, then index
nb=numel(Lb);
if nb<2, s=ones(nb,1); return; end
k_nn=min(fix(k_nn),nb-1);
D=sqrt(sqdist(Cn,Cn));
gap=max(0,D-repmat(Rd,1,nb)-repmat(Rd',nb,1));
gap(1:nb+1:end)=inf;
nn=zeros(nb,k_nn);g=zeros(nb,k_nn);
for i=1:nb
    [~,order]=sortrows([gap(i,:)' D(i,:)' (1:nb)']);
    nn(i,:)=order(1:k_nn)';g(i,:)=gap(i,nn(i,:));
end
w=Nm(nn).*exp(-(g./repmat(g(:,end)+1e-12,1,k_nn)).^2);
agree=sum(w.*(Lb(nn)==repmat(Lb,1,k_nn)),2)./(sum(w,2)+1e-12);
s=min(max(agree.^gam,1e-3),1);
end

%% ======================= local functions =======================
function [Cn, Rd, Lb, Nm] = granular_balls(x0, y0, k)
% Granular balls of the training data (gen_ball.py): split while purity < 0.985,
% impure balls split by k-means into k parts; ALL balls are kept (none deleted).
% Cached, because the main script calls this function for many (c, c3, ...)
% with the same training data and k.
persistent cache
if isempty(cache), cache = containers.Map(); end
key = sprintf('%d_%d_%d_%.17g_%.17g', size(x0,1), size(x0,2), k, sum(x0(:)), ...
    sum(x0(:) .* (1:numel(x0))') + sum(y0 .* (1:numel(y0))'));
if isKey(cache, key)
    v = cache(key); Cn = v{1}; Rd = v{2}; Lb = v{3}; Nm = v{4};
    return
end
if cache.Count > 200, cache = containers.Map(); end
n = size(x0,1);
balls = {(1:n)'};
pur = ball_purity(y0, balls{1});
i = 1;
while i <= numel(balls)
    if pur(i) < 0.985 && numel(balls{i}) > 1
        parts = split_ball(x0, balls{i}, k);
        balls{i} = parts{1}; pur(i) = ball_purity(y0, parts{1});
        for p = 2:numel(parts)
            balls{end+1} = parts{p}; pur(end+1) = ball_purity(y0, parts{p}); %#ok<AGROW>
        end
    else
        i = i + 1;
    end
end
m = numel(balls);
Cn = zeros(m, size(x0,2)); Rd = zeros(m,1); Lb = zeros(m,1); Nm = zeros(m,1);
for b = 1:m
    P = x0(balls{b},:);
    Nm(b) = size(P,1);
    Cn(b,:) = mean(P, 1);                                             % centre
    Rd(b) = mean(sqrt(sum((P - repmat(Cn(b,:), Nm(b), 1)).^2, 2)));    % radius = mean distance to centre
    labs = y0(balls{b});
    [u, first] = unique(labs, 'first');
    cnt = arrayfun(@(t) sum(labs == t), u);
    best = find(cnt == max(cnt)); [~, j] = min(first(best));
    Lb(b) = 2*(u(best(j)) == 1) - 1;                                  % majority label
end
cache(key) = {Cn, Rd, Lb, Nm};
end

function p = ball_purity(y0, idx)
labs = y0(idx);
p = max(sum(labs == 1), sum(labs ~= 1)) / numel(labs);
end

function parts = split_ball(x0, idx, k)
num = numel(idx);
P = x0(idx,:);
actual_k = min([k, size(unique(P, 'rows'), 1), num]);
if actual_k >= 2
    lab = kmeans_pp(P, actual_k);
    parts = {};
    for c = 1:actual_k
        if any(lab == c), parts{end+1} = idx(lab == c); end %#ok<AGROW>
    end
    if numel(parts) > 1, return; end
end
mid = max(1, floor(num/2));
parts = {idx(1:mid), idx(mid+1:end)};
end

function labels = kmeans_pp(X, k)
% k-means with a k-means++ start seeded with 42 at every call (as KMeans(random_state=42));
% the global random state is restored afterwards.
n = size(X,1);
saved = rand('twister'); rand('twister', 42); %#ok<RAND>
C = zeros(k, size(X,2));
C(1,:) = X(min(n, floor(rand*n)+1), :);
d2 = sum((X - repmat(C(1,:), n, 1)).^2, 2);
for j = 2:k
    if sum(d2) <= 0, p = ones(n,1)/n; else, p = d2 / sum(d2); end
    t = find(rand <= cumsum(p), 1, 'first'); if isempty(t), t = n; end
    C(j,:) = X(t,:);
    d2 = min(d2, sum((X - repmat(C(j,:), n, 1)).^2, 2));
end
rand('twister', saved); %#ok<RAND>
labels = zeros(n,1);
for it = 1:300
    [~, new] = min(sqdist(X, C), [], 2);
    if isequal(new, labels), break; end
    labels = new;
    for j = 1:k
        if any(labels == j), C(j,:) = mean(X(labels == j,:), 1); end
    end
end
end

function D = sqdist(X, Z)
D = repmat(sum(X.^2,2), 1, size(Z,1)) + repmat(sum(Z.^2,2)', size(X,1), 1) - 2*(X*Z');
D = max(D, 0);
end
