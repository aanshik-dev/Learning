import os
import sys
import subprocess
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

script_dir = os.path.dirname(os.path.abspath(__file__))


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


# Plot overall best clustering scatter image in Plots/cluster.png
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
    plt.title(f"Best Clustering Result: {best_algo} (Silhouette = {best_sil:.4f})")
    plt.xticks(range(0, 24))
    plt.legend(loc="upper left")
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()
    out_plot = os.path.join(script_dir, "Plots", "cluster.png")
    plt.savefig(out_plot, dpi=300)
    plt.close()
    return out_plot


print("=" * 60)
print("UBER TRIPS CLUSTERING - COMPARATIVE ANALYSIS")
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
print("CROSS-ALGORITHM COMPARISON")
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
print("\nAlgorithm Comparison Table:")
print(comp_df.to_string(index=False))

os.makedirs(os.path.join(script_dir, "Output"), exist_ok=True)
os.makedirs(os.path.join(script_dir, "Plots"), exist_ok=True)
comp_df.to_csv(os.path.join(script_dir, "Output", "algorithm_comparison.csv"), index=False)

# Comparison bar chart - silhouette scores
plt.figure(figsize=(10, 6))
algos = comp_df["Algorithm"].tolist()
sils = comp_df["Silhouette Score"].tolist()
colors = ["steelblue", "coral", "mediumpurple", "mediumseagreen"]
bars = plt.bar(algos, sils, color=colors, edgecolor="k", linewidth=0.8)
for bar, val in zip(bars, sils):
    plt.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.008, f"{val:.4f}", ha="center", va="bottom", fontsize=11, fontweight="bold")
plt.xlabel("Clustering Algorithm")
plt.ylabel("Best Silhouette Score")
plt.title("Silhouette Score Comparison Across Algorithms")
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
plt.title("Number of Clusters Selected by Each Algorithm")
plt.ylim(0, max(kcs) + 1.5)
plt.grid(axis="y", linestyle="--", alpha=0.6)
plt.tight_layout()
plt.savefig(os.path.join(script_dir, "Plots", "algorithm_cluster_count_comparison.png"), dpi=300)
plt.close()

# Select overall best method and output Output/cluster.csv and Plots/cluster.png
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

print(f"\nOverall Best Method: {best_algo} (Silhouette Score = {best_sil:.4f})")
print(f"Best clustering assignment saved to: {out_csv}")
print(f"Best clustering scatter plot saved to: {out_plot}")

print(f"\nComparison outputs saved:")
print(f"  - {os.path.join(script_dir, 'Output', 'algorithm_comparison.csv')}")
print(f"  - {os.path.join(script_dir, 'Plots', 'algorithm_silhouette_comparison.png')}")
print(f"  - {os.path.join(script_dir, 'Plots', 'algorithm_cluster_count_comparison.png')}")

print("\n" + "=" * 60)
print("ALL CLUSTERING ALGORITHMS COMPLETED SUCCESSFULLY!")
print(f"  Plots folder:  {os.path.join(script_dir, 'Plots')}")
print(f"  Output folder: {os.path.join(script_dir, 'Output')}")
print("=" * 60)
