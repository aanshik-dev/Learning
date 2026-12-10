# Uber Trips Clustering Based on Time of Day

A comparative clustering analysis of Uber pickup data to identify distinct time-of-day trip patterns using four unsupervised learning algorithms: K-Means, DBSCAN, Hierarchical Agglomerative Clustering, and Fuzzy C-Means.

---

## Dataset

| Field | Details |
|---|---|
| **Source** | [Uber Pickups in New York City - Kaggle](https://www.kaggle.com/datasets/fivethirtyeight/uber-pickups-in-new-york-city) |
| **File** | `Dataset/uber_clean.csv` |
| **Rows** | 796,121 trips |
| **Columns** | `Date/Time`, `Lat`, `Lon`, `Base`, `Date` |
| **Date Range** | July 2014 (2014-07-01 to 2014-07-31) |

### Field Descriptions

| Column | Type | Description |
|---|---|---|
| `Date/Time` | String | Pickup datetime in `YYYY-MM-DD H:MM` format |
| `Lat` | Float | Pickup latitude |
| `Lon` | Float | Pickup longitude |
| `Base` | String | TLC base company code (`B02512`, `B02598`, `B02617`, `B02682`, `B02764`) |
| `Date` | String | Day of week of the pickup |

### Feature Engineering

Since the goal is clustering by **hour of day**, the following feature engineering is applied in each algorithm module:

1. **Hour extraction** - parse hour from `Date/Time` (0-23)
2. **Trip frequency aggregation** - count total trips per hour across the entire dataset
3. **Feature matrix** - 24-row matrix where each row = `[hour, trip_count_for_that_hour]`
4. **Standardization** - z-score normalization applied before clustering

---

## Project Structure

```
Project/
├── Dataset/
│   └── uber_clean.csv                  # Raw dataset (796,121 trips)
├── Output/
│   ├── KMeans/                         # K-Means CSV outputs
│   ├── DBSCAN/                         # DBSCAN CSV outputs
│   ├── Hierarchical/                   # Hierarchical CSV outputs
│   ├── FuzzyCMeans/                    # Fuzzy C-Means CSV outputs
│   ├── algorithm_comparison.csv        # Cross-algorithm comparison
│   └── cluster.csv                     # Best clustering assignment
├── Plots/
│   ├── KMeans/                         # K-Means scatter & metric plots
│   ├── DBSCAN/                         # DBSCAN scatter & grid search plots
│   ├── Hierarchical/                   # Hierarchical dendrograms & scatter plots
│   ├── FuzzyCMeans/                    # Fuzzy C-Means scatter & membership plots
│   ├── algorithm_silhouette_comparison.png
│   ├── algorithm_cluster_count_comparison.png
│   └── cluster.png                     # Best clustering scatter plot
├── cluster.py                          # Main runner - runs all 4 algorithms
├── kmeans.py                           # K-Means with elbow method
├── dbscan.py                           # DBSCAN with grid search over eps & min_pts
├── hierarchical.py                     # Hierarchical clustering with dendrogram
├── fuzzy_cmeans.py                     # Fuzzy C-Means with membership degrees
├── report.docx                         # Detailed Word analysis report
├── README.md                           # Project documentation
└── instructions.md
```

---

## Requirements

- Python 3.8+
- numpy
- pandas
- matplotlib
- scipy
- scikit-learn
- scikit-fuzzy
- python-docx

Install dependencies:

```bash
pip install numpy pandas matplotlib scipy scikit-learn scikit-fuzzy python-docx
```

---

## How to Run

### Run All Algorithms (Recommended)

```bash
python Project/cluster.py
```

This runs all four clustering algorithms in sequence, generates cross-algorithm comparison tables and plots, selects the overall best clustering method, and outputs `Output/cluster.csv` and `Plots/cluster.png`.

### Run Individual Algorithms

```bash
# K-Means only
python Project/kmeans.py

# DBSCAN only
python Project/dbscan.py

# Hierarchical only
python Project/hierarchical.py

# Fuzzy C-Means only
python Project/fuzzy_cmeans.py
```

All outputs (CSVs and plots) are saved to their respective subfolders under `Output/` and `Plots/`.

---

## Algorithms & Design

Each algorithm is implemented in a **separate Python module** following a sequential, function-based style (no classes, no docstrings, single-line `#` comments).

### 1. K-Means (`kmeans.py`)
- Elbow method over K = 2 to 10 (SSD)
- Silhouette score computed for each K
- Best K chosen by highest silhouette score (K = 3)
- Plots: `kmeans_scatter.png`, `kmeans_elbow.png`, `kmeans_silhouette_vs_k.png`, `kmeans_hourly_cluster_bar.png`, `kmeans_trip_count_colored.png`

### 2. DBSCAN (`dbscan.py`)
- Grid search over `eps in {0.3, 0.4, 0.5, 0.7, 1.0, 1.5}` and `min_pts in {2, 3, 4, 5}`
- Computes both core silhouette (non-noise points) and full-dataset silhouette (all 24 hours)
- Best config selected by highest full-dataset silhouette with noise <= 25% (`eps=0.5, min_pts=4`)
- Plots: `dbscan_scatter.png`, `dbscan_grid_search_heatmap.png`, `dbscan_trip_count_colored.png`, alternate scatter configs

### 3. Hierarchical Agglomerative Clustering (`hierarchical.py`)
- Four linkage methods compared: **Single**, **Complete**, **Centroid**, and **Average**
- Silhouette computed for K = 2 to 8 for each linkage
- Dendrogram plotted for each linkage method
- Plots: `hierarchical_scatter.png`, `hierarchical_dendrogram_<linkage>.png`, `hierarchical_scatter_<linkage>_k<k>.png`, `hierarchical_silhouette_vs_k_<linkage>.png`, `hierarchical_trip_colored_<linkage>_k<k>.png`, `hierarchical_linkage_comparison.png`

### 4. Fuzzy C-Means (`fuzzy_cmeans.py`)
- Evaluated C = 2 to 8
- Fuzzy Partition Coefficient (FPC) and silhouette tracked per C
- Membership degree matrix saved (each hour -> membership in each cluster)
- Crisp assignment by argmax of memberships
- Plots: `fcm_scatter.png`, `fcm_metrics_vs_c.png`, `fcm_membership_heatmap_c3.png`, `fcm_stacked_membership_c3.png`, `fcm_trip_count_colored_c3.png`

---

## Results Summary

| Algorithm | Best K/C | Silhouette Score | Noise Points | Notes |
|---|---|---|---|---|
| **K-Means** | 3 | **0.5720** | 0 | Overall best method; SSD = 6.4479 |
| Fuzzy C-Means | 3 | 0.5647 | 0 | FPC = 0.8179 |
| Hierarchical | 3 | 0.5309 | 0 | Best linkage: Centroid / Average |
| DBSCAN | 3 | 0.5272 | 2 | eps=0.5, min_pts=4 (core silhouette = 0.6359) |

### Best Clustering Interpretation (`Output/cluster.csv` - K-Means, K=3)

| Cluster | Hours | Avg Trips | Time Period |
|---|---|---|---|
| Cluster 2 | 0-5 | 12,036 | Low Demand (Off-Peak) |
| Cluster 0 | 6-13 | 30,410 | Moderate Demand (Daytime) |
| Cluster 1 | 14-23 | 48,062 | High Demand (Peak) |

---

## Author

Student project - CS360 Machine Learning Lab  
Dataset: Uber NYC Pickups (July 2014)
