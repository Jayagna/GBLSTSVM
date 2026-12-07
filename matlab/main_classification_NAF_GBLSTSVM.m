% main_classification_NAF_GBLSTSVM  -  Neighbour-Agreement Fuzzy GBLSTSVM (NAF-GBLSTSVM)
% Same layout as main_classification_NonL_LSTWSVM.m: for every dataset, split into
% training and test data, normalise, choose the parameters by 5-fold cross-validation
% on the training data, retrain with the best parameters and test once.
% Protocol of the report: stratified 70/30 split (seed = trial number), z-score with
% training statistics, label noise on the training part only, parameters chosen by
% the best mean balanced accuracy over the folds.
% Each result is appended to result_NAF_GBLSTSVM.txt.
clc;
clear all;
close all;
file1 = fopen('result_NAF_GBLSTSVM.txt','a+');
fprintf(file1,'%s\n',date);
fprintf(file1,'dataset\tnoise\ttrial\ttrain_size\ttest_size\taccuracy\tc1\tc2\tk\tk_nn\tgamma\timb\ttrain_time\n');
max_trial = 10;                       % number of random 70/30 splits (report: 10)
noise_levels = [0 0.05 0.1 0.15 0.2]; % share of training labels flipped (report: 0 to 20%)
mew = 0;                              % 0 = linear; > 0 = Gaussian kernel width, as in NonL_LSTWSVM

for load_file = 1:35
    %% initializing variables
    no_part = 5.;
    %% to load file
    switch load_file
       case 1
            file = 'sonar';
       case 2
            file = 'cleve';
       case 3
            file = 'heart-stat';
       case 4
            file = 'bupa or liver-disorders';
       case 5
            file = 'iono';
       case 6
            file = 'wdbc';
       case 7
            file = 'pima';
       case 8
            file = 'ger';
       case 9
            file = 'haberman';
       case 10
            file = 'transfusion';
       case 11
            file = 'vehicle2';
       case 12
            file = 'wpbc';
       case 13
            file = 'new-thyroid1';
       case 14
            file = 'ecoli2';
       case 15
            file = 'yeast3';
       case 16
            file = 'yeast-2_vs_4';
       case 17
            file = 'yeast-0-5-6-7-9_vs_4';
       case 18
            file = 'ecoli4';
       case 19
            file = 'glass4';
       case 20
            file = 'abalone9-18';
       case 21
            file = 'yeast1vs7';
       case 22
            file = 'monk2';
       case 23
            file = 'monk3';
       case 24
            file = 'ecoli-0-1_vs_5';
       case 25
            file = 'ecoli-0-1-4-6_vs_5';
       case 26
            file = 'ecoli-0-1-4-7_vs_2-3-5-6';
       case 27
            file = 'ecoli3';
       case 28
            file = 'fertility';
       case 29
            file = 'glass2';
       case 30
            file = 'glass5';
       case 31
            file = 'led7digit-0-2-4-5-6-7-8-9_vs_1';
       case 32
            file = 'vehicle 1';
       case 33
            file = 'yeast-0-2-5-6_vs_3-7-8-9';
       case 34
            file = 'yeast-0-2-5-7-9_vs_3-6-8';
       case 35
            file = 'brwisconsin';
        otherwise
            continue;
    end
%parameters
    cvs1 = [10^-3,10^-2,10^-1,10^0,10^1,10^2,10^3];     % c1
    cvs2 = [10^-3,10^-2,10^-1,10^0,10^1,10^2,10^3];     % c2
    ks   = [2,3,4,5,6];                                 % k of k-means in ball splitting
    knns = [5,10];                                      % neighbouring balls that vote
    gams = [1,3];                                       % sharpness of the fuzzy weight
    imbs = [0,1];                                       % minority-class weighting off / on

%Data file call from folder
    filename = fullfile('Data',[file '.txt']);
    A0 = load_binary_dataset(filename);   % class label: minority class +1, majority class -1

  for noise = noise_levels
  for trial = 0:max_trial-1
    % Dividing the data in training and testing (stratified 70/30) and
    % normalising with the training mean and standard deviation
    [A, A_test] = stratified_train_test_split(A0, 0.30, trial);
    [A, A_test] = standardize_train_test(A, A_test);
    A = make_noisy(A, noise, trial);      % label noise on the training data only

 %% initializing crossvalidation variables
    [lengthA,n] = size(A);
    min_err = -10^-10.;
    folds = max(2, min(no_part, min(sum(A(:,n)==1), sum(A(:,n)==-1))));  % fewer folds if the minority class is tiny
    fold = stratified_kfold(A(:,n), folds, trial);

  for C1 = 1:length(cvs1)
     for C2 = 1:length(cvs2)
       for kv = 1:length(ks)
         for kn = 1:length(knns)
           for gv = 1:length(gams)
             for iv = 1:length(imbs)
                    avgerror = 0;
                    for part = 1:folds
                   %% seprating testing and training datapoints for crossvalidation
                                B_t = A(fold == part,:);
                                Data = A(fold ~= part,:);
                   %% testing and training
                                [accuracy_with_zero,yt,yp,time] = NAF_GBLSTSVM(Data,B_t,cvs1(C1),cvs2(C2),ks(kv),knns(kn),gams(gv),imbs(iv),mew);
                                % balanced accuracy (mean of the accuracy on each class)
                                bacc = (mean(yp(yt==1)==1) + mean(yp(yt==-1)==-1))/2*100;
                                avgerror = avgerror + bacc;
                    end
           %% updating optimum parameters
           if avgerror > min_err
               min_err = avgerror;
               best = [cvs1(C1) cvs2(C2) ks(kv) knns(kn) gams(gv) imbs(iv)];
           end
             end
           end
         end
       end
     end
  end

 [accuracy,ytest,yprediction,time] = NAF_GBLSTSVM(A,A_test,best(1),best(2),best(3),best(4),best(5),best(6),mew);
 fprintf(file1,'%s\t%g\t%d\t%g\t%g\t%g\t%g\t%g\t%g\t%g\t%g\t%g\t%g\n',file,noise,trial,size(A,1),size(A_test,1),accuracy,best,time);
 fprintf('%s noise %g trial %d: accuracy %.2f\n',file,noise,trial,accuracy);
  end
  end
end
fclose(file1);
