import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.cluster import DBSCAN as SK_DBSCAN
from sklearn.metrics import silhouette_score as sk_silhouette

script_dir = os.path.dirname(os.path.abspath(__file__))
plots_dir = os.path.join(script_dir, "Plots", "DBSCAN")
output_dir = os.path.join(script_dir, "Output", "DBSCAN")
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


# Manual DBSCAN implementation for 24-hour clustering
def run_dbscan(X, eps, min_pts):
    n = len(X)
    labels = np.full(n, -2)
    cluster_id = 0

    def get_neighbors(idx):
        dists = np.linalg.norm(X - X[idx], axis=1)
        return list(np.where(dists <= eps)[0])

    for i in range(n):
        if labels[i] != -2:
            continue
        neighbors = get_neighbors(i)
        if len(neighbors) < min_pts:
            labels[i] = -1
            continue
        labels[i] = cluster_id
        seed_set = list(neighbors)
        seed_set.remove(i)
        while seed_set:
            j = seed_set.pop(0)
            if labels[j] == -1:
                labels[j] = cluster_id
            if labels[j] != -2:
                continue
            labels[j] = cluster_id
            j_neighbors = get_neighbors(j)
            if len(j_neighbors) >= min_pts:
                seed_set.extend(j_neighbors)
        cluster_id += 1

    return labels


# Fast spatial DBSCAN for large NYC coordinate sample
def run_dbscan_spatial(X, eps, min_pts):
    model = SK_DBSCAN(eps=eps, min_samples=min_pts)
    return model.fit_predict(X)


# Silhouette score over core clustered points only (excluding noise = -1)
def silhouette_core(X, labels):
    mask = labels != -1
    if np.sum(mask) <= 2:
        return 0.0
    X_c = X[mask]
    l_c = labels[mask]
    unique = np.unique(l_c)
    if len(unique) <= 1 or len(unique) >= len(X_c):
        return 0.0
    if len(X_c) > 5000:
        return float(sk_silhouette(X_c, l_c, sample_size=5000, random_state=42))
    return float(sk_silhouette(X_c, l_c))


# Silhouette score across all points (includes noise = -1)
def silhouette_all(X, labels):
    unique = np.unique(labels)
    if len(unique) <= 1 or len(unique) >= len(X):
        return 0.0
    if len(X) > 5000:
        return float(sk_silhouette(X, labels, sample_size=5000, random_state=42))
    return float(sk_silhouette(X, labels))


# Grid search over eps and min_pts for 24-hour data
def grid_search(X_scaled, eps_values, min_pts_values):
    results = []
    for eps in eps_values:
        for mpts in min_pts_values:
            labels = run_dbscan(X_scaled, eps, mpts)
            unique_clusters = [c for c in np.unique(labels) if c != -1]
            n_clusters = len(unique_clusters)
            n_noise = int(np.sum(labels == -1))
            sil_c = silhouette_core(X_scaled, labels) if n_clusters > 1 else 0.0
            sil_a = silhouette_all(X_scaled, labels) if n_clusters > 1 else 0.0
            results.append({
                "eps": eps,
                "min_pts": mpts,
                "n_clusters": n_clusters,
                "n_noise": n_noise,
                "silhouette_core": round(sil_c, 4),
                "silhouette_all": round(sil_a, 4)
            })
    return pd.DataFrame(results)


# Grid search over eps and min_pts for spatial trip coordinates
def grid_search_spatial(X_latlon, eps_values, min_pts_values):
    results = []
    n = len(X_latlon)
    for eps in eps_values:
        for mpts in min_pts_values:
            labels = run_dbscan_spatial(X_latlon, eps, mpts)
            unique_clusters = [c for c in np.unique(labels) if c != -1]
            n_clusters = len(unique_clusters)
            n_noise = int(np.sum(labels == -1))
            sil_c = silhouette_core(X_latlon, labels) if n_clusters > 1 else 0.0
            sil_a = silhouette_all(X_latlon, labels) if n_clusters > 1 else 0.0
            results.append({
                "eps": eps,
                "min_pts": mpts,
                "n_clusters": n_clusters,
                "n_noise": n_noise,
                "noise_pct": round(n_noise / n * 100.0, 2),
                "silhouette_core": round(sil_c, 4),
                "silhouette_all": round(sil_a, 4)
            })
    return pd.DataFrame(results)


# Plot 24-hour scatter of clusters with distinct colors
def plot_scatter(X, labels, eps, min_pts, filename, title_suffix=""):
    unique_clusters = sorted([c for c in np.unique(labels) if c != -1])
    palette = plt.cm.tab10.colors

    plt.figure(figsize=(10, 6))
    for i, c in enumerate(unique_clusters):
        mask = labels == c
        plt.scatter(
            X[mask, 0], X[mask, 1],
            color=palette[i % len(palette)],
            label=f"Cluster {c}",
            s=110, edgecolors="k", linewidths=0.8, zorder=3
        )
    noise_mask = labels == -1
    if np.any(noise_mask):
        plt.scatter(
            X[noise_mask, 0], X[noise_mask, 1],
            c="gray", marker="X", s=110, label="Noise (-1)",
            edgecolors="k", linewidths=0.6, zorder=3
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
    title = f"DBSCAN 24-Hour Clusters (eps={eps}, min_pts={min_pts})"
    if title_suffix:
        title = f"{title} {title_suffix}"
    plt.title(title)
    plt.xticks(range(0, 24))
    plt.legend()
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, filename), dpi=300)
    plt.close()


# Plot trip count bars colored by DBSCAN cluster
def plot_trip_count_colored(hours_range, trip_counts, labels, eps, min_pts):
    unique_clusters = sorted([c for c in np.unique(labels) if c != -1])
    palette = plt.cm.tab10.colors
    cluster_color_map = {c: palette[i % len(palette)] for i, c in enumerate(unique_clusters)}

    bar_colors = []
    for h in hours_range:
        if labels[h] == -1:
            bar_colors.append("gray")
        else:
            bar_colors.append(cluster_color_map[labels[h]])

    plt.figure(figsize=(12, 6))
    plt.bar(hours_range, trip_counts, color=bar_colors, edgecolor="k", linewidth=0.5)
    for c in unique_clusters:
        plt.bar(0, 0, color=cluster_color_map[c], label=f"Cluster {c}")
    if np.any(labels == -1):
        plt.bar(0, 0, color="gray", label="Noise (-1)")
    plt.xlabel("Hour of Day")
    plt.ylabel("Number of Trips")
    plt.title(f"Uber Trips by Hour (DBSCAN eps={eps}, min_pts={min_pts})")
    plt.xticks(hours_range)
    plt.legend()
    plt.grid(axis="y", linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, "dbscan_trip_count_colored.png"), dpi=300)
    plt.close()


# Heatmap of grid search results
def plot_grid_search_heatmap(grid_df, eps_values, min_pts_values, title_prefix, filename):
    fig, axes = plt.subplots(1, 3, figsize=(17, 5))

    for ax, col, title, fmt in [
        (axes[0], "n_clusters", "Number of Clusters", "{:.0f}"),
        (axes[1], "n_noise", "Noise Points", "{:.0f}"),
        (axes[2], "silhouette_all", "Silhouette Score (All)", "{:.2f}")
    ]:
        pivot2 = grid_df.pivot(index="min_pts", columns="eps", values=col)
        im = ax.imshow(pivot2.values, cmap="YlGnBu", aspect="auto")
        ax.set_xticks(range(len(eps_values)))
        ax.set_xticklabels([str(e) for e in eps_values])
        ax.set_yticks(range(len(min_pts_values)))
        ax.set_yticklabels([str(m) for m in min_pts_values])
        ax.set_xlabel("eps")
        ax.set_ylabel("min_pts")
        ax.set_title(f"{title_prefix}: {title}")
        plt.colorbar(im, ax=ax)
        for r in range(len(min_pts_values)):
            for c in range(len(eps_values)):
                ax.text(c, r, fmt.format(pivot2.values[r, c]), ha="center", va="center", fontsize=8, color="black")
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, filename), dpi=300)
    plt.close()


# Plot NYC bounding-box spatial trip clusters (noise drawn first in light gray, dense clusters on top)
def plot_trip_geo_scatter(X_latlon, labels, eps, min_pts):
    unique_clusters = sorted([c for c in np.unique(labels) if c != -1])
    palette = plt.cm.tab10.colors

    plt.figure(figsize=(9.5, 7.5))
    noise_mask = labels == -1
    if np.any(noise_mask):
        plt.scatter(
            X_latlon[noise_mask, 1], X_latlon[noise_mask, 0],
            color="#cccccc", label=f"Noise ({np.sum(noise_mask):,} trips)",
            s=3, alpha=0.35, edgecolors="none", rasterized=True, zorder=1
        )
    for i, c in enumerate(unique_clusters):
        mask = labels == c
        plt.scatter(
            X_latlon[mask, 1], X_latlon[mask, 0],
            color=palette[i % len(palette)],
            label=f"Cluster {c} ({np.sum(mask):,} trips)",
            s=5, alpha=0.65, edgecolors="none", rasterized=True, zorder=2
        )
    plt.xlim(LON_MIN - 0.005, LON_MAX + 0.005)
    plt.ylim(LAT_MIN - 0.005, LAT_MAX + 0.005)
    plt.xlabel("Longitude")
    plt.ylabel("Latitude")
    plt.title(f"DBSCAN NYC Trip Clusters (eps={eps}, min_pts={min_pts}, N={len(X_latlon):,})")
    plt.legend(markerscale=3.0, loc="upper left", framealpha=0.92)
    plt.grid(True, linestyle="--", alpha=0.35)
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, "dbscan_trip_geo_scatter.png"), dpi=250)
    plt.close()


# Main execution function
def run():
    os.makedirs(plots_dir, exist_ok=True)
    os.makedirs(output_dir, exist_ok=True)
    print("=" * 60)
    print("DBSCAN CLUSTERING WITH VARYING EPS AND MIN_PTS")
    print("=" * 60)

    df, total_raw = load_and_filter_data()
    print(f"\nDataset loaded: {total_raw} raw rows -> {len(df)} rows inside NYC bounding box")

    # Part 1: 24-hour demand clustering
    hours = df["Hour"].values
    trip_counts = get_hourly_trip_counts(hours)
    X_hour = build_feature_matrix(trip_counts)
    hours_range = list(range(24))

    X_hour_scaled, _, _ = standardize(X_hour)
    eps_values = [0.3, 0.4, 0.5, 0.7, 1.0, 1.5]
    min_pts_values = [2, 3, 4, 5]
    print("\nRunning 24-hour DBSCAN grid search over eps and min_pts ...")
    grid_df = grid_search(X_hour_scaled, eps_values, min_pts_values)

    print("\n24-Hour Grid Search Results:")
    print(grid_df.to_string(index=False))
    grid_df.to_csv(os.path.join(output_dir, "dbscan_grid_search.csv"), index=False)

    valid = grid_df[(grid_df["n_clusters"] >= 2) & (grid_df["n_noise"] <= int(0.25 * len(X_hour)))]
    if len(valid) == 0:
        valid = grid_df[grid_df["n_clusters"] >= 2]
    best_row = valid.loc[valid["silhouette_all"].idxmax()]
    best_eps = float(best_row["eps"])
    best_mpts = int(best_row["min_pts"])

    final_labels_h = run_dbscan(X_hour_scaled, best_eps, best_mpts)
    final_sil_all_h = silhouette_all(X_hour_scaled, final_labels_h)
    final_sil_core_h = silhouette_core(X_hour_scaled, final_labels_h)
    unique_clusters_h = [c for c in np.unique(final_labels_h) if c != -1]
    n_clusters_h = len(unique_clusters_h)
    n_noise_h = int(np.sum(final_labels_h == -1))

    print(f"\nFinal 24-Hour DBSCAN (eps={best_eps}, min_pts={best_mpts}):")
    print(f"  Clusters: {n_clusters_h}, Noise: {n_noise_h}, Sil(All): {final_sil_all_h:.4f}, Sil(Core): {final_sil_core_h:.4f}")

    cluster_rows = []
    for c in unique_clusters_h:
        mask = final_labels_h == c
        c_hours = [h for h in hours_range if mask[h]]
        avg_trips = float(np.mean(trip_counts[mask]))
        cluster_rows.append({
            "Cluster": c,
            "Hours": str(c_hours),
            "Size (hours)": int(np.sum(mask)),
            "Avg Trip Count": round(avg_trips, 2)
        })
        print(f"  Cluster {c}: Hours={c_hours}, Avg Trips={avg_trips:.0f}")
    if n_noise_h > 0:
        noise_hours = [h for h in hours_range if final_labels_h[h] == -1]
        print(f"  Noise: Hours={noise_hours}")

    cluster_df = pd.DataFrame(cluster_rows)
    hour_output = pd.DataFrame({
        "Hour": hours_range,
        "Trip_Count": [int(trip_counts[h]) for h in hours_range],
        "Cluster": [int(final_labels_h[h]) for h in hours_range]
    })

    cluster_df.to_csv(os.path.join(output_dir, "dbscan_cluster_summary.csv"), index=False)
    hour_output.to_csv(os.path.join(output_dir, "dbscan_hour_assignments.csv"), index=False)

    plot_scatter(X_hour, final_labels_h, best_eps, best_mpts, "dbscan_scatter.png", "(Best Config)")
    plot_trip_count_colored(hours_range, trip_counts, final_labels_h, best_eps, best_mpts)
    plot_grid_search_heatmap(grid_df, eps_values, min_pts_values, "24h DBSCAN", "dbscan_grid_search_heatmap.png")

    for eps_alt, mpts_alt in [(0.3, 3), (0.5, 5)]:
        alt_labels = run_dbscan(X_hour_scaled, eps_alt, mpts_alt)
        fname = f"dbscan_scatter_eps{str(eps_alt).replace('.', '_')}_mpts{mpts_alt}.png"
        plot_scatter(X_hour, alt_labels, eps_alt, mpts_alt, fname, "(Alternate)")

    # Part 2: Spatial trip clustering on NYC bounding-box sample
    sample_n = min(30000, len(df))
    sample_df = df.sample(n=sample_n, random_state=42).copy().reset_index(drop=True)
    X_spatial = sample_df[["Lat", "Lon"]].values

    eps_sp = [0.004, 0.006, 0.008, 0.010]
    mpts_sp = [30, 50, 80, 100]
    print(f"\nRunning spatial DBSCAN grid search on {sample_n:,} sampled NYC trips ...")
    sp_grid_df = grid_search_spatial(X_spatial, eps_sp, mpts_sp)
    print("\nSpatial DBSCAN Grid Search:")
    print(sp_grid_df.to_string(index=False))
    sp_grid_df.to_csv(os.path.join(output_dir, "dbscan_spatial_grid_search.csv"), index=False)

    valid_sp = sp_grid_df[(sp_grid_df["n_clusters"] >= 2) & (sp_grid_df["noise_pct"] <= 20.0)]
    if len(valid_sp) == 0:
        valid_sp = sp_grid_df[sp_grid_df["n_clusters"] >= 2]
    best_sp_row = valid_sp.loc[valid_sp["silhouette_all"].idxmax()]
    best_eps_sp = float(best_sp_row["eps"])
    best_mpts_sp = int(best_sp_row["min_pts"])

    labels_sp = run_dbscan_spatial(X_spatial, best_eps_sp, best_mpts_sp)
    sil_all_sp = silhouette_all(X_spatial, labels_sp)
    sil_core_sp = silhouette_core(X_spatial, labels_sp)
    unique_sp = sorted([c for c in np.unique(labels_sp) if c != -1])

    print(f"\nBest Spatial DBSCAN (eps={best_eps_sp}, min_pts={best_mpts_sp}):")
    print(f"  Clusters: {len(unique_sp)}, Noise: {np.sum(labels_sp == -1):,} ({np.mean(labels_sp == -1)*100:.1f}%), Sil(All): {sil_all_sp:.4f}, Sil(Core): {sil_core_sp:.4f}")

    sp_rows = []
    for c in unique_sp:
        mask = labels_sp == c
        sp_rows.append({
            "Spatial_Cluster": int(c),
            "Trip_Count": int(np.sum(mask)),
            "Pct_Trips": round(float(np.sum(mask)) / sample_n * 100.0, 2),
            "Mean_Lat": round(float(np.mean(X_spatial[mask, 0])), 5),
            "Mean_Lon": round(float(np.mean(X_spatial[mask, 1])), 5)
        })
    sp_summary_df = pd.DataFrame(sp_rows)

    sample_df["Time_Cluster"] = sample_df["Hour"].map(lambda h: int(final_labels_h[h]))
    sample_df["Spatial_Cluster"] = labels_sp

    sp_summary_df.to_csv(os.path.join(output_dir, "dbscan_spatial_summary.csv"), index=False)
    sample_df[["Date/Time", "Hour", "Lat", "Lon", "Time_Cluster", "Spatial_Cluster"]].to_csv(
        os.path.join(output_dir, "dbscan_trip_clusters.csv"), index=False
    )

    plot_grid_search_heatmap(sp_grid_df, eps_sp, mpts_sp, "Spatial DBSCAN", "dbscan_spatial_grid_heatmap.png")
    plot_trip_geo_scatter(X_spatial, labels_sp, best_eps_sp, best_mpts_sp)

    print(f"\nOutputs saved to {output_dir}")
    print(f"Plots saved to {plots_dir}")

    return final_labels_h, trip_counts, n_clusters_h, final_sil_all_h, cluster_df, len(unique_sp), sil_all_sp


if __name__ == "__main__":
    run()
