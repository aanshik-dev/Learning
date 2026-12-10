import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.cluster.hierarchy import dendrogram, linkage, fcluster
from sklearn.metrics import silhouette_score as sk_silhouette

script_dir = os.path.dirname(os.path.abspath(__file__))
plots_dir = os.path.join(script_dir, "Plots", "Hierarchical")
output_dir = os.path.join(script_dir, "Output", "Hierarchical")
os.makedirs(plots_dir, exist_ok=True)
os.makedirs(output_dir, exist_ok=True)

LAT_MIN, LAT_MAX = 40.50, 40.91
LON_MIN, LON_MAX = -74.05, -73.80


# Load uber-pickups-apr14.csv, parse datetime, and apply NYC bounding box filter
def load_and_filter_data():
    csv_path = os.path.join(script_dir, "Dataset", "uber-pickups-apr14.csv")
    df = pd.read_csv(csv_path)
    total_raw = len(df)
    df = df[
        (df["Lat"] >= LAT_MIN) & (df["Lat"] <= LAT_MAX) &
        (df["Lon"] >= LON_MIN) & (df["Lon"] <= LON_MAX)
    ].copy().reset_index(drop=True)
    dt = pd.to_datetime(df["Date/Time"], format="%m/%d/%Y %H:%M")
    df["Hour"] = dt.dt.hour
    return df, total_raw


# Count trips per hour
def get_hourly_trip_counts(hours):
    return np.bincount(hours, minlength=24).astype(float)


# Build feature matrix
def build_feature_matrix(trip_counts):
    return np.array([[h, trip_counts[h]] for h in range(24)], dtype=float)


# Standardize features
def standardize(X):
    mean = np.mean(X, axis=0)
    std = np.std(X, axis=0)
    std[std == 0] = 1.0
    return (X - mean) / std, mean, std


# Compute silhouette score (excluding self, 0 for singletons)
def silhouette_score(X, labels):
    unique = np.unique(labels)
    if len(unique) <= 1 or len(unique) >= len(X):
        return 0.0
    return float(sk_silhouette(X, labels))


# Plot 24-hour dendrogram
def plot_dendrogram(Z, labels_x, linkage_method):
    plt.figure(figsize=(14, 6))
    dendrogram(
        Z,
        labels=[f"H{h}" for h in labels_x],
        leaf_rotation=0,
        leaf_font_size=10,
        color_threshold=0.7 * max(Z[:, 2])
    )
    plt.xlabel("Hour of Day")
    plt.ylabel("Linkage Distance")
    plt.title(f"Hierarchical 24-Hour Dendrogram ({linkage_method.capitalize()} Linkage)")
    plt.grid(axis="y", linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, f"hierarchical_dendrogram_{linkage_method}.png"), dpi=300)
    plt.close()


# Plot truncated spatial dendrogram (last 30 merges)
def plot_spatial_dendrogram(Z, linkage_method):
    plt.figure(figsize=(13, 5.5))
    dendrogram(
        Z,
        truncate_mode="lastp",
        p=30,
        leaf_rotation=90,
        leaf_font_size=9,
        show_contracted=True,
        color_threshold=0.65 * max(Z[:, 2])
    )
    plt.xlabel("Cluster Size (Contracted Leaf Nodes)")
    plt.ylabel("Linkage Distance")
    plt.title(f"Spatial Hierarchical Dendrogram - Last 30 Merges ({linkage_method.capitalize()} Linkage)")
    plt.grid(axis="y", linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, f"hierarchical_spatial_dendrogram_{linkage_method}.png"), dpi=300)
    plt.close()


# Plot 24-hour scatter of clusters with distinct colors
def plot_scatter(X, labels, k, linkage_method, filename=None):
    unique = sorted(np.unique(labels))
    palette = plt.cm.tab10.colors
    plt.figure(figsize=(10, 6))
    for i, c in enumerate(unique):
        mask = labels == c
        plt.scatter(
            X[mask, 0], X[mask, 1],
            color=palette[i % len(palette)],
            label=f"Cluster {c}",
            s=110, edgecolors="k", linewidths=0.8, zorder=3
        )
    for idx in range(len(X)):
        plt.annotate(
            str(int(X[idx, 0])),
            (X[idx, 0], X[idx, 1]),
            textcoords="offset points", xytext=(0, 8),
            ha="center", fontsize=8, color="#222222"
        )
    plt.xlabel("Hour of Day")
    plt.ylabel("Trip Count")
    plt.title(f"Hierarchical 24-Hour Cluster Scatter (K={k}, {linkage_method.capitalize()} Linkage)")
    plt.xticks(range(0, 24))
    plt.legend()
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()
    if filename is None:
        filename = f"hierarchical_scatter_{linkage_method}_k{k}.png"
    plt.savefig(os.path.join(plots_dir, filename), dpi=300)
    plt.close()


# Plot trip count bars colored by cluster
def plot_trip_count_colored(hours_range, trip_counts, labels, k, linkage_method):
    unique = sorted(np.unique(labels))
    palette = plt.cm.tab10.colors
    color_map = {c: palette[i % len(palette)] for i, c in enumerate(unique)}
    bar_colors = [color_map[labels[h]] for h in hours_range]
    plt.figure(figsize=(12, 6))
    plt.bar(hours_range, trip_counts, color=bar_colors, edgecolor="k", linewidth=0.5)
    for c in unique:
        plt.bar(0, 0, color=color_map[c], label=f"Cluster {c}")
    plt.xlabel("Hour of Day")
    plt.ylabel("Number of Trips")
    plt.title(f"Uber Trips by Hour (Hierarchical K={k}, {linkage_method.capitalize()} Linkage)")
    plt.xticks(hours_range)
    plt.legend()
    plt.grid(axis="y", linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, f"hierarchical_trip_colored_{linkage_method}_k{k}.png"), dpi=300)
    plt.close()


# Compare silhouette across K values
def plot_silhouette_vs_k(k_range, sil_scores, linkage_method):
    plt.figure(figsize=(8, 5))
    plt.plot(k_range, sil_scores, marker="o", color="purple", linewidth=2)
    plt.xlabel("Number of Clusters (K)")
    plt.ylabel("Average Silhouette Score")
    plt.title(f"Hierarchical 24-Hour Silhouette vs K ({linkage_method.capitalize()} Linkage)")
    plt.xticks(k_range)
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, f"hierarchical_silhouette_vs_k_{linkage_method}.png"), dpi=300)
    plt.close()


# Plot NYC bounding-box trip scatter colored by hierarchical spatial cluster
def plot_trip_geo_scatter(X_latlon, labels, k, linkage_method, filename):
    unique = sorted(np.unique(labels))
    palette = plt.cm.tab10.colors
    plt.figure(figsize=(9.5, 7.5))
    for i, c in enumerate(unique):
        mask = labels == c
        plt.scatter(
            X_latlon[mask, 1], X_latlon[mask, 0],
            color=palette[i % len(palette)],
            label=f"Cluster {c} ({np.sum(mask):,} trips)",
            s=10, alpha=0.65, edgecolors="none", rasterized=True
        )
    plt.xlim(LON_MIN - 0.005, LON_MAX + 0.005)
    plt.ylim(LAT_MIN - 0.005, LAT_MAX + 0.005)
    plt.xlabel("Longitude")
    plt.ylabel("Latitude")
    plt.title(f"Hierarchical NYC Trip Clusters ({linkage_method.capitalize()} Linkage, K={k}, N={len(X_latlon):,})")
    plt.legend(markerscale=2.5, loc="upper left", framealpha=0.92)
    plt.grid(True, linestyle="--", alpha=0.35)
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, filename), dpi=250)
    plt.close()


# Main execution function
def run():
    os.makedirs(plots_dir, exist_ok=True)
    os.makedirs(output_dir, exist_ok=True)
    print("=" * 60)
    print("HIERARCHICAL AGGLOMERATIVE CLUSTERING WITH DENDROGRAM")
    print("=" * 60)

    df, total_raw = load_and_filter_data()
    print(f"\nDataset loaded: {total_raw} raw rows -> {len(df)} rows inside NYC bounding box")

    # Part 1: 24-hour demand clustering
    hours = df["Hour"].values
    trip_counts = get_hourly_trip_counts(hours)
    X_hour = build_feature_matrix(trip_counts)
    hours_range = list(range(24))
    X_hour_scaled, _, _ = standardize(X_hour)

    linkage_methods = ["single", "complete", "centroid", "average"]
    comp_rows = []

    for linkage_method in linkage_methods:
        print(f"\n--- 24-Hour Linkage Method: {linkage_method.upper()} ---")
        Z = linkage(X_hour_scaled, method=linkage_method)
        plot_dendrogram(Z, hours_range, linkage_method)

        k_range = list(range(2, 9))
        sil_scores = []
        for k in k_range:
            labels_k = fcluster(Z, k, criterion="maxclust")
            sil_scores.append(silhouette_score(X_hour_scaled, labels_k))

        plot_silhouette_vs_k(k_range, sil_scores, linkage_method)
        best_k = k_range[int(np.argmax(sil_scores))]
        final_labels = fcluster(Z, best_k, criterion="maxclust")
        final_sil = silhouette_score(X_hour_scaled, final_labels)
        print(f"  Best K: {best_k}, Silhouette: {final_sil:.4f}")

        cluster_rows = []
        for c in sorted(np.unique(final_labels)):
            mask = final_labels == c
            c_hours = [h for h in hours_range if mask[h]]
            avg_trips = float(np.mean(trip_counts[mask]))
            cluster_rows.append({
                "Linkage": linkage_method,
                "Cluster": int(c),
                "Hours": str(c_hours),
                "Size (hours)": int(np.sum(mask)),
                "Avg Trip Count": round(avg_trips, 2)
            })
            print(f"    Cluster {c}: Hours={c_hours}, Avg Trips={avg_trips:.0f}")

        cluster_df = pd.DataFrame(cluster_rows)
        hour_output = pd.DataFrame({
            "Hour": hours_range,
            "Trip_Count": [int(trip_counts[h]) for h in hours_range],
            "Cluster": [int(final_labels[h]) for h in hours_range]
        })

        cluster_df.to_csv(os.path.join(output_dir, f"hierarchical_{linkage_method}_cluster_summary.csv"), index=False)
        hour_output.to_csv(os.path.join(output_dir, f"hierarchical_{linkage_method}_hour_assignments.csv"), index=False)
        pd.DataFrame({"K": k_range, "Silhouette": sil_scores}).to_csv(
            os.path.join(output_dir, f"hierarchical_{linkage_method}_silhouette_vs_k.csv"), index=False
        )

        plot_scatter(X_hour, final_labels, best_k, linkage_method)
        plot_trip_count_colored(hours_range, trip_counts, final_labels, best_k, linkage_method)

        comp_rows.append({
            "Linkage_Method": linkage_method,
            "Best_K": best_k,
            "Best_Silhouette": round(final_sil, 4)
        })

    print("\n--- 24-Hour Linkage Method Comparison ---")
    comp_df = pd.DataFrame(comp_rows)
    print(comp_df.to_string(index=False))
    comp_df.to_csv(os.path.join(output_dir, "hierarchical_linkage_comparison.csv"), index=False)

    plt.figure(figsize=(8, 5))
    bars = plt.bar(
        comp_df["Linkage_Method"],
        comp_df["Best_Silhouette"],
        color=["steelblue", "coral", "mediumpurple", "mediumseagreen"],
        edgecolor="k"
    )
    for bar, val in zip(bars, comp_df["Best_Silhouette"]):
        plt.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.01, f"{val:.4f}", ha="center", va="bottom", fontsize=10, fontweight="bold")
    plt.xlabel("Linkage Method")
    plt.ylabel("Best Silhouette Score")
    plt.title("Hierarchical 24-Hour Clustering: Linkage Method Comparison")
    plt.ylim(0, max(comp_df["Best_Silhouette"]) + 0.1)
    plt.grid(axis="y", linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, "hierarchical_linkage_comparison.png"), dpi=300)
    plt.close()

    best_lm_row = comp_df.loc[comp_df["Best_Silhouette"].idxmax()]
    best_lm_h = best_lm_row["Linkage_Method"]
    best_k_h = int(best_lm_row["Best_K"])
    Z_best_h = linkage(X_hour_scaled, method=best_lm_h)
    best_labels_h = fcluster(Z_best_h, best_k_h, criterion="maxclust")
    best_sil_h = silhouette_score(X_hour_scaled, best_labels_h)
    plot_scatter(X_hour, best_labels_h, best_k_h, best_lm_h, filename="hierarchical_scatter.png")

    # Part 2: Spatial trip clustering on 4,000 sampled NYC trips
    sample_n = min(4000, len(df))
    sample_df = df.sample(n=sample_n, random_state=42).copy().reset_index(drop=True)
    X_spatial = sample_df[["Lat", "Lon"]].values

    print(f"\nRunning Spatial Hierarchical Clustering on {sample_n:,} sampled NYC trips ...")
    sp_comp_rows = []
    sp_k = 4
    best_sp_balanced_sil = -1.0
    best_sp_lm = "complete"
    best_sp_labels = None

    for lm in linkage_methods:
        Z_sp = linkage(X_spatial, method=lm)
        plot_spatial_dendrogram(Z_sp, lm)

        labels_k4 = fcluster(Z_sp, sp_k, criterion="maxclust")
        sil_k4 = silhouette_score(X_spatial, labels_k4)
        counts_k4 = np.bincount(labels_k4)[1:]
        second_largest = sorted(counts_k4.tolist(), reverse=True)[1] if len(counts_k4) >= 2 else 0
        is_balanced = second_largest >= int(0.05 * sample_n)

        sp_comp_rows.append({
            "Linkage_Method": lm,
            "K": sp_k,
            "Silhouette": round(sil_k4, 4),
            "Cluster_Sizes": str(sorted(counts_k4.tolist(), reverse=True)),
            "Balanced_Zones": is_balanced
        })
        print(f"  Spatial {lm:8s} (K={sp_k}): Sil={sil_k4:.4f}, Sizes={sorted(counts_k4.tolist(), reverse=True)}")

        plot_trip_geo_scatter(
            X_spatial, labels_k4, sp_k, lm,
            filename=f"hierarchical_trip_geo_scatter_{lm}_k{sp_k}.png"
        )

        if is_balanced and sil_k4 > best_sp_balanced_sil:
            best_sp_balanced_sil = sil_k4
            best_sp_lm = lm
            best_sp_labels = labels_k4

    if best_sp_labels is None:
        Z_fallback = linkage(X_spatial, method="complete")
        best_sp_labels = fcluster(Z_fallback, sp_k, criterion="maxclust")
        best_sp_balanced_sil = silhouette_score(X_spatial, best_sp_labels)
        best_sp_lm = "complete"

    sp_comp_df = pd.DataFrame(sp_comp_rows)
    sp_comp_df.to_csv(os.path.join(output_dir, "hierarchical_spatial_linkage_comparison.csv"), index=False)

    plt.figure(figsize=(8, 5))
    bars2 = plt.bar(
        sp_comp_df["Linkage_Method"],
        sp_comp_df["Silhouette"],
        color=["steelblue", "coral", "mediumpurple", "mediumseagreen"],
        edgecolor="k"
    )
    for bar, val in zip(bars2, sp_comp_df["Silhouette"]):
        plt.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.01, f"{val:.4f}", ha="center", va="bottom", fontsize=10, fontweight="bold")
    plt.xlabel("Linkage Method")
    plt.ylabel("Spatial Silhouette Score (K=4)")
    plt.title("Spatial Hierarchical Clustering: Linkage Method Comparison")
    plt.ylim(0, max(sp_comp_df["Silhouette"]) + 0.12)
    plt.grid(axis="y", linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, "hierarchical_spatial_linkage_comparison.png"), dpi=300)
    plt.close()

    plot_trip_geo_scatter(
        X_spatial, best_sp_labels, sp_k, best_sp_lm,
        filename="hierarchical_trip_geo_scatter.png"
    )

    sample_df["Time_Cluster"] = sample_df["Hour"].map(lambda h: int(best_labels_h[h]))
    sample_df["Spatial_Cluster"] = best_sp_labels
    sample_df[["Date/Time", "Hour", "Lat", "Lon", "Time_Cluster", "Spatial_Cluster"]].to_csv(
        os.path.join(output_dir, "hierarchical_trip_clusters.csv"), index=False
    )

    print(f"\nBest 24-Hour Linkage: {best_lm_h} (K={best_k_h}, Sil={best_sil_h:.4f})")
    print(f"Best Balanced Spatial Linkage: {best_sp_lm} (K={sp_k}, Sil={best_sp_balanced_sil:.4f})")
    print(f"Outputs saved to {output_dir}")
    print(f"Plots saved to {plots_dir}")

    return best_labels_h, trip_counts, best_k_h, best_sil_h, comp_df, sp_k, best_sp_balanced_sil


if __name__ == "__main__":
    run()
