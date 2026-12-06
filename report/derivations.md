# Methods: derivations (LO3)

Draft for §6 of the technical report. Owner: Liza (W07, issue #8).

We derive the two methods our models are built from: **logistic regression** (a baseline, and one of the four W06 models) and **decision-tree splits** (the building block of the random forest and LightGBM). We check every numbered step with numbers in `src/derivation_checks.py`, which writes `learnings/tables/w07_derivation_checks.csv`.

**Notation.** One row $i$ is one region-week (decision 0003). $y_i=1$ if at least one flood was reported in that region that week, else 0. $x_i$ is the feature vector, with a leading 1 for the intercept. $n$ is the number of training rows (2015–2022). The training base rate is $\pi=\frac1n\sum_i y_i=5.74\%$ (decision 0007).

> **Every number below** comes from `python src/derivation_checks.py` on the real `table.parquet` (6,672 training region-weeks, 383 flood weeks; 15 of 15 checks pass), saved in `learnings/tables/w07_derivation_checks.csv`.

---

## 6.1 Logistic regression

### Step 1. From log-odds to a probability
We want $p_i=P(y_i=1\mid x_i)$. A linear model $x_i^T\beta$ can take any real value, but a probability must lie in $(0,1)$. So we model the **log-odds** as linear:
$$\log\frac{p_i}{1-p_i}=x_i^T\beta=z_i .$$
Solving for $p_i$ gives the sigmoid:
$$p_i=\frac{e^{z_i}}{1+e^{z_i}}=\sigma(z_i),\qquad \sigma'(z)=\sigma(z)\,(1-\sigma(z)).$$

**What a coefficient means.** If $x_j$ goes up by 1 and everything else stays the same, $z$ goes up by $\beta_j$, so the odds $p/(1-p)$ are **multiplied by $e^{\beta_j}$**.

*Flood example.* We fit $\text{logit}\,p=\beta_0+\beta_1\cdot\texttt{rain\_7d\_mm}$ on 2015–2022 (illustration only: the W05/W06 models use log-scaled, standardised features). We get $\beta_0=-3.78$ and $\beta_1=0.0315$ per mm. So **each extra 10 mm of rain in the 7 days before Monday multiplies the odds of a reported flood that week by $e^{10\times0.0315}=1.37$**, i.e. 37% higher odds. That's odds, not probability, and the effect multiplies: 50 mm multiplies the odds by $1.37^5\approx4.8$. A region-week moves from $p=2.2\%$ after a dry week (0 mm) to $p=9.9\%$ after 50 mm.

### Step 2. The likelihood
Each $y_i$ is a Bernoulli outcome: $P(y_i\mid x_i)=p_i^{y_i}(1-p_i)^{1-y_i}$. This is $p_i$ if a flood was reported and $1-p_i$ if not. Treating the rows as independent:
$$L(\beta)=\prod_{i=1}^n p_i^{y_i}(1-p_i)^{1-y_i}.$$
Maximum likelihood picks the $\beta$ that makes the floods we saw most probable.

*Caveat for our data:* neighbouring weeks in the same region aren't truly independent (one wet season produces several flood weeks). The estimate of $\beta$ is still sensible, but the textbook standard errors are too small. That's why W05 bootstraps by week to get confidence intervals instead.

### Step 3. Negative log-likelihood = log-loss
Taking logs turns the product into a sum. Flipping the sign gives a loss to minimise:
$$\text{NLL}(\beta)=-\sum_{i=1}^n\big[y_i\log p_i+(1-y_i)\log(1-p_i)\big].$$
Each row pays $-\log$ of the probability the model gave to what actually happened. If the model said 90% flood and a flood was reported, the row pays $-\log 0.9=0.11$. If it said 1% and a flood was reported, it pays $-\log 0.01=4.6$. A confident miss is expensive.

### Step 4. The gradient
Write $\log p_i=z_i-\log(1+e^{z_i})$ and $\log(1-p_i)=-\log(1+e^{z_i})$. Then
$$\text{NLL}(\beta)=\sum_i\big[\log(1+e^{z_i})-y_iz_i\big].$$
Differentiate with respect to $z_i$: $\frac{e^{z_i}}{1+e^{z_i}}-y_i=p_i-y_i$. The chain rule with $\partial z_i/\partial\beta=x_i$ gives
$$\boxed{\nabla_\beta\,\text{NLL}=\sum_i (p_i-y_i)\,x_i=X^T(p-y).}$$
Each row pushes $\beta$ in the direction of its features, in proportion to its error $p_i-y_i$. A reported flood the model scored at $p=0.05$ pushes hard, with an error of $-0.95$. *Check:* this matches a central finite difference of the NLL to within $10^{-3}$ relative error (both components).

### Step 5. The fitted model reproduces the base rate
At the optimum the gradient is zero, so $X^T(y-\hat p)=0$. The first column of $X$ is all ones, so that row reads $\sum_i\hat p_i=\sum_iy_i$, or
$$\frac1n\sum_i\hat p_i=\pi .$$
An unweighted logistic model with an intercept predicts, on average, exactly the training flood rate. *Check:* mean $\hat p=0.0574=\pi$, equal to 7 decimal places.

### Step 6. No closed form, but convex
$\beta$ sits inside $\sigma$, so setting the gradient to zero can't be solved by algebra. We solve it numerically. Differentiating again gives the Hessian
$$H=X^TWX,\qquad W=\operatorname{diag}\big(p_i(1-p_i)\big).$$
For any vector $v$, $v^THv=\sum_ip_i(1-p_i)(x_i^Tv)^2\ge0$, so $H$ is positive semi-definite and the NLL is **convex**. Any optimiser that converges (scikit-learn's L-BFGS, gradient descent $\beta\leftarrow\beta-\eta X^T(p-y)$, or Newton's method) reaches the global minimum. *Check:* both Hessian eigenvalues are positive.

### Step 7. Regularisation and separation
If some feature perfectly separates floods from non-floods in training, the NLL keeps falling as $|\beta|\to\infty$, so no maximum-likelihood estimate exists. With rare positives this can happen for region indicator columns, such as Ahafo, which has no positive week. scikit-learn adds an L2 penalty and minimises
$$\tfrac12\lVert\beta\rVert^2+C\cdot\text{NLL}(\beta),$$
which keeps $\beta$ finite and adds $\beta/C$ to the gradient. We keep the default L2 penalty and tune $C$ on 2023.

### Step 8. What class weights do to the probabilities
With weight $w_1$ on flood rows and $w_0$ on the rest, the loss becomes $-\sum_i[w_1y_i\log p_i+w_0(1-y_i)\log(1-p_i)]$, with gradient $X^T\Omega(p-y)$, where $\Omega=\operatorname{diag}(w_{y_i})$.

Take a point whose true flood probability is $q$. The expected weighted loss for a prediction $p$ is $g(p)=-[w_1q\log p+w_0(1-q)\log(1-p)]$. Setting $g'(p)=0$:
$$w_1q(1-p)=w_0(1-q)p\;\Longrightarrow\;\operatorname{logit}(p)=\operatorname{logit}(q)+\log\frac{w_1}{w_0}.$$
Weighting adds the **same constant** to every log-odds. scikit-learn's `class_weight="balanced"` sets $w_c=n/(2n_c)$, so $w_1/w_0=(1-\pi)/\pi$. With $\pi=5.74\%$ that is $16.4$, and $\log 16.4=2.80$.

What this means for us:
- The **ranking** of region-weeks changes little. Adding the same constant to every log-odds would keep the order exactly, but a linear model can't shift by a pure constant, so its coefficients move too (our check: the `rain_7d_mm` slope went from 0.0315 to 0.0357 per mm). With several features, the coefficients move by different amounts and some region-weeks can swap places. So PR-AUC and recall@3 change only a little.
- The **probabilities** are inflated. Repeating Step 5 with weights gives $\sum_iw_i(y_i-p_i)=0$. Balanced weights give each class half the total weight, so the *weighted* mean prediction is exactly 50%. *Check:* weighted mean 0.500; the plain mean is 42.8%, seven times the real 5.7% base rate.
- *Check:* the intercept shifts by 2.67, close to the predicted 2.80 but not equal. The shift is exact for a model flexible enough to fit $q$ at every point. A straight-line log-odds model can't, so the slope moves too (0.0315 → 0.0357 per mm). Subtracting 2.80 brings the mean prediction back to 6.0% (true base rate 5.7%).
- The dashboard shows probabilities to NADMO staff, and the cost-based cutoff $p>C_{FP}/(C_{FP}+C_{FN})$ assumes true probabilities. So any weighted model must be recalibrated on 2023 before display. The same holds for LightGBM's `scale_pos_weight`.

---

## 6.2 Decision-tree splits, and the forests and boosting built on them

### Step 1. What a tree does
A classification tree cuts feature space into boxes with yes/no questions (for example, "`rain_7d_mm` > 74 mm?") and predicts, in each box (leaf) $m$, the share of flood rows $\hat p_m$. That share is the leaf's maximum-likelihood estimate under the same Bernoulli model as above.

### Step 2. Greedy splitting by impurity decrease
Finding the best tree overall is computationally intractable, so CART grows it greedily. At a node $P$ it tries every feature $j$ and every cut $s$ (midpoints between sorted values). It keeps the split that most reduces impurity:
$$\Delta I=I(P)-\frac{n_L}{n_P}I(L)-\frac{n_R}{n_P}I(R).$$
For two classes with flood share $p$ in the node:
$$\text{Gini: }I=2p(1-p),\qquad\text{Entropy: }I=-p\log_2p-(1-p)\log_2(1-p),\qquad\text{Error: }I=\min(p,1-p).$$
All three are 0 for a pure node and largest at 50/50.

*Where Gini comes from:* draw two rows from the node with replacement. $2p(1-p)$ is the chance they have different labels. Equivalently, it's the expected error if we label a row at random with probability $p$. Entropy is the average log-loss when the node predicts $p$. So splitting by entropy is greedy log-likelihood maximisation, the same objective as Step 3 of 6.1.

### Step 3. Why not just use the error rate (this matters with rare floods)
Take a node of 1,000 region-weeks with 18 floods. A split sends 100 rows (15 floods) left and 900 rows (3 floods) right.
- **Error rate:** the parent predicts "no flood" and makes 18 errors. Both children still predict "no flood", with $15+3=18$ errors. **Decrease = 0.**
- **Gini:** the parent is $2(0.018)(0.982)=0.0354$. The children are $0.1\cdot2(0.15)(0.85)+0.9\cdot2(0.0033)(0.9967)=0.0315$. **Decrease = 0.0039.**

The split isolates a group with a 15% flood rate, eight times the parent's 1.8%. Gini sees that. Error rate can't, because no prediction flips. With a 5.7% positive rate, most useful splits are like this. *Check:* reproduced exactly in `derivation_checks.py`.

*Why Gini is strictly better here:* Gini and entropy are strictly concave in $p$, so any split that changes the children's flood shares lowers weighted impurity (Jensen's inequality). Error rate is piecewise linear, so it's flat whenever both children stay on the same side of 50%.

*Flood example.* On the training years, the best single Gini split on `rain_7d_mm` is at **68.2 mm**. The 309 region-weeks above it have a flood rate of **24.6%**, against 4.8% for the 6,363 below: five times higher. The best entropy split is at a different cut (21.3 mm): the two criteria weigh the children differently, so they need not agree on the threshold. Our own split search matches scikit-learn's depth-1 tree for both Gini and entropy.

### Step 4. Stopping and pruning
A fully grown tree memorises the training data. Cost-complexity pruning picks the subtree $T$ minimising
$$C_\alpha(T)=\sum_{m=1}^{|T|}n_m\,I(m)+\alpha|T| .$$
Each leaf must "pay" $\alpha$ in impurity reduction to stay. We tune $\alpha$, or `max_depth` / `min_samples_leaf`, on 2023, never by shuffled cross-validation (decision 0004).

### Step 5. Random forest: averaging decorrelated trees
One deep tree has low bias but high variance: small changes in the data change its splits. Averaging $B$ trees, each with variance $\sigma^2$ and pairwise correlation $\rho$, gives
$$\operatorname{Var}\Big(\frac1B\sum_b T_b\Big)=\rho\sigma^2+\frac{1-\rho}{B}\sigma^2 .$$
More trees shrink only the second term. To shrink the first, the random forest makes the trees **less correlated**: each tree trains on a bootstrap sample of rows and, at each split, considers only a random subset of features (`max_features`). Otherwise every tree would split first on the strongest rain window and make the same mistakes. The forest's score is the average leaf share, a ranking score that isn't well calibrated, so it is recalibrated on 2023 like the weighted logistic model.

### Step 6. Gradient boosting: trees fitted to the gradient of the log-loss
Boosting builds an additive log-odds model $F_M(x)=F_0+\nu\sum_{m=1}^Mh_m(x)$ from small trees $h_m$. With $p=\sigma(F)$ and the log-loss $L=\log(1+e^F)-yF$ from 6.1:
$$\frac{\partial L}{\partial F}=p-y,\qquad\frac{\partial^2L}{\partial F^2}=p(1-p).$$
These are the same gradient and weight as in logistic regression, Steps 4 and 6. Each round fits a tree to the **negative gradient** $y_i-p_i$, which is gradient descent in function space. Start from $F_0=\operatorname{logit}(\pi)$, the base rate in log-odds. LightGBM uses both derivatives: summing $g_i=p_i-y_i$ and $h_i=p_i(1-p_i)$ over a leaf gives $G$ and $H$, and with an L2 leaf penalty $\lambda$ the leaf value and split gain are
$$w^*=-\frac{G}{H+\lambda},\qquad\text{gain}=\frac12\Big[\frac{G_L^2}{H_L+\lambda}+\frac{G_R^2}{H_R+\lambda}-\frac{(G_L+G_R)^2}{H_L+H_R+\lambda}\Big]-\gamma .$$
So LightGBM's split rule is Step 2's impurity decrease, with impurity replaced by a second-order approximation of the log-loss. Unlike a forest, boosting overfits as trees are added, so we early-stop on 2023.

---

## How the two derivations connect
| | Logistic regression | Trees / forest / boosting |
|---|---|---|
| Probability model | Bernoulli, $p=\sigma(x^T\beta)$ | Bernoulli, $p=$ leaf share (tree) or $\sigma(F)$ (boosting) |
| Objective | log-loss over all rows | impurity per split; boosting: log-loss directly |
| Gradient | $X^T(p-y)$ | boosting fits trees to $y-p$ |
| Curvature | $X^TWX$, $W=p(1-p)$: convex | LightGBM's $H=\sum p(1-p)$ |
| Rare positives | L2 against separation | Gini/entropy, not error rate |
| Class weights | shift log-odds by $\log(w_1/w_0)$, so recalibrate | same with `scale_pos_weight` |

## Sources
ISLR §4.3 (eq. 4.2–4.5) and §8.1–8.2 · Géron, HOMLP ch. 4–7 · Friedman (2001), *Greedy function approximation: a gradient boosting machine* · Ke et al. (2017), *LightGBM* · Breiman (2001), *Random forests* · team notes in `knowledge/` (logistic-regression-derivation, decision-tree-split-derivation, class-weights-calibration-derivation, gradient-boosting-derivation).
