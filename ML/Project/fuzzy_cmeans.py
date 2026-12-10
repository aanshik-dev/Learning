import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import skfuzzy as fuzz
from sklearn.metrics import silhouette_score as sk_silhouette

script_dir = os.path.dirname(os.path.abspath(__file__))
plots_dir = os.path.join(script_dir, "Plots", "FuzzyCMeans")
output_dir = os.path.join(script_dir, "Output", "FuzzyCMeans")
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


# Compute silhouette score using crisp labels
def silhouette_score(X, labels):
    unique = np.unique(labels)
    if len(unique) <= 1 or len(unique) >= len(X):
        return 0.0
    if len(X) > 5000:
        return float(sk_silhouette(X, labels, sample_size=5000, random_state=42))
    return float(sk_silhouette(X, labels))


# Run Fuzzy C-Means using skfuzzy
def run_fcm(X, c, m=2.0, max_iter=150, error=1e-4, seed=42):
    data = X.T
    cntr, U, _, _, _, _, fpc = fuzz.cluster.cmeans(
        data, c=c, m=m, error=error, maxiter=max_iter, seed=seed
    )
    labels = np.argmax(U, axis=0)
    return cntr, U, labels, float(fpc)


# Plot membership heatmap
def plot_membership_heatmap(U, hours_range, c):
    plt.figure(figsize=(12, 5))
    im = plt.imshow(U, cmap="YlOrRd", aspect="auto")
    plt.xlabel("Hour of Day")
    plt.ylabel("Cluster")
    plt.title(f"Fuzzy C-Means 24-Hour Membership Degrees (C={c})")
    plt.xticks(hours_range, [str(h) for h in hours_range])
    plt.yticks(range(c), [f"C{i}" for i in range(c)])
    plt.colorbar(im, label="Membership Degree")
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, f"fcm_membership_heatmap_c{c}.png"), dpi=300)
    plt.close()


# Plot FPC and silhouette vs number of clusters C
def plot_metrics_vs_c(c_range, fpc_scores, sil_scores, title_prefix, filename):
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    axes[0].plot(c_range, fpc_scores, marker="o", color="steelblue", linewidth=2)
    axes[0].set_xlabel("Number of Clusters (C)")
    axes[0].set_ylabel("Fuzzy Partition Coefficient (FPC)")
    axes[0].set_title(f"{title_prefix}: FPC vs C")
    axes[0].set_xticks(c_range)
    axes[0].grid(True, linestyle="--", alpha=0.5)

    axes[1].plot(c_range, sil_scores, marker="s", color="green", linewidth=2)
    axes[1].set_xlabel("Number of Clusters (C)")
    axes[1].set_ylabel("Average Silhouette Score")
    axes[1].set_title(f"{title_prefix}: Silhouette Score vs C")
    axes[1].set_xticks(c_range)
    axes[1].grid(True, linestyle="--", alpha=0.5)

    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, filename), dpi=300)
    plt.close()


# Plot 24-hour scatter of crisp cluster assignments
def plot_scatter(X, labels, centroids, c):
    palette = plt.cm.tab10.colors
    plt.figure(figsize=(10, 6))
    for i in range(c):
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
    plt.title(f"Fuzzy C-Means 24-Hour Clusters (C={c})")
    plt.xticks(range(0, 24))
    plt.legend()
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, "fcm_scatter.png"), dpi=300)
    plt.close()


# Plot membership degrees for each hour as stacked bar
def plot_stacked_membership(U, hours_range, c):
    palette = plt.cm.tab10.colors
    fig, ax = plt.subplots(figsize=(14, 6))
    bottoms = np.zeros(len(hours_range))
    for i in range(c):
        ax.bar(hours_range, U[i], bottom=bottoms, color=palette[i % len(palette)], label=f"Cluster {i}", edgecolor="k", linewidth=0.3)
        bottoms += U[i]
    ax.set_xlabel("Hour of Day")
    ax.set_ylabel("Membership Degree")
    ax.set_title(f"Fuzzy C-Means: Stacked Membership per Hour (C={c})")
    ax.set_xticks(hours_range)
    ax.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, f"fcm_stacked_membership_c{c}.png"), dpi=300)
    plt.close()


# Plot trip count bars colored by crisp cluster
def plot_trip_count_colored(hours_range, trip_counts, labels, c):
    palette = plt.cm.tab10.colors
    bar_colors = [palette[labels[h] % len(palette)] for h in hours_range]
    plt.figure(figsize=(12, 6))
    plt.bar(hours_range, trip_counts, color=bar_colors, edgecolor="k", linewidth=0.5)
    for i in range(c):
        plt.bar(0, 0, color=palette[i % len(palette)], label=f"Cluster {i}")
    plt.xlabel("Hour of Day")
    plt.ylabel("Number of Trips")
    plt.title(f"Uber Trips by Hour (Fuzzy C-Means C={c})")
    plt.xticks(hours_range)
    plt.legend()
    plt.grid(axis="y", linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, f"fcm_trip_count_colored_c{c}.png"), dpi=300)
    plt.close()


# Plot NYC bounding-box trip scatter colored by crisp FCM cluster with centroids
def plot_trip_geo_scatter(X_latlon, labels, centroids, c):
    palette = plt.cm.tab10.colors
    plt.figure(figsize=(9.5, 7.5))
    for i in range(c):
        mask = labels == i
        plt.scatter(
            X_latlon[mask, 1], X_latlon[mask, 0],
            color=palette[i % len(palette)],
            label=f"Cluster {i} ({np.sum(mask):,} trips)",
            s=4, alpha=0.55, edgecolors="none", rasterized=True
        )
    plt.scatter(
        centroids[:, 1], centroids[:, 0],
        c="red", marker="X", s=220, label="Centroids",
        edgecolors="black", linewidths=1.5, zorder=5
    )
    plt.xlim(LON_MIN - 0.005, LON_MAX + 0.005)
    plt.ylim(LAT_MIN - 0.005, LAT_MAX + 0.005)
    plt.xlabel("Longitude")
    plt.ylabel("Latitude")
    plt.title(f"Fuzzy C-Means NYC Trip Clusters (C={c}, N={len(X_latlon):,})")
    leg = plt.legend(loc="upper left", framealpha=0.92)
    for idx_h, handle in enumerate(leg.legend_handles):
        if idx_h == len(leg.legend_handles) - 1:
            handle.set_sizes([80])
        else:
            handle.set_sizes([45])
    plt.grid(True, linestyle="--", alpha=0.35)
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, "fcm_trip_geo_scatter.png"), dpi=250)
    plt.close()


# Main execution function
def run():
    os.makedirs(plots_dir, exist_ok=True)
    os.makedirs(output_dir, exist_ok=True)
    print("=" * 60)
    print("FUZZY C-MEANS CLUSTERING")
    print("=" * 60)

    df, total_raw = load_and_filter_data()
    print(f"\nDataset loaded: {total_raw} raw rows -> {len(df)} rows inside NYC bounding box")

    # Part 1: 24-hour demand clustering
    hours = df["Hour"].values
    trip_counts = get_hourly_trip_counts(hours)
    X_hour = build_feature_matrix(trip_counts)
    hours_range = list(range(24))
    X_hour_scaled, mean_h, std_h = standardize(X_hour)

    c_range = list(range(2, 9))
    fpc_scores = []
    sil_scores = []
    metrics_rows = []

    print("\nEvaluating 24-Hour Fuzzy C-Means for C = 2 to 8 ...")
    for c in c_range:
        _, _, labels_c, fpc_c = run_fcm(X_hour_scaled, c, error=1e-6, max_iter=300)
        sil_c = silhouette_score(X_hour_scaled, labels_c)
        fpc_scores.append(fpc_c)
        sil_scores.append(sil_c)
        metrics_rows.append({"C": c, "FPC": round(fpc_c, 4), "Silhouette": round(sil_c, 4)})
        print(f"  C={c}: FPC={fpc_c:.4f}, Silhouette={sil_c:.4f}")

    metrics_df = pd.DataFrame(metrics_rows)
    metrics_df.to_csv(os.path.join(output_dir, "fcm_metrics_vs_c.csv"), index=False)

    best_c = c_range[int(np.argmax(sil_scores))]
    cntr_h, U_h, labels_h, fpc_h = run_fcm(X_hour_scaled, best_c, error=1e-6, max_iter=300)
    sil_h = silhouette_score(X_hour_scaled, labels_h)
    centroids_h_orig = cntr_h * std_h + mean_h

    print(f"\nBest 24-Hour C = {best_c} (FPC={fpc_h:.4f}, Silhouette={sil_h:.4f})")
    cluster_rows = []
    for i in range(best_c):
        mask = labels_h == i
        c_hours = [h for h in hours_range if mask[h]]
        avg_trips = float(np.mean(trip_counts[mask])) if np.any(mask) else 0.0
        avg_mem = float(np.mean(U_h[i]))
        cluster_rows.append({
            "Cluster": i,
            "Hours": str(c_hours),
            "Size (hours)": int(np.sum(mask)),
            "Avg Trip Count": round(avg_trips, 2),
            "Avg Membership": round(avg_mem, 4),
            "Centroid Hour": round(centroids_h_orig[i, 0], 2),
            "Centroid Trip Count": round(centroids_h_orig[i, 1], 2)
        })
        print(f"  Cluster {i}: Hours={c_hours}, Avg Trips={avg_trips:.0f}, Avg Membership={avg_mem:.4f}")
    cluster_df = pd.DataFrame(cluster_rows)

    membership_rows = []
    for h in hours_range:
        row = {"Hour": h, "Trip_Count": int(trip_counts[h]), "Crisp_Cluster": int(labels_h[h])}
        for i in range(best_c):
            row[f"Membership_C{i}"] = round(float(U_h[i, h]), 4)
        membership_rows.append(row)
    membership_df = pd.DataFrame(membership_rows)

    cluster_df.to_csv(os.path.join(output_dir, f"fcm_cluster_summary_c{best_c}.csv"), index=False)
    membership_df.to_csv(os.path.join(output_dir, f"fcm_membership_degrees_c{best_c}.csv"), index=False)

    plot_metrics_vs_c(c_range, fpc_scores, sil_scores, "24h FCM", "fcm_metrics_vs_c.png")
    plot_membership_heatmap(U_h, hours_range, best_c)
    plot_scatter(X_hour, labels_h, centroids_h_orig, best_c)
    plot_stacked_membership(U_h, hours_range, best_c)
    plot_trip_count_colored(hours_range, trip_counts, labels_h, best_c)

    # Part 2: Spatial trip clustering on 50,000 sampled NYC trips
    sample_n = min(50000, len(df))
    sample_df = df.sample(n=sample_n, random_state=42).copy().reset_index(drop=True)
    X_spatial = sample_df[["Lat", "Lon"]].values

    c_sp_range = list(range(2, 8))
    fpc_sp = []
    sil_sp = []
    sp_metrics_rows = []
    print(f"\nEvaluating Spatial Fuzzy C-Means on {sample_n:,} sampled NYC trips (C = 2 to 7) ...")
    for c in c_sp_range:
        _, _, lbl_c, fpc_c = run_fcm(X_spatial, c, max_iter=100, error=1e-4)
        sil_c = silhouette_score(X_spatial, lbl_c)
        fpc_sp.append(fpc_c)
        sil_sp.append(sil_c)
        sp_metrics_rows.append({"C": c, "FPC": round(fpc_c, 4), "Silhouette": round(sil_c, 4)})
        print(f"  Spatial C={c}: FPC={fpc_c:.4f}, Silhouette={sil_c:.4f}")

    sp_metrics_df = pd.DataFrame(sp_metrics_rows)
    sp_metrics_df.to_csv(os.path.join(output_dir, "fcm_spatial_metrics.csv"), index=False)

    best_c_sp = c_sp_range[int(np.argmax(sil_sp))]
    cntr_sp, U_sp, labels_sp, fpc_best_sp = run_fcm(X_spatial, best_c_sp, max_iter=120, error=1e-4)
    sil_best_sp = silhouette_score(X_spatial, labels_sp)
    print(f"\nBest Spatial C = {best_c_sp} (FPC={fpc_best_sp:.4f}, Silhouette={sil_best_sp:.4f})")

    sp_rows = []
    for i in range(best_c_sp):
        mask = labels_sp == i
        sp_rows.append({
            "Spatial_Cluster": i,
            "Trip_Count": int(np.sum(mask)),
            "Pct_Trips": round(float(np.sum(mask)) / sample_n * 100.0, 2),
            "Avg_Membership": round(float(np.mean(U_sp[i])), 4),
            "Centroid_Lat": round(float(cntr_sp[i, 0]), 5),
            "Centroid_Lon": round(float(cntr_sp[i, 1]), 5)
        })
    sp_summary_df = pd.DataFrame(sp_rows)
    sp_summary_df.to_csv(os.path.join(output_dir, "fcm_spatial_summary.csv"), index=False)

    sample_df["Time_Cluster"] = sample_df["Hour"].map(lambda h: int(labels_h[h]))
    sample_df["Spatial_Cluster"] = labels_sp
    sample_df["Membership_Confidence"] = np.round(np.max(U_sp, axis=0), 4)
    sample_df[["Date/Time", "Hour", "Lat", "Lon", "Time_Cluster", "Spatial_Cluster", "Membership_Confidence"]].to_csv(
        os.path.join(output_dir, "fcm_trip_clusters.csv"), index=False
    )

    plot_metrics_vs_c(c_sp_range, fpc_sp, sil_sp, "Spatial FCM", "fcm_spatial_metrics.png")
    plot_trip_geo_scatter(X_spatial, labels_sp, cntr_sp, best_c_sp)

    print(f"\nOutputs saved to {output_dir}")
    print(f"Plots saved to {plots_dir}")

    return labels_h, trip_counts, best_c, sil_h, fpc_h, cluster_df, best_c_sp, sil_best_sp


if __name__ == "__main__":
    run()
