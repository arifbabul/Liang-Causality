import numpy as np
import os
from src.io import config_parser, load_data
from src.Liang import compute_liang_causality
from src.plotting import generate_windows,plot_liang_results,plot_matrix_evolution,plot_time_evolution


def run_liang_pipeline(config_file):

    ###################################
    # Parameters
    ###################################

    config_file = os.path.abspath(config_file)
    config_dir = os.path.dirname(config_file)

    (n_bootstrap,p1,p2,p3,start,end,step,data_type,file_name,plot_diag,
    plot_uncertainty,plot_stars,fps,fdr,cmap,derivative_k,plot_windows_cfg,
    evolution_on,evolution_pair,matrix_evolution,movie_name,dt) = config_parser(config_file)

    file_name = os.path.join(config_dir, file_name)

    movie_name = os.path.join(config_dir, movie_name)

    ###################################
    # Load Data
    ###################################

    print("Using config:", config_file)
    print("Loading data from:", file_name)

    data = load_data(file_name, data_type)

    ###################################
    # Window generation
    ###################################

    windows = generate_windows(data, start, end, step)

    ###################################
    # Plot window selection
    ###################################

    if plot_windows_cfg.upper() == "ALL":
        plot_windows = list(range(len(windows)))
    else:
        plot_windows = [int(x) for x in plot_windows_cfg.split(",")]

    ###################################
    # Storage
    ###################################

    results = {
        "T": [],
        "Tau": [],
        "std": [],
        "std_tau": [],        
        "pvals": [],
        "pvals_tau": [],       
        "A": [],
        "windows": windows
    }

    ###################################
    # Window loop
    ###################################

    for w_id, (s, e) in enumerate(windows):

        window_data = data[:, s:e]

        print(f"Running window {w_id}: {s}-{e}")

        T, Tau, std, std_tau, pvals, pvals_tau, A = compute_liang_causality(
            window_data,
            dt,
            k_derivative=derivative_k,
            n_bootstrap=n_bootstrap,
            fdr=fdr
        )

        results["T"].append(T)
        results["Tau"].append(Tau)
        results["std"].append(std)
        results["std_tau"].append(std_tau)       
        results["pvals"].append(pvals)
        results["pvals_tau"].append(pvals_tau)   
        results["A"].append(A)

        if w_id in plot_windows:

            plot_liang_results(
                T,
                Tau,
                std,
                std_tau,        
                pvals,
                pvals_tau,      
                p1,
                p2,
                p3,
                plot_stars=plot_stars,
                plot_uncertainty=plot_uncertainty,  
                plot_diag=plot_diag,
                cmap=cmap
            )

    ###################################
    # Convert lists → arrays
    ###################################

    results["T"] = np.array(results["T"])
    results["Tau"] = np.array(results["Tau"])
    results["std"] = np.array(results["std"])
    results["std_tau"] = np.array(results["std_tau"])      
    results["pvals"] = np.array(results["pvals"])
    results["pvals_tau"] = np.array(results["pvals_tau"]) 
    results["A"] = np.array(results["A"])

    ###################################
    # Pair time evolution
    ###################################

    if evolution_on:

        i, j = evolution_pair

        plot_time_evolution(
            results["T"],
            results["std"],
            i-1,
            j-1
        )

    ###################################
    # Matrix evolution movie
    ###################################

    if matrix_evolution:

        anim = plot_matrix_evolution(
            results["T"],
            results["Tau"],
            cmap=cmap,
            save_movie=matrix_evolution,
            filename=movie_name,
            FPS=fps
        )

    return results