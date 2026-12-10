import os
import sys
import subprocess
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

script_dir = os.path.dirname(os.path.abspath(__file__))

LAT_MIN, LAT_MAX = 40.50, 40.91
LON_MIN, LON_MAX = -74.05, -73.80


# Generate descriptive time period labels ranked by average trip volume
def assign_time_period_labels(assign_df):
    cluster_means = assign_df.groupby("Cluster")["Trip_Count"].mean().sort_values()
    ordered_clusters = [c for c in cluster_means.index if c != -1]
    n_c = len(ordered_clusters)
    label_map = {-1: "Noise / Transition"}
    if n_c == 3:
        names = ["Low Demand (Off-Peak)", "Moderate Demand (Daytime)", "High Demand (Peak)"]
        for cid, name in zip(ordered_clusters, names):
            label_map[cid] = name
    else:
        for idx, cid in enumerate(ordered_clusters):
            label_map[cid] = f"Demand Tier {idx + 1}"
    assign_df["Time_Period"] = assign_df["Cluster"].map(label_map)
    return assign_df


# Plot overall best 24-hour clustering scatter image in Plots/cluster.png
def plot_best_cluster_scatter(assign_df, best_algo, best_sil, centroids_df=None):
    palette = plt.cm.tab10.colors
    unique_clusters = sorted([c for c in assign_df["Cluster"].unique() if c != -1])

    plt.figure(figsize=(11, 6))
    for i, cid in enumerate(unique_clusters):
        sub = assign_df[assign_df["Cluster"] == cid]
        period_name = sub["Time_Period"].iloc[0]
        plt.scatter(
            sub["Hour"], sub["Trip_Count"],
            color=palette[i % len(palette)],
            label=f"Cluster {cid} - {period_name}",
            s=120, edgecolors="k", linewidths=0.8, zorder=3
        )

    noise = assign_df[assign_df["Cluster"] == -1]
    if len(noise) > 0:
        plt.scatter(
            noise["Hour"], noise["Trip_Count"],
            c="gray", marker="X", s=120, label="Noise (-1)",
            edgecolors="k", linewidths=0.6, zorder=3
        )

    for _, row in assign_df.iterrows():
        plt.annotate(
            str(int(row["Hour"])),
            (row["Hour"], row["Trip_Count"]),
            textcoords="offset points", xytext=(0, 8),
            ha="center", fontsize=8, color="#222222"
        )

    if centroids_df is not None and "Centroid Hour" in centroids_df.columns:
        plt.scatter(
            centroids_df["Centroid Hour"], centroids_df["Centroid Trip Count"],
            c="red", marker="X", s=240, label="Centroids",
            edgecolors="black", linewidths=1.5, zorder=4
        )

    plt.xlabel("Hour of Day")
    plt.ylabel("Trip Count")
    plt.title(f"Best 24-Hour Clustering Result: {best_algo} (Silhouette = {best_sil:.4f})")
    plt.xticks(range(0, 24))
    plt.legend(loc="upper left")
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()
    out_plot = os.path.join(script_dir, "Plots", "cluster.png")
    plt.savefig(out_plot, dpi=300)
    plt.close()
    return out_plot


# Plot overall best spatial trip clustering scatter in Plots/cluster_trips.png
def plot_best_spatial_scatter(trip_df, best_algo, best_sil, sp_centroids_df=None):
    palette = plt.cm.tab10.colors
    unique_clusters = sorted([c for c in trip_df["Spatial_Cluster"].unique() if c != -1])

    plt.figure(figsize=(9.5, 7.5))
    noise = trip_df[trip_df["Spatial_Cluster"] == -1]
    if len(noise) > 0:
        plt.scatter(
            noise["Lon"], noise["Lat"],
            color="#cccccc", label=f"Noise ({len(noise):,} trips)",
            s=3, alpha=0.35, edgecolors="none", rasterized=True, zorder=1
        )

    for i, cid in enumerate(unique_clusters):
        sub = trip_df[trip_df["Spatial_Cluster"] == cid]
        plt.scatter(
            sub["Lon"], sub["Lat"],
            color=palette[i % len(palette)],
            label=f"Cluster {cid} ({len(sub):,} trips)",
            s=4, alpha=0.55, edgecolors="none", rasterized=True, zorder=2
        )

    if sp_centroids_df is not None and "Centroid_Lat" in sp_centroids_df.columns:
        plt.scatter(
            sp_centroids_df["Centroid_Lon"], sp_centroids_df["Centroid_Lat"],
            c="red", marker="X", s=220, label="Centroids",
            edgecolors="black", linewidths=1.5, zorder=5
        )

    plt.xlim(LON_MIN - 0.005, LON_MAX + 0.005)
    plt.ylim(LAT_MIN - 0.005, LAT_MAX + 0.005)
    plt.xlabel("Longitude")
    plt.ylabel("Latitude")
    plt.title(f"Best Spatial Trip Clustering: {best_algo} (Silhouette = {best_sil:.4f})")
    leg = plt.legend(loc="upper left", framealpha=0.92)
    for idx_h, handle in enumerate(leg.legend_handles):
        if idx_h == len(leg.legend_handles) - 1 and sp_centroids_df is not None and "Centroid_Lat" in sp_centroids_df.columns:
            handle.set_sizes([80])
        else:
            handle.set_sizes([45])
    plt.grid(True, linestyle="--", alpha=0.35)
    plt.tight_layout()
    out_plot = os.path.join(script_dir, "Plots", "cluster_trips.png")
    plt.savefig(out_plot, dpi=250)
    plt.close()
    return out_plot


print("=" * 60)
print("UBER TRIPS CLUSTERING - COMPARATIVE ANALYSIS (APR 2014)")
print("=" * 60)

tasks = [
    ("K-Means Clustering (Elbow Method)", os.path.join(script_dir, "kmeans.py")),
    ("DBSCAN (Varying eps and min_pts)", os.path.join(script_dir, "dbscan.py")),
    ("Hierarchical Agglomerative Clustering (Dendrogram)", os.path.join(script_dir, "hierarchical.py")),
    ("Fuzzy C-Means Clustering", os.path.join(script_dir, "fuzzy_cmeans.py")),
]

for idx, (desc, script_path) in enumerate(tasks, 1):
    print(f"\n>>> STEP {idx}: Running {desc} ...")
    res = subprocess.run([sys.executable, script_path])
    if res.returncode != 0:
        print(f"\n[ERROR] Step {idx} failed (exit code {res.returncode}). Aborting.")
        sys.exit(res.returncode)
    print(f">>> STEP {idx} completed.")

print("\n" + "=" * 60)
print("CROSS-ALGORITHM COMPARISON (24-HOUR DEMAND)")
print("=" * 60)

comparison_rows = []

# K-Means
kmeans_elbow = pd.read_csv(os.path.join(script_dir, "Output", "KMeans", "kmeans_elbow_metrics.csv"))
kmeans_best_idx = kmeans_elbow["Silhouette"].idxmax()
kmeans_best_k = int(kmeans_elbow.loc[kmeans_best_idx, "K"])
kmeans_sil = float(kmeans_elbow.loc[kmeans_best_idx, "Silhouette"])
kmeans_ssd = float(kmeans_elbow.loc[kmeans_best_idx, "SSD"])
comparison_rows.append({
    "Algorithm": "K-Means",
    "Best K/C": kmeans_best_k,
    "Silhouette Score": round(kmeans_sil, 4),
    "SSD": round(kmeans_ssd, 4),
    "Noise Points": 0,
    "Notes": f"Elbow method; K={kmeans_best_k}"
})

# DBSCAN
dbscan_grid = pd.read_csv(os.path.join(script_dir, "Output", "DBSCAN", "dbscan_grid_search.csv"))
dbscan_valid = dbscan_grid[(dbscan_grid["n_clusters"] >= 2) & (dbscan_grid["n_noise"] <= 6)]
if len(dbscan_valid) == 0:
    dbscan_valid = dbscan_grid[dbscan_grid["n_clusters"] >= 2]
dbscan_best = dbscan_valid.loc[dbscan_valid["silhouette_all"].idxmax()]
comparison_rows.append({
    "Algorithm": "DBSCAN",
    "Best K/C": int(dbscan_best["n_clusters"]),
    "Silhouette Score": round(float(dbscan_best["silhouette_all"]), 4),
    "SSD": "N/A",
    "Noise Points": int(dbscan_best["n_noise"]),
    "Notes": f"eps={dbscan_best['eps']}, min_pts={int(dbscan_best['min_pts'])}, core_sil={dbscan_best['silhouette_core']:.4f}"
})

# Hierarchical
hier_comp = pd.read_csv(os.path.join(script_dir, "Output", "Hierarchical", "hierarchical_linkage_comparison.csv"))
hier_best = hier_comp.loc[hier_comp["Best_Silhouette"].idxmax()]
comparison_rows.append({
    "Algorithm": "Hierarchical",
    "Best K/C": int(hier_best["Best_K"]),
    "Silhouette Score": round(float(hier_best["Best_Silhouette"]), 4),
    "SSD": "N/A",
    "Noise Points": 0,
    "Notes": f"Best linkage: {hier_best['Linkage_Method']}"
})

# Fuzzy C-Means
fcm_metrics = pd.read_csv(os.path.join(script_dir, "Output", "FuzzyCMeans", "fcm_metrics_vs_c.csv"))
fcm_best = fcm_metrics.loc[fcm_metrics["Silhouette"].idxmax()]
comparison_rows.append({
    "Algorithm": "Fuzzy C-Means",
    "Best K/C": int(fcm_best["C"]),
    "Silhouette Score": round(float(fcm_best["Silhouette"]), 4),
    "SSD": "N/A",
    "Noise Points": 0,
    "Notes": f"FPC={fcm_best['FPC']:.4f}"
})

comp_df = pd.DataFrame(comparison_rows)
print("\n24-Hour Algorithm Comparison Table:")
print(comp_df.to_string(index=False))

os.makedirs(os.path.join(script_dir, "Output"), exist_ok=True)
os.makedirs(os.path.join(script_dir, "Plots"), exist_ok=True)
comp_df.to_csv(os.path.join(script_dir, "Output", "algorithm_comparison.csv"), index=False)

# Comparison bar chart - 24h silhouette scores
plt.figure(figsize=(10, 6))
algos = comp_df["Algorithm"].tolist()
sils = comp_df["Silhouette Score"].tolist()
colors = ["steelblue", "coral", "mediumpurple", "mediumseagreen"]
bars = plt.bar(algos, sils, color=colors, edgecolor="k", linewidth=0.8)
for bar, val in zip(bars, sils):
    plt.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.008, f"{val:.4f}", ha="center", va="bottom", fontsize=11, fontweight="bold")
plt.xlabel("Clustering Algorithm")
plt.ylabel("Best Silhouette Score")
plt.title("24-Hour Demand Silhouette Score Comparison Across Algorithms")
plt.ylim(0, max(sils) + 0.12)
plt.grid(axis="y", linestyle="--", alpha=0.6)
plt.tight_layout()
plt.savefig(os.path.join(script_dir, "Plots", "algorithm_silhouette_comparison.png"), dpi=300)
plt.close()

# Cluster count comparison bar chart
plt.figure(figsize=(10, 6))
kcs = comp_df["Best K/C"].tolist()
bars2 = plt.bar(algos, kcs, color=colors, edgecolor="k", linewidth=0.8)
for bar, val in zip(bars2, kcs):
    plt.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.08, str(val), ha="center", va="bottom", fontsize=12, fontweight="bold")
plt.xlabel("Clustering Algorithm")
plt.ylabel("Best Number of Clusters (K or C)")
plt.title("Number of 24-Hour Clusters Selected by Each Algorithm")
plt.ylim(0, max(kcs) + 1.5)
plt.grid(axis="y", linestyle="--", alpha=0.6)
plt.tight_layout()
plt.savefig(os.path.join(script_dir, "Plots", "algorithm_cluster_count_comparison.png"), dpi=300)
plt.close()

# Spatial comparison table
print("\n" + "=" * 60)
print("CROSS-ALGORITHM COMPARISON (SPATIAL NYC TRIPS)")
print("=" * 60)

sp_rows = []
km_sp = pd.read_csv(os.path.join(script_dir, "Output", "KMeans", "kmeans_spatial_elbow.csv"))
km_sp_best = km_sp.loc[km_sp["Silhouette"].idxmax()]
sp_rows.append({
    "Algorithm": "K-Means",
    "Sample_Size": 100000,
    "Clusters": int(km_sp_best["K"]),
    "Silhouette Score": round(float(km_sp_best["Silhouette"]), 4),
    "Notes": f"SSD={km_sp_best['SSD']:.2f}"
})

db_sp = pd.read_csv(os.path.join(script_dir, "Output", "DBSCAN", "dbscan_spatial_grid_search.csv"))
db_sp_valid = db_sp[(db_sp["n_clusters"] >= 2) & (db_sp["noise_pct"] <= 20.0)]
if len(db_sp_valid) == 0:
    db_sp_valid = db_sp[db_sp["n_clusters"] >= 2]
db_sp_best = db_sp_valid.loc[db_sp_valid["silhouette_all"].idxmax()]
sp_rows.append({
    "Algorithm": "DBSCAN",
    "Sample_Size": 30000,
    "Clusters": int(db_sp_best["n_clusters"]),
    "Silhouette Score": round(float(db_sp_best["silhouette_all"]), 4),
    "Notes": f"eps={db_sp_best['eps']}, min_pts={int(db_sp_best['min_pts'])}, noise={db_sp_best['noise_pct']}%"
})

hr_sp = pd.read_csv(os.path.join(script_dir, "Output", "Hierarchical", "hierarchical_spatial_linkage_comparison.csv"))
hr_sp_bal = hr_sp[hr_sp["Balanced_Zones"] == True]
if len(hr_sp_bal) == 0:
    hr_sp_bal = hr_sp
hr_sp_best = hr_sp_bal.loc[hr_sp_bal["Silhouette"].idxmax()]
sp_rows.append({
    "Algorithm": "Hierarchical",
    "Sample_Size": 4000,
    "Clusters": int(hr_sp_best["K"]),
    "Silhouette Score": round(float(hr_sp_best["Silhouette"]), 4),
    "Notes": f"Balanced linkage: {hr_sp_best['Linkage_Method']}"
})

fm_sp = pd.read_csv(os.path.join(script_dir, "Output", "FuzzyCMeans", "fcm_spatial_metrics.csv"))
fm_sp_best = fm_sp.loc[fm_sp["Silhouette"].idxmax()]
sp_rows.append({
    "Algorithm": "Fuzzy C-Means",
    "Sample_Size": 50000,
    "Clusters": int(fm_sp_best["C"]),
    "Silhouette Score": round(float(fm_sp_best["Silhouette"]), 4),
    "Notes": f"FPC={fm_sp_best['FPC']:.4f}"
})

sp_comp_df = pd.DataFrame(sp_rows)
print("\nSpatial Trip Clustering Comparison Table:")
print(sp_comp_df.to_string(index=False))
sp_comp_df.to_csv(os.path.join(script_dir, "Output", "spatial_algorithm_comparison.csv"), index=False)

plt.figure(figsize=(10, 6))
sp_sils = sp_comp_df["Silhouette Score"].tolist()
bars3 = plt.bar(sp_comp_df["Algorithm"], sp_sils, color=colors, edgecolor="k", linewidth=0.8)
for bar, val in zip(bars3, sp_sils):
    plt.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.008, f"{val:.4f}", ha="center", va="bottom", fontsize=11, fontweight="bold")
plt.xlabel("Clustering Algorithm")
plt.ylabel("Spatial Silhouette Score")
plt.title("NYC Spatial Trip Clustering Silhouette Comparison")
plt.ylim(0, max(sp_sils) + 0.12)
plt.grid(axis="y", linestyle="--", alpha=0.6)
plt.tight_layout()
plt.savefig(os.path.join(script_dir, "Plots", "spatial_silhouette_comparison.png"), dpi=300)
plt.close()

# Select overall best 24h method and output Output/cluster.csv and Plots/cluster.png
best_row = comp_df.loc[comp_df["Silhouette Score"].idxmax()]
best_algo = best_row["Algorithm"]
best_sil = float(best_row["Silhouette Score"])
centroids_df = None

if best_algo == "K-Means":
    best_assign = pd.read_csv(os.path.join(script_dir, "Output", "KMeans", "kmeans_hour_assignments.csv"))
    centroids_df = pd.read_csv(os.path.join(script_dir, "Output", "KMeans", "kmeans_cluster_summary.csv"))
elif best_algo == "DBSCAN":
    best_assign = pd.read_csv(os.path.join(script_dir, "Output", "DBSCAN", "dbscan_hour_assignments.csv"))
elif best_algo == "Hierarchical":
    best_lm = hier_best["Linkage_Method"]
    best_assign = pd.read_csv(os.path.join(script_dir, "Output", "Hierarchical", f"hierarchical_{best_lm}_hour_assignments.csv"))
else:
    best_c = int(fcm_best["C"])
    fcm_assign = pd.read_csv(os.path.join(script_dir, "Output", "FuzzyCMeans", f"fcm_membership_degrees_c{best_c}.csv"))
    best_assign = fcm_assign[["Hour", "Trip_Count", "Crisp_Cluster"]].rename(columns={"Crisp_Cluster": "Cluster"})
    centroids_df = pd.read_csv(os.path.join(script_dir, "Output", "FuzzyCMeans", f"fcm_cluster_summary_c{best_c}.csv"))

best_assign = assign_time_period_labels(best_assign)
best_assign["Algorithm"] = best_algo
out_csv = os.path.join(script_dir, "Output", "cluster.csv")
best_assign.to_csv(out_csv, index=False)
out_plot = plot_best_cluster_scatter(best_assign, best_algo, best_sil, centroids_df)

# Select overall best spatial method and output Plots/cluster_trips.png
best_sp_row = sp_comp_df.loc[sp_comp_df["Silhouette Score"].idxmax()]
best_sp_algo = best_sp_row["Algorithm"]
best_sp_sil = float(best_sp_row["Silhouette Score"])
sp_centroids_df = None

if best_sp_algo == "K-Means":
    best_trip_df = pd.read_csv(os.path.join(script_dir, "Output", "KMeans", "kmeans_trip_clusters.csv"))
    sp_centroids_df = pd.read_csv(os.path.join(script_dir, "Output", "KMeans", "kmeans_spatial_summary.csv"))
elif best_sp_algo == "DBSCAN":
    best_trip_df = pd.read_csv(os.path.join(script_dir, "Output", "DBSCAN", "dbscan_trip_clusters.csv"))
elif best_sp_algo == "Hierarchical":
    best_trip_df = pd.read_csv(os.path.join(script_dir, "Output", "Hierarchical", "hierarchical_trip_clusters.csv"))
else:
    best_trip_df = pd.read_csv(os.path.join(script_dir, "Output", "FuzzyCMeans", "fcm_trip_clusters.csv"))
    sp_centroids_df = pd.read_csv(os.path.join(script_dir, "Output", "FuzzyCMeans", "fcm_spatial_summary.csv"))

out_trip_plot = plot_best_spatial_scatter(best_trip_df, best_sp_algo, best_sp_sil, sp_centroids_df)

print(f"\nOverall Best 24-Hour Method: {best_algo} (Silhouette = {best_sil:.4f})")
print(f"Best 24-Hour assignment saved to: {out_csv}")
print(f"Best 24-Hour scatter plot saved to: {out_plot}")
print(f"Overall Best Spatial Method: {best_sp_algo} (Silhouette = {best_sp_sil:.4f})")
print(f"Best Spatial trip scatter plot saved to: {out_trip_plot}")

print("\n" + "=" * 60)
print("ALL CLUSTERING ALGORITHMS COMPLETED SUCCESSFULLY!")
print(f"  Plots folder:  {os.path.join(script_dir, 'Plots')}")
print(f"  Output folder: {os.path.join(script_dir, 'Output')}")
print("=" * 60)