import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

###############################################
# Window generator
###############################################

def generate_windows(data, start, end, step):

    N = data.shape[1]

    windows = []

    s = start
    e = end

    while e <= N:

        windows.append((s, e))

        s += step
        e += step

        if step == 0:
            break
        if s < 0:
            break

    return windows


def plot_liang_results(
        T,
        Tau,
        std,
        std_tau,
        pvals,
        pvals_tau,
        p1,
        p2,
        p3,
        plot_stars=True,
        plot_uncertainty=True,
        plot_diag=True,
        cmap="coolwarm",
        show=True,              # NEW
        fig=None,               # NEW
        ax_pair=None,           # NEW (list/tuple of 2 axes)
        cax=None,                # NEW
        Vmax_trigger=False,
        V_max=0,
):

    N = T.shape[0]

    T = T.copy()
    Tau = Tau.copy()

    if not plot_diag:
        np.fill_diagonal(T, np.nan)
        np.fill_diagonal(Tau, np.nan)

    ###################################
    # Figure / axes handling
    ###################################
    if ax_pair is None or cax is None or fig is None:
        fig_scale = max(12, 1.0 * N)

        fig, axes = plt.subplots(
            1, 3,
            figsize=(fig_scale * 2.5, fig_scale),
            gridspec_kw={"width_ratios": [1, 1, 0.08]}
        )

        ax1, ax2, cax = axes
    else:
        axes = ax_pair
        ax1, ax2 , cax= axes

        # Clear axes for redraw (important for animation)
        ax1.clear()
        ax2.clear()
        cax.clear()

    ###################################
    # Plot settings
    ###################################
    font_size = max(6, min(18, 260 / N))
    offset = 0.28

    if Vmax_trigger==True:
        vmax = V_max
    else:
        vmax = np.nanmax(np.abs([T, Tau]))

    matrices = [T, Tau]
    stds = [std, std_tau]
    pval_sets = [pvals, pvals_tau]

    titles = ["T (Information Flow)", "Tau (Normalized Flow)"]

    ###################################
    # Plot loop
    ###################################
    for k in range(2):

        ax = axes[k]

        im = ax.imshow(
            matrices[k],
            cmap=cmap,
            vmin=-vmax,
            vmax=vmax
        )

        ax.set_aspect("auto")
        ax.set_title(titles[k], fontsize=font_size + 4)

        ax.set_xticks(range(N))
        ax.set_yticks(range(N))

        ax.set_xticklabels(range(1, N+1), fontsize=font_size)
        ax.set_yticklabels(range(1, N+1), fontsize=font_size)

        for i in range(N):
            for j in range(N):

                val = matrices[k][i, j]
                if np.isnan(val):
                    continue

                # Main value
                ax.text(
                    j, i - offset,
                    f"{val:.2f}",
                    ha="center", va="center",
                    fontsize=font_size,
                    fontweight="bold",
                    clip_on=True
                )

                # Uncertainty
                if plot_uncertainty:

                    s = stds[k][i, j]
                    low = val - s
                    high = val + s

                    if N >= 20:
                        fs = font_size - 250*(2)**(-N/4)
                    else:
                        fs = font_size - 6 + 2*int((4/N)**3) - 4*min(int(N/8), int(22/N))

                    ax.text(
                        j, i,
                        f"[{low:.2f},{high:.2f}]",
                        ha="center", va="center",
                        fontsize=fs,
                        clip_on=True
                    )

                # Stars
                if plot_stars:

                    p = pval_sets[k][i, j]

                    stars = ""
                    if p < p3:
                        stars = "***"
                    elif p < p2:
                        stars = "**"
                    elif p < p1:
                        stars = "*"

                    if stars:
                        ax.text(
                            j, i + offset,
                            stars,
                            ha="center", va="center",
                            fontsize=font_size + 1,
                            clip_on=True
                        )

        ax.set_xlabel("j → i", fontsize=font_size + 2)
        ax.set_ylabel("i", fontsize=font_size + 2)

    ###################################
    # Colorbar
    ###################################
    cbar = fig.colorbar(im, cax=cax)
    cbar.ax.tick_params(labelsize=font_size)

    ###################################
    # Show control (NEW)
    ###################################
    plt.tight_layout()
    if show:
        plt.show()
    return fig, axes, cax


###############################################
# Matrix Animator
###############################################

def plot_matrix_evolution(T_series, Tau_series, cmap="coolwarm", save_movie=False, filename="movie.mp4", FPS=5):
    n_windows, N, _ = T_series.shape

    ###################################
    # Mask diagonal once (copy to avoid modifying original)
    ###################################
    T_series_masked = T_series.copy()
    Tau_series_masked = Tau_series.copy()

    for k in range(n_windows):
        np.fill_diagonal(T_series_masked[k], np.nan)
        np.fill_diagonal(Tau_series_masked[k], np.nan)

    vmax_global = np.nanmax(np.abs(T_series_masked))

    fig, axes, cax = plot_liang_results(
        T_series_masked[0], Tau_series_masked[0],
        T_series_masked[0], Tau_series_masked[0],
        T_series_masked[0], Tau_series_masked[0],
        0, 0, 0,
        False, False, False,
        cmap,
        show=False,
        Vmax_trigger=True,
        V_max=vmax_global
    )

    def update(frame):

        T = T_series_masked[frame]
        Tau = Tau_series_masked[frame]

        plot_liang_results(
            T, Tau,
            T, Tau,
            T, Tau,
            0, 0, 0,
            False, False, False,
            cmap,
            show=False,
            fig=fig,
            ax_pair=axes,
            cax=cax,
            V_max=vmax_global
        )

        fig.suptitle(f"Window {frame}", fontsize=16)

        return axes

    anim = FuncAnimation(
        fig,
        update,
        frames=n_windows,
        interval=1000,
        blit=False
    )

    ###################################
    # Keep reference alive
    ###################################
    fig.anim = anim

    if save_movie:
        anim.save(filename, fps=FPS)

    plt.show()
    return anim

###############################################
# Basic Animator
###############################################

def plot_time_evolution(T_series, std_series, i, j):
    import numpy as np
    import matplotlib.pyplot as plt

    n_windows = T_series.shape[0]

    values = T_series[:, i, j]
    err = std_series[:, i, j]

    windows = np.arange(n_windows)

    plt.figure(figsize=(12,10))

    plt.plot(windows, values, marker="o")

    plt.fill_between(
        windows,
        values - err,
        values + err,
        alpha=0.25
    )

    plt.xlabel("Window Index")
    plt.ylabel(f"T({i+1} → {j+1})")

    plt.title("Time Evolution of Liang Causality")

    plt.grid(True)

    plt.show()