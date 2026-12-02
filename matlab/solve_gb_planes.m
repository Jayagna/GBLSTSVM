function [w1, b1, w2, b2] = solve_gb_planes(A, R_pos, B, R_neg, c1, c2, prox_pos, slack_pos, prox_neg, slack_neg, reg_term)
% SOLVE_GB_PLANES  The two GBLSTSVM planes with per-ball weights (port of GBLSTSVM.py).
%
%   A, R_pos : centres and radii of the +1 balls;  B, R_neg : of the -1 balls.
%   H = [A e], G = [B e], P = diag(prox_*), Q = diag(slack_*).
%   Plane 1 (close to the +1 balls):
%       (G' Q2 G + (1/c1) H' P1 H + reg I) z1 = -G' Q2 (e2 + R_neg)
%   Plane 2 (close to the -1 balls):
%       (H' Q1 H + (1/c2) G' P2 G + reg I) z2 =  H' Q1 (e1 + R_pos)
%   z = [w; b]. With P = Q = class weights this is the original GBLSTSVM; a
%   fuzzy weight multiplies Q only. reg_term = 1e-4 by default; LS-GBLSTSVM
%   uses reg_term = c3 / c (its extra regulariser c3/2 (|w|^2 + b^2)).
if nargin < 11 || isempty(reg_term), reg_term = 1e-4; end
R_pos = R_pos(:); R_neg = R_neg(:);
H = [A, ones(size(A,1),1)];
G = [B, ones(size(B,1),1)];
regI = reg_term * eye(size(H,2));
G_Q2 = G' .* repmat(slack_neg(:)', size(G,2), 1);
H_Q1 = H' .* repmat(slack_pos(:)', size(H,2), 1);
lhs1 = G_Q2 * G + (1/c1) * ((H' .* repmat(prox_pos(:)', size(H,2), 1)) * H) + regI;
z1 = -(lhs1 \ (G_Q2 * (1 + R_neg)));
lhs2 = H_Q1 * H + (1/c2) * ((G' .* repmat(prox_neg(:)', size(G,2), 1)) * G) + regI;
z2 = lhs2 \ (H_Q1 * (1 + R_pos));
w1 = z1(1:end-1); b1 = z1(end);
w2 = z2(1:end-1); b2 = z2(end);
end
