import numpy as np
import configparser
import scipy.io as sio


def config_parser(config_file):

    config = configparser.ConfigParser()
    config.read(config_file)
    cfg = config["DATA-PARAMETERS"]

    ###################################
    # Parameters
    ###################################

    n_bootstrap = int(cfg["Number_of_bootstrap_samples"])

    p1 = float(cfg["Desired_P_Value_1"])
    p2 = float(cfg["Desired_P_Value_2"])
    p3 = float(cfg["Desired_P_Value_3"])

    start = int(cfg["First_Window_start"])
    end = int(cfg["First_Window_end"])
    step = int(cfg["STEP_BETWEEN_WINDOW"])

    data_type = cfg["DATA_STORAGE_TYPE"]
    file_name = cfg["FILE_NAME_IN_DIRECTORY"]

    plot_diag = cfg["Plot_Diagonal"].upper() == "YES"
    plot_uncertainty = cfg["UNCERTAINTY_ON_GRAPH"].upper() == "YES"
    plot_stars = cfg["Plot_Stars"].upper() == "YES"

    fps = int(cfg["TIME_EVOLUTION_MATRIX_FPS"])

    fdr = cfg["FDR_ON_OFF"].upper() == "ON"

    cmap = cfg["Color_Map"]

    ###################################
    # New Controls
    ###################################

    derivative_k = int(cfg["DERIVATIVE_ORDER"])

    plot_windows_cfg = cfg["PLOT_WINDOWS"]

    evolution_on = cfg["TIME_EVOLUTION"].upper() == "ON"
    evolution_pair = tuple(map(int, cfg["EVOLUTION_PAIR"].split(",")))

    matrix_evolution = cfg["TIME_EVOLUTION_MATRIX"].upper() == "ON"

    movie_name = cfg["MOVIE_NAME"]

    dt = int(cfg["TIME_STEP_IN_DATA"])

    return (n_bootstrap,p1,p2,p3,start,end,step,data_type,file_name,plot_diag,
            plot_uncertainty,plot_stars,fps,fdr,cmap,derivative_k,plot_windows_cfg,
            evolution_on,evolution_pair,matrix_evolution,movie_name,dt)


###############################################
# Data loader
###############################################

def load_data(file_name, data_type):

    if data_type.upper() == "EEG":

        mat = sio.loadmat(file_name)

        eeg = mat["eeg"]

        print("Raw EEG shape:", eeg.shape)

        # Ensure format: channels × time
        if eeg.shape[0] > eeg.shape[1]:

            print("Transposing EEG to channels × time format")

            eeg = eeg.T

        print("Final EEG shape:", eeg.shape)

        return np.asarray(eeg, dtype=float)

    elif data_type.upper() == "TEXT":

        data = np.loadtxt(file_name)

        if data.shape[0] > data.shape[1]:

            data = data.T

        return data

    else:

        raise ValueError("Unknown DATA_STORAGE_TYPE")