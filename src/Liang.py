import numpy as np
from statsmodels.stats.multitest import fdrcorrection
###############################################
# Robust K-step derivative
###############################################

def kth_step_derivative(data, dt, k=1):

    if k < 1:
        raise ValueError("k must be >=1")

    return (data[:, k:] - data[:, :-k]) / (k * dt)

###############################################
# Liang causality estimator
###############################################

def compute_liang_causality(
        data,
        dt,
        n_bootstrap=1000,
        k_derivative=1,
        fdr=False):

    data = np.asarray(data, dtype=np.float64)

    N, L = data.shape

    dX = kth_step_derivative(data, dt, k_derivative).astype(np.float64)
    X = data[:, :-k_derivative]
    N_eff = X.shape[1]

    C = np.cov(X, dtype=np.float64)
    C_inv = np.linalg.inv(C)

    T = np.zeros((N, N), dtype=np.float64)
    A_matrix = np.zeros((N, N), dtype=np.float64)

    for i in range(N):
        dXi = dX[i]
        cov_dX = np.cov(X, dXi, dtype=np.float64)[:N, N]
        A_vec = C_inv @ cov_dX
        A_matrix[i] = A_vec
        T[i] = (C[:, i] / C[i, i]) * A_vec

    Tau = T / np.sum(np.abs(T), axis=1, keepdims=True)

    ###########################################
    # Bootstrap
    ###########################################

    boot_T = np.zeros((n_bootstrap, N, N), dtype=np.float64)
    boot_Tau = np.zeros((n_bootstrap, N, N), dtype=np.float64)

    rng = np.random.default_rng()

    for b in range(n_bootstrap):

        idx = rng.integers(0, N_eff, N_eff)

        Xb = X[:, idx]
        dXb = dX[:, idx]

        Cb = np.cov(Xb, dtype=np.float64)
        Cb_inv = np.linalg.inv(Cb)

        Tb = np.zeros((N, N))

        for i in range(N):
            dXi = dXb[i]
            cov_dX = np.cov(Xb, dXi, dtype=np.float64)[:N, N]
            A_vec = Cb_inv @ cov_dX
            Tb[i] = (Cb[:, i] / Cb[i, i]) * A_vec

        boot_T[b] = Tb
        boot_Tau[b] = Tb / np.sum(np.abs(Tb), axis=1, keepdims=True)

    ###########################################
    # Uncertainty
    ###########################################

    std = np.std(boot_T, axis=0)
    std_tau = np.std(boot_Tau, axis=0)

    ###########################################
    # p-values
    ###########################################

    z = np.abs(T / std)
    pvals = np.exp(-0.717*z - 0.416*z**2)

    z_tau = np.abs(Tau / std_tau)
    pvals_tau = np.exp(-0.717*z_tau - 0.416*z_tau**2)

    ###########################################
    # FDR
    ###########################################

    if fdr:

        from statsmodels.stats.multitest import fdrcorrection

        pvals_flat = pvals.flatten()
        _, pvals_corr = fdrcorrection(pvals_flat)
        pvals = pvals_corr.reshape(N, N)

        pvals_tau_flat = pvals_tau.flatten()
        _, pvals_tau_corr = fdrcorrection(pvals_tau_flat)
        pvals_tau = pvals_tau_corr.reshape(N, N)

    return T, Tau, std, std_tau, pvals, pvals_tau, A_matrix