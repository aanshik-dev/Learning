# Uber Trips Clustering Based on Time of Day

A comparative clustering analysis of April 2014 New York City Uber pickup data to uncover both **time-of-day demand regimes** (24-hour clustering) and **spatial trip hotspot clusters across time periods** using four unsupervised learning algorithms: K-Means, DBSCAN, Hierarchical Agglomerative Clustering, and Fuzzy C-Means.

---

## Dataset

| Field                                      | Details                                                                                                                                               |
| ------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Source**                           | [Uber Pickups in New York City - Kaggle](https://www.kaggle.com/datasets/fivethirtyeight/uber-pickups-in-new-york-city?select=uber-raw-data-apr14.csv) |
| **File**                             | `Dataset/uber-pickups-apr14.csv`                                                                                                                    |
| **Raw Rows**                         | 564,516 trips                                                                                                                                         |
| **Filtered Rows (NYC Bounding Box)** | 544,283 trips (96.42%)                                                                                                                                |
| **Columns**                          | `Date/Time`, `Lat`, `Lon`, `Base`                                                                                                             |
| **Date Range**                       | April 2014 (2014-04-01 to 2014-04-30)                                                                                                                 |

### Field Descriptions

| Column        | Type   | Description                                                                        |
| ------------- | ------ | ---------------------------------------------------------------------------------- |
| `Date/Time` | String | Pickup datetime in `M/D/YYYY H:MM` format                                        |
| `Lat`       | Float  | Pickup latitude                                                                    |
| `Lon`       | Float  | Pickup longitude                                                                   |
| `Base`      | String | TLC base company code (`B02512`, `B02598`, `B02617`, `B02682`, `B02764`) |

### Preprocessing & Feature Engineering

1. **NYC Bounding Box Filtering** - Following the Tablesaw NYC Uber guide, trips are filtered to `40.50 <= Lat <= 40.91` and `-74.05 <= Lon <= -73.80` to remove sparse distant outliers so dense Manhattan, Brooklyn, Queens, and Bronx pickup zones fill the spatial scatter plots cleanly.
2. **Temporal Feature Engineering (24-Hour Clustering)** - Extract `Hour` (0-23) from `Date/Time`, aggregate trip counts per hour into a 24-row `[Hour, Trip_Count]` feature matrix, and apply z-score standardization.
3. **Spatial & Time-Based Trip Clustering** - Sample bounding-box trips (`100,000` for K-Means, `50,000` for Fuzzy C-Means, `30,000` for DBSCAN, `4,000` for Hierarchical), cluster on `(Lat, Lon)`, assign every trip both `Time_Cluster` and `Spatial_Cluster`, and analyze spatial hotspot shifts across four time-of-day windows (`Late Night`, `Morning Rush`, `Daytime`, `Evening Peak`).

---

## Project Structure

```
Project/
├── Dataset/
│   └── uber-pickups-apr14.csv                 # April 2014 NYC Uber pickup dataset
├── Output/
│   ├── KMeans/                                # 24h & spatial K-Means CSVs + trip clusters
│   ├── DBSCAN/                                # 24h & spatial DBSCAN grid search & trip clusters
│   ├── Hierarchical/                          # Linkage comparisons & trip clusters
│   ├── FuzzyCMeans/                           # Membership matrices, FPC & trip clusters
│   ├── algorithm_comparison.csv               # Cross-algorithm 24-hour comparison
│   ├── spatial_algorithm_comparison.csv       # Cross-algorithm spatial comparison
│   └── cluster.csv                            # Best 24-hour clustering assignment
├── Plots/
│   ├── KMeans/                                # Elbow curves, 24h & NYC spatial trip scatters
│   ├── DBSCAN/                                # Grid heatmaps, 24h & NYC spatial trip scatters
│   ├── Hierarchical/                          # Dendrograms (single/complete/centroid/average) & scatters
│   ├── FuzzyCMeans/                           # Heatmaps, stacked memberships & spatial scatter
│   ├── algorithm_silhouette_comparison.png    # 24-hour silhouette comparison
│   ├── algorithm_cluster_count_comparison.png # 24-hour cluster count comparison
│   ├── spatial_silhouette_comparison.png      # Spatial silhouette comparison
│   ├── cluster.png                            # Best 24-hour clustering scatter plot
│   └── cluster_trips.png                      # Best NYC spatial trip clustering scatter plot
├── cluster.py                                 # Main runner - executes all 4 modules & compares
├── kmeans.py                                  # K-Means + Elbow Method + Time-Based clusters
├── dbscan.py                                  # DBSCAN + grid search over eps & min_pts
├── hierarchical.py                            # Hierarchical clustering (single, complete, centroid, average)
├── fuzzy_cmeans.py                            # Fuzzy C-Means + membership degrees
├── report.docx                                # Detailed Word analysis report
├── README.md                                  # Project documentation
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

This runs all four clustering modules in sequence, produces algorithm-specific outputs and plots, builds cross-algorithm comparison tables for both 24-hour demand and NYC spatial trip clusters, and saves `Output/cluster.csv`, `Plots/cluster.png`, and `Plots/cluster_trips.png`.

### Run Individual Algorithms

```bash
python Project/kmeans.py
python Project/dbscan.py
python Project/hierarchical.py
python Project/fuzzy_cmeans.py
```

---

## Algorithms & Design

Each algorithm is implemented in a **separate Python module** following a sequential, function-based style (no classes, no docstrings, single-line `#` comments).

### 1. K-Means (`kmeans.py`)

- K-Means++ initialization + vectorized Lloyd's algorithm
- 24-hour Elbow Method (`K = 2..10`) and spatial Elbow Method on `100,000` NYC trips (`K = 2..10`)
- Time-based spatial clustering across 4 daily windows (`Late Night`, `Morning Rush`, `Daytime`, `Evening Peak`)
- Plots: `kmeans_elbow.png`, `kmeans_spatial_elbow.png`, `kmeans_silhouette_vs_k.png`, `kmeans_scatter.png`, `kmeans_hourly_cluster_bar.png`, `kmeans_trip_count_colored.png`, `kmeans_trip_geo_scatter.png`, `kmeans_time_based_trip_clusters.png`

### 2. DBSCAN (`dbscan.py`)

- Grid search over `eps` and `min_pts` for both 24-hour demand (`eps in {0.3, 0.4, 0.5, 0.7, 1.0, 1.5}`, `min_pts in {2, 3, 4, 5}`) and `30,000` spatial NYC pickups (`eps in {0.004, 0.006, 0.008, 0.010}`, `min_pts in {30, 50, 80, 100}`)
- Reports both full-dataset silhouette and core-only silhouette (excluding noise `-1`)
- Plots: `dbscan_scatter.png`, `dbscan_grid_search_heatmap.png`, `dbscan_spatial_grid_heatmap.png`, `dbscan_trip_count_colored.png`, `dbscan_trip_geo_scatter.png`

### 3. Hierarchical Agglomerative Clustering (`hierarchical.py`)

- Four linkage methods compared: **Single**, **Complete**, **Centroid**, and **Average**
- Full 24-hour dendrograms + truncated spatial dendrograms (`lastp`, `p=30`) on `4,000` NYC pickups
- Tracks balanced spatial cluster detection vs chaining behavior across linkages
- Plots: `hierarchical_dendrogram_<linkage>.png`, `hierarchical_spatial_dendrogram_<linkage>.png`, `hierarchical_scatter.png`, `hierarchical_trip_geo_scatter.png`, `hierarchical_linkage_comparison.png`, `hierarchical_spatial_linkage_comparison.png`

### 4. Fuzzy C-Means (`fuzzy_cmeans.py`)

- Evaluated for `C = 2..8` (24-hour) and `C = 2..7` (`50,000` spatial NYC trips)
- Tracks Fuzzy Partition Coefficient (FPC) and Silhouette Score
- Saves per-hour membership degrees and per-trip membership confidence scores
- Plots: `fcm_scatter.png`, `fcm_metrics_vs_c.png`, `fcm_membership_heatmap_c3.png`, `fcm_stacked_membership_c3.png`, `fcm_trip_count_colored_c3.png`, `fcm_spatial_metrics.png`, `fcm_trip_geo_scatter.png`

---

## Results Summary

### 24-Hour Temporal Clustering

| Algorithm               | Best K/C | Silhouette Score | Noise Points | Notes                                  |
| ----------------------- | -------- | ---------------- | ------------ | -------------------------------------- |
| **K-Means**       | 3        | **0.5847** | 0            | Elbow method; SSD = 6.6882             |
| **Hierarchical**  | 3        | **0.5847** | 0            | Best linkage: Complete                 |
| **Fuzzy C-Means** | 3        | **0.5847** | 0            | FPC = 0.8182                           |
| DBSCAN                  | 3        | 0.5565           | 1            | eps=0.7, min_pts=2 (core sil = 0.6252) |

### Spatial NYC Trip Clustering (`40.50 <= Lat <= 40.91`, `-74.05 <= Lon <= -73.80`)

| Algorithm         | Sample Size | Clusters | Silhouette Score | Notes                                                  |
| ----------------- | ----------- | -------- | ---------------- | ------------------------------------------------------ |
| **K-Means** | 100,000     | 5        | **0.4719** | SSD = 44.96 (K=4 Sil = 0.4668)                         |
| Hierarchical      | 4,000       | 4        | 0.4168           | Balanced linkage: Complete                             |
| Fuzzy C-Means     | 50,000      | 2        | 0.4082           | FPC = 0.7564 (C=4 Sil = 0.3957)                        |
| DBSCAN            | 30,000      | 4        | 0.2949           | eps=0.006, min_pts=80, noise=7.92% (core sil = 0.3760) |

---

## Author

Ansik Singh Tomar - aka - [Aanshik-dev](https://aanshik-dev.vercel.app/)

Roll Number - 2401037

B.Tech CSE, 3rd Year
