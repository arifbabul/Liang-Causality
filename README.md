# Liang-Kleeman Information Flow Pipeline

A configurable Python pipeline for computing **Liang-Kleeman Information Flow Rates** from multivariate time series data.

This tool supports:
- Sliding window analysis
- Statistical significance testing (bootstrap + FDR)
- Matrix visualization
- Time-evolution animation (GIF)

## ⚡ Quick Start

```python
from src import run_liang_pipeline

results = run_liang_pipeline("Config2.ini")

## 📦 Requirements

- Python 3.8+
- numpy
- matplotlib
- scipy
- statsmodels

## 📦 Features

- Computes:
  - Information flow matrix `T`
  - Normalized flow `Tau`
  - Uncertainty estimates
  - p-values
  - Linearization matrix `A`
- Supports:
  - `.txt` and `.mat` data
  - EEG-style datasets
- Config-driven execution
- Works in:
  - Terminal
  - Python scripts
  - Jupyter notebooks

## 📁 Project Structure
PHYS_499_Project/
│
├── run_pipeline.py # CLI entry point
├── Config2.ini # Example configuration
├── README.md
│
├── src/
│ ├── pipeline.py # Main pipeline
│ ├── liang.py # Core Liang computation
│ ├── io.py # Data + config loading
│ ├── plotting.py # Visualization + animation
│
└── examples/
└── demo_notebook.ipynb

## 🚀 Installation

```bash
git clone https://github.com/YOUR_USERNAME/liang-causality.git
cd liang-causality
pip install -r requirements.txt

▶️ Usage
1. Run from Terminal
python run_pipeline.py --config Config2.ini
2. Run from Python / Jupyter
from src import run_liang_pipeline

results = run_liang_pipeline("Config2.ini")
⚙️ Configuration

All behavior is controlled via the config file.

## ⚠️ Important Notes

- Input data must be shaped as (variables, time)
- The pipeline automatically transposes data if needed
- All file paths are resolved relative to the config file
- Large datasets may require significant computation time due to bootstrapping

Example:

[DATA-PARAMETERS]

FILE_NAME = matrix_file.txt
dt = 0.01

First_Window_start = 0
First_Window_end = -1
STEP_BETWEEN_WINDOW = 1000

Number_of_bootstrap_samples = 1000

Plot_Stars = YES
UNCERTAINTY_ON_GRAPH = YES

TIME_EVOLUTION_MATRIX = ON
TIME_EVOLUTION_MATRIX_FPS = 5
MOVIE_NAME = causality_movie.gif
📊 Input Format
Shape: (variables, time)
Example: 8 x 10000
Automatically transposes if needed
📤 Output

The pipeline returns:

{
    "T": [],
    "Tau": [],
    "std": [],
    "std_tau": [],        
    "pvals": [],
    "pvals_tau": [],       
    "A": [],
    "windows": windows
}

## 🧠 Interpretation

- **T**: Absolute information flow rate between variables
- **Tau**: Normalized flow (relative influence)

Also generates:

plots (matrices)
optional .gif animation
🧪 Example (Synthetic Data)
import numpy as np
from src import run_liang_pipeline

## 📸 Example Output

![Example Matrix](docs/example.png)

*Example Liang-Kleeman information flow matrix for an 8-variable system.*

## 🎬 Animation Output

If enabled in the config:

TIME_EVOLUTION_MATRIX = ON

The pipeline generates a `.gif` showing the evolution of the causality matrix across time windows.

Note: Ensure `FILE_NAME` in the config matches the generated file.

X = np.random.randn(8, 1000)
np.savetxt("matrix_file.txt", X)

run_liang_pipeline("Config2.ini")
📚 Method

## 📖 Citation

If you use this code, please cite:

Liang, X. S. (2014).
Unraveling the cause-effect relation between time series.
Physical Review E.

🧑‍💻 Author

Ethan Kain
PHYS 499 University of Victoria British Columbia Canada Thesis Project

## 📜 License

This project is licensed under the MIT License.