# GBLSTSVM fuzzy models in MATLAB

MATLAB version of the project's Python code (RF-GBLSTSVM, NAF-GBLSTSVM and the GBLSTSVM baselines),
written in the style of the sample `LSTSVM` code (`NonL_LSTWSVM.m` + `main_classification_NonL_LSTWSVM.m`):
one function per model with the interface `[accuracy, ytest0, predicted_class, train_Time] = MODEL(A, A_test, ...)`
and one main script with a `switch` over the datasets. It needs only base MATLAB (no toolboxes) and also
runs in GNU Octave.

## How to run

1. Open MATLAB in this folder.
2. Change the settings at the top of `main_classification_GBLSTSVM.m` if you want (models, noise levels,
   number of splits, linear or Gaussian kernel).
3. Run `main_classification_GBLSTSVM`.

Each (dataset, noise level, split, model) adds one line to `result_GBLSTSVM.txt`:

| column | meaning |
|---|---|
| `cv_acc`, `cv_bacc` | test accuracy / balanced accuracy of the setting chosen by 5-fold cross-validation on the (noisy) training part (the honest protocol) |
| `oracle_acc`, `oracle_bacc` | best test score over all settings (the "tune on the test set" protocol of the published GBLSTSVM results) |
| `k imb c1 c2 c3 k_nn gamma q` | the chosen setting (see below) |
| `time` | seconds to train and test every setting once on the full training part |

The datasets are read from `Data/` next to the script, or from `../Data/LSTSVM_benchmarks` when the folder
sits inside the GitHub repository.

To train one model with one setting (as in the sample code):

```matlab
A = load_binary_dataset('Data/sonar.txt');             % labels -> +1 (minority) / -1
[train, test] = stratified_train_test_split(A, 0.30, 0);
[train, test] = standardize_train_test(train, test);
train = make_noisy(train, 0.2, 0);                       % 20% label noise on the training part
acc = RF_GBLSTSVM(train, test, 1, 0.1, 1, 3, 10, 1)      % c, c3, imbalance, k, k_nn, gamma
acc = NAF_GBLSTSVM(train, test, 1, 1, 1, 3, 10, 1)       % c1, c2, imbalance, k, k_nn, gamma
acc = LSTSVM(train, test, 1, 1, 0, 1)                    % last argument q > 0: Gaussian kernel
```

## Files and their Python originals

| MATLAB file | Python original | what it does |
|---|---|---|
| `main_classification_GBLSTSVM.m` | `experiments/run_baselines.py`, `run_fuzzy_cv.py` | datasets, splits, noise, cross-validation, results file |
| `evaluate_split.m` | `run_baselines.run_one` | both protocols for one split |
| `all_scores.m` | `run_baselines.all_scores` | trains every setting of every model on one training set |
| `model_spec.m`, `model_configs.m` | `run_fuzzy_cv.METHODS`, `C_GRID`, `AGREE_GRID` | what each model is made of, and the settings searched |
| `RF_GBLSTSVM.m`, `NAF_GBLSTSVM.m`, `GBLSTSVM.m`, `LS_GBLSTSVM.m`, `LSTSVM.m`, `run_model.m` | `GBLSTSVM.LSTWGBSVM` | one model, one setting, in the sample code's interface |
| `solve_gb_planes.m`, `gb_decision_scores.m`, `fit_planes.m` | `GBLSTSVM.py`, `run_fuzzy_cv.fit_planes` | the two planes and the nearest-plane rule |
| `gen_ball.m`, `kmeans_simple.m`, `build_ball_sets.m`, `ball_set_from_samples.m` | `gen_ball.py`, `run_fuzzy_cv.build_ball_sets` | granular-ball generation |
| `compute_membership.m` | `fuzzy_membership.py` | all ten ball weights (none, T1 centre, T2 entropy, T4 overlap, T5 density, T7 agreement = NAF, boundary, shrunk, gapvote = RF, relative) |
| `addNoisy.m`, `make_noisy.m` | `addNoisy.py`, `noise_models.py` | uniform, boundary and asymmetric label noise |
| `load_binary_dataset.m`, `stratified_train_test_split.m`, `standardize_train_test.m`, `stratified_kfold.m` | `dataset_utils.py`, scikit-learn | data handling |
| `balanced_accuracy.m`, `rbf_kernel.m`, `sq_dist.m` | helpers | |

## Models and settings

| model | balls | fuzzy weight | solver |
|---|---|---|---|
| RF-GBLSTSVM (proposed) | all granular balls kept | radius-aware vote `gapvote` | LS-GBLSTSVM: c1 = c2 = c, regulariser c3 |
| NAF-GBLSTSVM (proposed) | all granular balls kept | neighbour agreement `agreement` (T7) | GBLSTSVM: c1, c2 |
| LS-GBLSTSVM | single-point balls deleted | none | LS-GBLSTSVM |
| GBLSTSVM | single-point balls deleted | none | GBLSTSVM |
| LSTSVM | every sample is a ball of radius 0 | none | GBLSTSVM |
| GB-keep, LS-keep, FKNN-LSTSVM | also available in `model_spec.m` | | |

| setting | meaning | values |
|---|---|---|
| `k` | clusters when an impure ball is split (k-means) | 2 to 6 (kernel: 2, 4, 6) |
| purity | a ball stops splitting at this share of its majority label | 0.985 |
| `imb` | minority class weighted by n_majority / n_minority | 0, 1 |
| `c1`, `c2` (or `c`) | penalty on each plane's errors | 10^-3 ... 10^3 |
| `c3` | regulariser on w and b (LS solver); the ridge is c3 / c | 10^-3 ... 10^3 |
| `k_nn`, `gamma` | neighbouring balls that vote, sharpness of the weight | (5, 10) x (1, 3) |
| `q` | Gaussian kernel exp(-(q / n_features) ‖x − z‖²) against the ball centres; 0 = linear | 0.25, 1, 4 |
| ridge | keeps every linear system solvable (GBLSTSVM solver) | 10^-4 |

## Checked against the Python code (GNU Octave 8.4)

The `verification/` folder holds the scripts used for the check.

* **Building blocks.** On sonar and haberman (20% noise), the granular balls (centres, radii, labels, counts),
  all ten fuzzy weights, both solvers and the kernel version match the Python results to within 1e-13.
* **Whole pipeline.** Python and MATLAB were given the same split, noise and folds on sonar, haberman and ecoli2
  at 0% and 20% noise, and every setting's CV score and test accuracy was compared: 28,819 of 29,792 settings
  are identical (difference < 1e-13), and the chosen settings and oracle scores agree. All differences are
  NAF-GBLSTSVM on haberman. That dataset has many tied neighbour distances, and NumPy's `argpartition` breaks
  those ties in an arbitrary order, while MATLAB takes the lower index.
* **What differs by design.** The random numbers do not match Python's: the 70/30 split, the noise shuffle,
  the CV folds and the k-means start (k-means++ seeded with 42 at each call, like scikit-learn's
  `random_state=42`). A given seed therefore gives a different but equally random split, so single-split
  numbers differ from the Python results files. The averages over the 10 splits should agree within the usual
  split-to-split spread. For the exact check above, both versions used a deterministic k-means start
  (`kmeans_simple(X, k, 'first')`).

Not converted: the SVM, TSVM and GBSVM baselines (which need a QP or conic solver), GBFTSVM, the ADPGBG and
GMM ball generators, the NDC generator, and the scripts that only summarise results or draw figures.

Speed: Octave needs about 10 s per (dataset, noise, split) for small datasets with all five models. MATLAB is
usually several times faster. The full linear run (35 datasets x 6 noise levels x 10 splits) is long, so start
with fewer splits or datasets.
