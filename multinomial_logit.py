import numpy as np
import pandas as pd
from scipy import stats

def multinomial_logit_full_design(X, Y, w, cluster, stratum, max_iter=100, tol=1e-9):
    """
    X: (n,k) design matrix with intercept
    Y: (n, L-1) one-hot indicators for non-reference categories (all-zero row = reference)
    w: (n,) weights
    Returns: Beta (L-1, k), Cov ((L-1)*k, (L-1)*k) full design-based sandwich covariance,
             plus diagnostics.
    """
    X = np.asarray(X, dtype=float)
    Y = np.asarray(Y, dtype=float)
    w = np.asarray(w, dtype=float)
    n, k = X.shape
    Lm1 = Y.shape[1]
    Beta = np.zeros((Lm1, k))  # (Lm1, k)

    for it in range(max_iter):
        Eta = X @ Beta.T  # (n, Lm1)
        Eta = np.clip(Eta, -30, 30)
        expEta = np.exp(Eta)
        denom = 1.0 + expEta.sum(axis=1, keepdims=True)  # (n,1)
        P = expEta / denom  # (n, Lm1) probs for non-reference cats

        # gradient: stacked (Lm1*k,)
        grad = np.zeros((Lm1, k))
        for j in range(Lm1):
            grad[j] = X.T @ (w * (Y[:, j] - P[:, j]))
        grad_stack = grad.reshape(-1)

        # Hessian (information) block matrix (Lm1*k, Lm1*k)
        H = np.zeros((Lm1 * k, Lm1 * k))
        for j in range(Lm1):
            for l in range(Lm1):
                if j == l:
                    wjl = w * P[:, j] * (1 - P[:, j])
                else:
                    wjl = -w * P[:, j] * P[:, l]
                block = (X * wjl[:, None]).T @ X
                H[j*k:(j+1)*k, l*k:(l+1)*k] = block

        try:
            delta = np.linalg.solve(H, grad_stack)
        except np.linalg.LinAlgError:
            delta = np.linalg.lstsq(H, grad_stack, rcond=None)[0]
        Beta_new = Beta + delta.reshape(Lm1, k)
        if np.max(np.abs(delta)) < tol:
            Beta = Beta_new
            break
        Beta = Beta_new

    # final quantities
    Eta = np.clip(X @ Beta.T, -30, 30)
    expEta = np.exp(Eta)
    denom = 1.0 + expEta.sum(axis=1, keepdims=True)
    P = expEta / denom

    H = np.zeros((Lm1 * k, Lm1 * k))
    for j in range(Lm1):
        for l in range(Lm1):
            if j == l:
                wjl = w * P[:, j] * (1 - P[:, j])
            else:
                wjl = -w * P[:, j] * P[:, l]
            block = (X * wjl[:, None]).T @ X
            H[j*k:(j+1)*k, l*k:(l+1)*k] = block
    bread = np.linalg.inv(H)

    # per-observation stacked score contributions (n, Lm1*k)
    score_i = np.zeros((n, Lm1 * k))
    for j in range(Lm1):
        score_i[:, j*k:(j+1)*k] = X * (w * (Y[:, j] - P[:, j]))[:, None]

    dfsc = pd.DataFrame(score_i)
    dfsc['cluster'] = cluster
    dfsc['stratum'] = stratum
    cluster_sums = dfsc.groupby(['stratum', 'cluster']).sum().reset_index()
    kcols = [c for c in cluster_sums.columns if c not in ('stratum', 'cluster')]

    meat = np.zeros((Lm1 * k, Lm1 * k))
    grand_mean = cluster_sums[kcols].values.mean(axis=0)
    n_singleton = 0
    n_strata = 0
    for stratum_id, g in cluster_sums.groupby('stratum'):
        n_strata += 1
        Z = g[kcols].values
        n_h = Z.shape[0]
        if n_h == 1:
            n_singleton += 1
            dev = Z - grand_mean
            meat += dev.T @ dev
        else:
            zbar = Z.mean(axis=0)
            dev = Z - zbar
            meat += (n_h / (n_h - 1)) * (dev.T @ dev)

    Cov = bread @ meat @ bread
    n_clusters = cluster_sums.shape[0]
    return Beta, Cov, n, n_clusters, n_strata, n_singleton


def or_table(Beta_row, Cov_block, names):
    se = np.sqrt(np.diag(Cov_block))
    z = Beta_row / se
    p = 2 * (1 - stats.norm.cdf(np.abs(z)))
    OR = np.exp(Beta_row)
    lo = np.exp(Beta_row - 1.96*se)
    hi = np.exp(Beta_row + 1.96*se)
    return pd.DataFrame({'Variable': names, 'OR': OR.round(3), 'CI_low': lo.round(3),
                          'CI_high': hi.round(3), 'p': p.round(4)})


def wald_discordance_test(beta_uw, beta_owob, Cov_full, k, uw_block=0, owob_block=1):
    """
    Per-covariate Wald test: H0: beta_uw[j] == beta_owob[j], for j=1..k-1 (skip intercept idx0).
    Cov_full is the full (Lm1*k, Lm1*k) covariance from a 3-category (Lm1=2) fit.
    """
    results = []
    for j in range(k):
        c = np.zeros(2*k)
        c[uw_block*k + j] = 1
        c[owob_block*k + j] = -1
        diff = beta_uw[j] - beta_owob[j]
        var = c @ Cov_full @ c
        chi2 = diff**2 / var
        p = 1 - stats.chi2.cdf(chi2, df=1)
        results.append((diff, var, chi2, p))
    return results
