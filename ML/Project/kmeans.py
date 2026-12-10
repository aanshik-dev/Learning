import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.metrics import silhouette_score as sk_silhouette

script_dir = os.path.dirname(os.path.abspath(__file__))
plots_dir = os.path.join(script_dir, "Plots", "KMeans")
output_dir = os.path.join(script_dir, "Output", "KMeans")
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
    df["DayOfWeek"] = dt.dt.dayofweek
    return df, total_raw


# Count trips per hour to get trip frequency distribution
def get_hourly_trip_counts(hours):
    counts = np.bincount(hours, minlength=24).astype(float)
    return counts


# Build feature matrix: each row = [hour, trip_count_for_that_hour]
def build_feature_matrix(trip_counts):
    return np.array([[h, trip_counts[h]] for h in range(24)], dtype=float)


# Standardize features
def standardize(X):
    mean = np.mean(X, axis=0)
    std = np.std(X, axis=0)
    std[std == 0] = 1.0
    return (X - mean) / std, mean, std


# Initialize centroids using K-Means++
def init_kmeans_pp(X, k, seed=42):
    rng = np.random.RandomState(seed)
    n = len(X)
    centroids = np.empty((k, X.shape[1]), dtype=float)
    centroids[0] = X[rng.randint(n)]
    closest_dist_sq = np.sum((X - centroids[0]) ** 2, axis=1)
    for i in range(1, k):
        total = np.sum(closest_dist_sq)
        if total <= 0:
            centroids[i] = X[rng.randint(n)]
            continue
        probs = closest_dist_sq / total
        next_idx = rng.choice(n, p=probs)
        centroids[i] = X[next_idx]
        new_dist_sq = np.sum((X - centroids[i]) ** 2, axis=1)
        closest_dist_sq = np.minimum(closest_dist_sq, new_dist_sq)
    return centroids


# Run K-Means clustering with K-Means++ initialization
def run_kmeans(X, k, max_iter=150, tol=1e-5, seed=42):
    rng = np.random.RandomState(seed)
    centroids = init_kmeans_pp(X, k, seed=seed)
    x_sq = np.sum(X ** 2, axis=1, keepdims=True)

    for _ in range(max_iter):
        c_sq = np.sum(centroids ** 2, axis=1, keepdims=True).T
        dists_sq = np.maximum(x_sq - 2.0 * np.dot(X, centroids.T) + c_sq, 0.0)
        labels = np.argmin(dists_sq, axis=1)

        new_centroids = np.zeros_like(centroids)
        for i in range(k):
            mask = labels == i
            if np.any(mask):
                new_centroids[i] = X[mask].mean(axis=0)
            else:
                new_centroids[i] = X[rng.randint(len(X))]

        if np.linalg.norm(new_centroids - centroids) < tol:
            centroids = new_centroids
            break
        centroids = new_centroids

    c_sq = np.sum(centroids ** 2, axis=1, keepdims=True).T
    dists_sq = np.maximum(x_sq - 2.0 * np.dot(X, centroids.T) + c_sq, 0.0)
    labels = np.argmin(dists_sq, axis=1)
    ssd = float(np.sum(np.min(dists_sq, axis=1)))
    return centroids, labels, ssd


# Compute silhouette score (excluding self, 0 for singletons)
def silhouette_score(X, labels):
    unique = np.unique(labels)
    if len(unique) <= 1 or len(unique) >= len(X):
        return 0.0
    if len(X) > 5000:
        return float(sk_silhouette(X, labels, sample_size=5000, random_state=42))
    return float(sk_silhouette(X, labels))


# Elbow method: run K-Means for k in k_range, track SSD
def elbow_method(X, k_range):
    ssds = []
    sil_scores = []
    for k in k_range:
        _, labels_k, ssd = run_kmeans(X, k)
        ssds.append(ssd)
        sil_scores.append(silhouette_score(X, labels_k))
    return ssds, sil_scores


# Plot elbow curve
def plot_elbow(k_range, ssds, title, filename):
    plt.figure(figsize=(8, 5))
    plt.plot(k_range, ssds, marker="o", color="steelblue", linewidth=2)
    plt.xlabel("Number of Clusters (K)")
    plt.ylabel("Sum of Squared Distances (SSD / Distortion)")
    plt.title(title)
    plt.xticks(k_range)
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, filename), dpi=300)
    plt.close()


# Plot silhouette scores vs K
def plot_silhouette_vs_k(k_range, sil_scores, title, filename):
    plt.figure(figsize=(8, 5))
    plt.plot(k_range, sil_scores, marker="s", color="green", linewidth=2)
    plt.xlabel("Number of Clusters (K)")
    plt.ylabel("Average Silhouette Score")
    plt.title(title)
    plt.xticks(k_range)
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, filename), dpi=300)
    plt.close()


# Plot 24-hour scatter of cluster assignments
def plot_scatter(X, labels, centroids, k):
    palette = plt.cm.tab10.colors
    plt.figure(figsize=(10, 6))
    for i in range(k):
        mask = labels == i
        plt.scatter(
            X[mask, 0], X[mask, 1],
            color=palette[i % len(palette)],
            label=f"Cluster {i}",
            s=110, edgecolors="k", linewidths=0.8, zorder=3
        )
    for idx in range(len(X)):
        plt.annotate(
            str(int(X[idx, 0])),
            (X[idx, 0], X[idx, 1]),
            textcoords="offset points", xytext=(0, 8),
            ha="center", fontsize=8, color="#222222"
        )
    plt.scatter(
        centroids[:, 0], centroids[:, 1],
        c="red", marker="X", s=220, label="Centroids",
        edgecolors="black", linewidths=1.5, zorder=4
    )
    plt.xlabel("Hour of Day")
    plt.ylabel("Trip Count")
    plt.title(f"K-Means 24-Hour Demand Clusters (K={k})")
    plt.xticks(range(0, 24))
    plt.legend()
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, "kmeans_scatter.png"), dpi=300)
    plt.close()


# Plot cluster label per hour as bar chart
def plot_hourly_cluster_bar(hours_range, labels, k):
    palette = plt.cm.tab10.colors
    bar_colors = [palette[labels[h] % len(palette)] for h in hours_range]
    plt.figure(figsize=(12, 5))
    plt.bar(hours_range, [1] * 24, color=bar_colors, edgecolor="k", linewidth=0.5)
    for i in range(k):
        plt.bar(0, 0, color=palette[i % len(palette)], label=f"Cluster {i}")
    plt.xlabel("Hour of Day")
    plt.ylabel("Cluster Assignment")
    plt.title("K-Means: Cluster Assignment per Hour")
    plt.xticks(hours_range)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, "kmeans_hourly_cluster_bar.png"), dpi=300)
    plt.close()


# Plot trip count distribution with cluster coloring
def plot_trip_count_by_hour(hours_range, trip_counts, labels, k):
    palette = plt.cm.tab10.colors
    bar_colors = [palette[labels[h] % len(palette)] for h in hours_range]
    plt.figure(figsize=(12, 6))
    plt.bar(hours_range, trip_counts, color=bar_colors, edgecolor="k", linewidth=0.5)
    for i in range(k):
        plt.bar(0, 0, color=palette[i % len(palette)], label=f"Cluster {i}")
    plt.xlabel("Hour of Day")
    plt.ylabel("Number of Trips")
    plt.title("Uber Trips by Hour (K-Means Cluster Coloring)")
    plt.xticks(hours_range)
    plt.legend()
    plt.grid(axis="y", linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, "kmeans_trip_count_colored.png"), dpi=300)
    plt.close()


# Plot NYC bounding-box trip scatter colored by spatial cluster with centroids
def plot_trip_geo_scatter(X_latlon, labels, centroids, k, title, filename):
    palette = plt.cm.tab10.colors
    plt.figure(figsize=(9.5, 7.5))
    for i in range(k):
        mask = labels == i
        plt.scatter(
            X_latlon[mask, 1], X_latlon[mask, 0],
            color=palette[i % len(palette)],
            label=f"Cluster {i} ({np.sum(mask):,} trips)",
            s=4, alpha=0.55, edgecolors="none", rasterized=True
        )
    if centroids is not None:
        plt.scatter(
            centroids[:, 1], centroids[:, 0],
            c="red", marker="X", s=220, label="Centroids",
            edgecolors="black", linewidths=1.5, zorder=5
        )
    plt.xlim(LON_MIN - 0.005, LON_MAX + 0.005)
    plt.ylim(LAT_MIN - 0.005, LAT_MAX + 0.005)
    plt.xlabel("Longitude")
    plt.ylabel("Latitude")
    plt.title(title)
    leg = plt.legend(loc="upper left", framealpha=0.92)
    for idx_h, handle in enumerate(leg.legend_handles):
        if idx_h == len(leg.legend_handles) - 1 and centroids is not None:
            handle.set_sizes([80])
        else:
            handle.set_sizes([45])
    plt.grid(True, linestyle="--", alpha=0.35)
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, filename), dpi=250)
    plt.close()


# Plot 2x2 time-based NYC pickup clusters across hours of day
def plot_time_based_clusters(sample_df, k_time=5):
    windows = [
        ("Late Night (11 PM - 5 AM)", (sample_df["Hour"] >= 23) | (sample_df["Hour"] < 5)),
        ("Morning Rush (6 AM - 10 AM)", (sample_df["Hour"] >= 6) & (sample_df["Hour"] < 10)),
        ("Daytime (10 AM - 4 PM)", (sample_df["Hour"] >= 10) & (sample_df["Hour"] < 16)),
        ("Evening Peak (5 PM - 10 PM)", (sample_df["Hour"] >= 17) & (sample_df["Hour"] < 22)),
    ]
    palette = plt.cm.tab10.colors
    fig, axes = plt.subplots(2, 2, figsize=(13, 10))
    rows = []

    for ax, (win_name, mask) in zip(axes.flatten(), windows):
        sub = sample_df[mask]
        X_sub = sub[["Lat", "Lon"]].values
        if len(X_sub) > 25000:
            idx = np.random.RandomState(42).choice(len(X_sub), 25000, replace=False)
            X_plot = X_sub[idx]
        else:
            X_plot = X_sub
        centroids, labels, ssd = run_kmeans(X_plot, k_time, seed=42)
        sil = silhouette_score(X_plot, labels)
        rows.append({
            "Time_Window": win_name,
            "Trips_in_Window": len(sub),
            "Sample_Plotted": len(X_plot),
            "K": k_time,
            "Silhouette": round(sil, 4),
            "SSD": round(ssd, 4)
        })
        for i in range(k_time):
            cmask = labels == i
            ax.scatter(
                X_plot[cmask, 1], X_plot[cmask, 0],
                color=palette[i % len(palette)],
                s=4, alpha=0.55, edgecolors="none", rasterized=True
            )
        ax.scatter(
            centroids[:, 1], centroids[:, 0],
            c="red", marker="X", s=130, edgecolors="black", linewidths=1.2, zorder=5
        )
        ax.set_xlim(LON_MIN - 0.005, LON_MAX + 0.005)
        ax.set_ylim(LAT_MIN - 0.005, LAT_MAX + 0.005)
        ax.set_title(f"{win_name} (K={k_time}, Sil={sil:.3f})")
        ax.set_xlabel("Longitude")
        ax.set_ylabel("Latitude")
        ax.grid(True, linestyle="--", alpha=0.35)

    plt.suptitle("K-Means Time-Based Spatial Trip Clusters Across NYC", fontsize=13, fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, "kmeans_time_based_trip_clusters.png"), dpi=250)
    plt.close()
    return pd.DataFrame(rows)


# Main execution function
def run():
    os.makedirs(plots_dir, exist_ok=True)
    os.makedirs(output_dir, exist_ok=True)
    print("=" * 60)
    print("K-MEANS CLUSTERING WITH ELBOW METHOD")
    print("=" * 60)

    df, total_raw = load_and_filter_data()
    print(f"\nDataset loaded: {total_raw} raw rows -> {len(df)} rows inside NYC bounding box")

    # Part 1: 24-hour demand clustering
    hours = df["Hour"].values
    trip_counts = get_hourly_trip_counts(hours)
    X_hour = build_feature_matrix(trip_counts)
    hours_range = list(range(24))

    print("\nHourly trip counts (hour: count):")
    for h in hours_range:
        print(f"  Hour {h:02d}: {int(trip_counts[h])} trips")

    X_hour_scaled, mean_h, std_h = standardize(X_hour)
    k_range = list(range(2, 11))
    print("\nRunning 24-hour elbow method for K = 2 to 10 ...")
    ssds_h, sil_h = elbow_method(X_hour_scaled, k_range)

    metrics_df = pd.DataFrame({"K": k_range, "SSD": ssds_h, "Silhouette": sil_h})
    print("\nK-Means 24-Hour Metrics (Elbow Method):")
    print(metrics_df.to_string(index=False))

    best_k = k_range[int(np.argmax(sil_h))]
    centroids_h_scaled, labels_h, ssd_h = run_kmeans(X_hour_scaled, best_k)
    sil_best_h = silhouette_score(X_hour_scaled, labels_h)
    centroids_h_orig = centroids_h_scaled * std_h + mean_h

    print(f"\nBest 24-Hour K = {best_k} (SSD={ssd_h:.4f}, Silhouette={sil_best_h:.4f})")
    cluster_rows = []
    for i in range(best_k):
        mask = labels_h == i
        cluster_hours = [h for h in hours_range if mask[h]]
        avg_trips = float(np.mean(trip_counts[mask])) if np.any(mask) else 0.0
        cluster_rows.append({
            "Cluster": i,
            "Hours": str(cluster_hours),
            "Size (hours)": int(np.sum(mask)),
            "Avg Trip Count": round(avg_trips, 2),
            "Centroid Hour": round(centroids_h_orig[i, 0], 2),
            "Centroid Trip Count": round(centroids_h_orig[i, 1], 2)
        })
        print(f"  Cluster {i}: Hours={cluster_hours}, Avg Trips={avg_trips:.0f}")
    cluster_df = pd.DataFrame(cluster_rows)

    hour_output = pd.DataFrame({
        "Hour": hours_range,
        "Trip_Count": [int(trip_counts[h]) for h in hours_range],
        "Cluster": [int(labels_h[h]) for h in hours_range]
    })

    metrics_df.to_csv(os.path.join(output_dir, "kmeans_elbow_metrics.csv"), index=False)
    cluster_df.to_csv(os.path.join(output_dir, "kmeans_cluster_summary.csv"), index=False)
    hour_output.to_csv(os.path.join(output_dir, "kmeans_hour_assignments.csv"), index=False)

    plot_elbow(k_range, ssds_h, "K-Means 24-Hour Elbow Method: SSD vs K", "kmeans_elbow.png")
    plot_silhouette_vs_k(k_range, sil_h, "K-Means 24-Hour Silhouette Score vs K", "kmeans_silhouette_vs_k.png")
    plot_scatter(X_hour, labels_h, centroids_h_orig, best_k)
    plot_hourly_cluster_bar(hours_range, labels_h, best_k)
    plot_trip_count_by_hour(hours_range, trip_counts, labels_h, best_k)

    # Part 2: Spatial trip clustering (Tablesaw bounding box + 100k sample)
    sample_n = min(100000, len(df))
    sample_df = df.sample(n=sample_n, random_state=42).copy().reset_index(drop=True)
    X_spatial = sample_df[["Lat", "Lon"]].values

    print(f"\nRunning spatial Elbow Method on {sample_n:,} sampled NYC trips (K = 2 to 10) ...")
    ssds_sp, sil_sp = elbow_method(X_spatial, k_range)
    sp_elbow_df = pd.DataFrame({
        "K": k_range,
        "SSD": [round(v, 4) for v in ssds_sp],
        "Silhouette": [round(v, 4) for v in sil_sp]
    })
    print("\nSpatial K-Means Elbow Metrics:")
    print(sp_elbow_df.to_string(index=False))

    best_k_sp = k_range[int(np.argmax(sil_sp))]
    centroids_sp, labels_sp, ssd_sp = run_kmeans(X_spatial, best_k_sp, seed=42)
    sil_best_sp = silhouette_score(X_spatial, labels_sp)
    print(f"\nBest Spatial K = {best_k_sp} (SSD={ssd_sp:.4f}, Silhouette={sil_best_sp:.4f})")

    sp_summary_rows = []
    for i in range(best_k_sp):
        mask = labels_sp == i
        sp_summary_rows.append({
            "Spatial_Cluster": i,
            "Trip_Count": int(np.sum(mask)),
            "Pct_Trips": round(float(np.sum(mask)) / sample_n * 100.0, 2),
            "Centroid_Lat": round(float(centroids_sp[i, 0]), 5),
            "Centroid_Lon": round(float(centroids_sp[i, 1]), 5)
        })
        print(f"  Spatial Cluster {i}: {np.sum(mask):,} trips ({np.sum(mask)/sample_n*100:.1f}%), Centroid=({centroids_sp[i,0]:.4f}, {centroids_sp[i,1]:.4f})")
    sp_summary_df = pd.DataFrame(sp_summary_rows)

    sample_df["Time_Cluster"] = sample_df["Hour"].map(lambda h: int(labels_h[h]))
    sample_df["Spatial_Cluster"] = labels_sp

    sp_elbow_df.to_csv(os.path.join(output_dir, "kmeans_spatial_elbow.csv"), index=False)
    sp_summary_df.to_csv(os.path.join(output_dir, "kmeans_spatial_summary.csv"), index=False)
    sample_df[["Date/Time", "Hour", "Lat", "Lon", "Time_Cluster", "Spatial_Cluster"]].to_csv(
        os.path.join(output_dir, "kmeans_trip_clusters.csv"), index=False
    )

    plot_elbow(k_range, ssds_sp, "K-Means Spatial Elbow Curve (NYC Pickups)", "kmeans_spatial_elbow.png")
    plot_trip_geo_scatter(
        X_spatial, labels_sp, centroids_sp, best_k_sp,
        f"K-Means NYC Trip Clusters (K={best_k_sp}, N={sample_n:,})",
        "kmeans_trip_geo_scatter.png"
    )

    # Time-based spatial clustering (Tablesaw blog extension)
    time_win_df = plot_time_based_clusters(sample_df, k_time=5)
    time_win_df.to_csv(os.path.join(output_dir, "kmeans_time_windows_summary.csv"), index=False)
    print("\nTime-Based Spatial Clustering Summary:")
    print(time_win_df.to_string(index=False))

    print(f"\nOutputs saved to {output_dir}")
    print(f"Plots saved to {plots_dir}")

    return labels_h, trip_counts, best_k, sil_best_h, ssd_h, cluster_df, best_k_sp, sil_best_sp


if __name__ == "__main__":
    run()
