# ELEN90077 Workshop 3: Time-Series Analysis and PV Hosting Capacity of LV Networks

Grid Integration of Renewables, The University of Melbourne, 2027.

In this workshop you run daily time-series power flows of the Test LV circuit with OpenDSS. You increase the PV penetration from 0% to 100% and find when customer voltages and the transformer go beyond their limits. This gives the PV hosting capacity of the circuit. A second, larger network (the LV network with 4 feeders) is in the optional Section 10.

You do not write code. One run of the notebook gives every result you need. Follow the workshop guideline and use the plots and tables of the notebook to answer each Checkpoint.

## Run in Google Colab

<a target="_blank" href="https://colab.research.google.com/github/opereira343/Week3_Test_2027/blob/main/Workshop_Week3.ipynb"><img src="https://colab.research.google.com/assets/colab-badge.svg" alt="Open In Colab"/></a>

1. Click the badge.
2. Click **Runtime > Run all**.
3. Wait until every cell has finished (less than 3 minutes). The first cell installs `dss-python` and downloads the workshop files.

Tables (CSV) and figures (PNG) are saved in `outputs/`. In Colab, open the folder icon on the left to download them.

## Run on your own computer

1. Download the repository (green **Code** button, then **Download ZIP**) and unzip it.
2. Install Python 3.10 or later, then install the packages:

   ```
   pip install -r requirements.txt
   ```

3. Open `Workshop_Week3.ipynb` from the unzipped folder in Jupyter and click **Run > Run All Cells**.

## Files

| File | Content |
| :-- | :-- |
| `Workshop_Week3.ipynb` | The workshop notebook |
| `w3_helpers.py` | Plot and table helpers used by the notebook. The simulation code itself is in the notebook (you do not need to edit either) |
| `LVcircuit-*.txt`, `LVcircuit-topology.png` | Test LV circuit (31 customers) |
| `LVNetwork4Feeders/` | LV network with 4 feeders (89 customers, optional Section 10) |
| `Week3_Figure_4feeders.png` | Figure of the LV network with 4 feeders |
| `Residential load data 30-min resolution.npy` | Load data: 342 customers x 365 days x 48 half-hours (kW) |
| `Residential_PV_profiles_<Season>.npy` | Three normalised PV profiles per season (3 x 48) |
| `requirements.txt` | Python packages |

## Note for the teaching team

- `REPO_URL` in the first code cell of the notebook and the badge above point to https://github.com/opereira343/Week3_Test_2027. The repository must be public for the badge and the clone to work.
- The load data file is 47.9 MB (45.7 MiB). This is below GitHub's 100 MiB limit and below the 50 MiB warning, so Git LFS is not needed. Push it with `git`: the GitHub web upload accepts files of at most 25 MiB.
- The results depend on `dss-python` 0.15.7. Keep the version pinned.

## Credits

### This repository and adaptations to the original Python code

Angela Simonovska (asimonovska@student.unimelb.edu.au)
Yushan Hou (yushou@student.unimelb.edu.au)
Jing Zhu (jing.maviszhu@student.unimelb.edu.au)
Muhammad Zulqarnain Zeb (mzeb@student.unimelb.edu.au)
Orlando Pereira Guzman (opereiraguzm@student.unimelb.edu.au)
Fahmi Angkasa (angkasaf@student.unimelb.edu.au)
Andres Avila Rojas (aavilarojas@student.unimelb.edu.au)
Nando Ochoa (luis.ochoa@unimelb.edu.au; https://sites.google.com/view/luisfochoa)

### Original Python code

Andreas Procopiou (andreasprocopiou@ieee.org)

### Data

The Test LV circuit, the LV network with 4 feeders and the load and PV data are realistic, anonymised data provided by AusNet Services.

## Acknowledgement

The content of this repository has been produced with direct and indirect inputs from many members (past and present) of Prof Nando Ochoa's Research Team.

- https://sites.google.com/view/luisfochoa/research/research-team
- https://sites.google.com/view/luisfochoa/research/past-team-members

## Licences

This repository uses DSS-Python, which is based on OpenDSS, so both licences are included. This repository uses the BSD 3-Clause "New" or "Revised" licence. See `LICENSE`, `LICENSE-OpenDSS` and `LICENSE-dss_python`.
