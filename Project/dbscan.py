import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

script_dir = os.path.dirname(os.path.abspath(__file__))
plots_dir = os.path.join(script_dir, "Plots", "DBSCAN")
output_dir = os.path.join(script_dir, "Output", "DBSCAN")
os.makedirs(plots_dir, exist_ok=True)
os.makedirs(output_dir, exist_ok=True)


# Extract hour from Date/Time string
def extract_hour(df):
    hours = []
    for dt in df["Date/Time"]:
        time_part = dt.split(" ")[1]
        hour = int(time_part.split(":")[0])
        hours.append(hour)
    return np.array(hours)


# Count trips per hour
def get_hourly_trip_counts(hours):
    counts = np.zeros(24)
    for h in hours:
        counts[h] += 1
    return counts


# Build feature matrix
def build_feature_matrix(hours, trip_counts):
    return np.array([[h, trip_counts[h]] for h in range(24)])


# Standardize features
def standardize(X):
    mean = np.mean(X, axis=0)
    std = np.std(X, axis=0)
    std[std == 0] = 1.0
    return (X - mean) / std, mean, std


# DBSCAN implementation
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


# Silhouette score over core clustered points only (excluding noise = -1)
def silhouette_core(X, labels):
    unique = [c for c in np.unique(labels) if c != -1]
    if len(unique) <= 1:
        return 0.0
    scores = []
    for i in range(len(X)):
        if labels[i] == -1:
            continue
        same = X[labels == labels[i]]
        if len(same) <= 1:
            scores.append(0.0)
            continue
        a = np.sum(np.linalg.norm(same - X[i], axis=1)) / (len(same) - 1)
        b_vals = []
        for c in unique:
            if c == labels[i]:
                continue
            other = X[labels == c]
            b_vals.append(np.mean(np.linalg.norm(other - X[i], axis=1)))
        b = min(b_vals) if b_vals else 0.0
        s = (b - a) / max(a, b) if max(a, b) > 0 else 0.0
        scores.append(s)
    return float(np.mean(scores)) if scores else 0.0


# Silhouette score across all points (includes noise = -1 for fair comparison)
def silhouette_all(X, labels):
    unique = np.unique(labels)
    if len(unique) <= 1 or len(unique) >= len(X):
        return 0.0
    scores = []
    for i in range(len(X)):
        same = X[labels == labels[i]]
        if len(same) <= 1:
            scores.append(0.0)
            continue
        a = np.sum(np.linalg.norm(same - X[i], axis=1)) / (len(same) - 1)
        b_vals = []
        for c in unique:
            if c == labels[i]:
                continue
            other = X[labels == c]
            b_vals.append(np.mean(np.linalg.norm(other - X[i], axis=1)))
        b = min(b_vals) if b_vals else 0.0
        s = (b - a) / max(a, b) if max(a, b) > 0 else 0.0
        scores.append(s)
    return float(np.mean(scores))


# Grid search over eps and min_pts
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


# Plot scatter of clusters with distinct colors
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
    title = f"DBSCAN Cluster Scatter Plot (eps={eps}, min_pts={min_pts})"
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
    plt.grid(axis="y")
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, "dbscan_trip_count_colored.png"), dpi=300)
    plt.close()


# Heatmap of grid search results
def plot_grid_search_heatmap(grid_df, eps_values, min_pts_values):
    fig, axes = plt.subplots(1, 3, figsize=(18, 5))

    for ax, col, title, fmt in [
        (axes[0], "n_clusters", "Number of Clusters", "{:.0f}"),
        (axes[1], "n_noise", "Noise Points", "{:.0f}"),
        (axes[2], "silhouette_all", "Silhouette Score (All Points)", "{:.2f}")
    ]:
        pivot2 = grid_df.pivot(index="min_pts", columns="eps", values=col)
        im = ax.imshow(pivot2.values, cmap="YlGnBu", aspect="auto")
        ax.set_xticks(range(len(eps_values)))
        ax.set_xticklabels([str(e) for e in eps_values])
        ax.set_yticks(range(len(min_pts_values)))
        ax.set_yticklabels([str(m) for m in min_pts_values])
        ax.set_xlabel("eps")
        ax.set_ylabel("min_pts")
        ax.set_title(f"DBSCAN Grid Search: {title}")
        plt.colorbar(im, ax=ax)
        for r in range(len(min_pts_values)):
            for c in range(len(eps_values)):
                ax.text(c, r, fmt.format(pivot2.values[r, c]), ha="center", va="center", fontsize=8, color="black")
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, "dbscan_grid_search_heatmap.png"), dpi=300)
    plt.close()


# Main execution function
def run():
    print("=" * 60)
    print("DBSCAN CLUSTERING WITH VARYING EPS AND MIN_PTS")
    print("=" * 60)

    csv_path = os.path.join(script_dir, "Dataset", "uber_clean.csv")
    df = pd.read_csv(csv_path)
    print(f"\nDataset loaded: {df.shape[0]} rows")

    hours = extract_hour(df)
    trip_counts = get_hourly_trip_counts(hours)
    X = build_feature_matrix(hours, trip_counts)
    hours_range = list(range(24))

    X_scaled, mean, std = standardize(X)

    eps_values = [0.3, 0.4, 0.5, 0.7, 1.0, 1.5]
    min_pts_values = [2, 3, 4, 5]
    print("\nRunning DBSCAN grid search over eps and min_pts ...")
    grid_df = grid_search(X_scaled, eps_values, min_pts_values)

    print("\nGrid Search Results:")
    print(grid_df.to_string(index=False))
    grid_df.to_csv(os.path.join(output_dir, "dbscan_grid_search.csv"), index=False)

    valid = grid_df[(grid_df["n_clusters"] >= 2) & (grid_df["n_noise"] <= int(0.25 * len(X)))]
    if len(valid) == 0:
        valid = grid_df[grid_df["n_clusters"] >= 2]
    best_row = valid.loc[valid["silhouette_all"].idxmax()]
    best_eps = best_row["eps"]
    best_mpts = int(best_row["min_pts"])
    print(f"\nBest config: eps={best_eps}, min_pts={best_mpts}")
    print(f"  Clusters: {int(best_row['n_clusters'])}, Noise: {int(best_row['n_noise'])}, Silhouette (All): {best_row['silhouette_all']:.4f}, Silhouette (Core): {best_row['silhouette_core']:.4f}")

    final_labels = run_dbscan(X_scaled, best_eps, best_mpts)
    final_sil_all = silhouette_all(X_scaled, final_labels)
    final_sil_core = silhouette_core(X_scaled, final_labels)
    unique_clusters = [c for c in np.unique(final_labels) if c != -1]
    n_clusters = len(unique_clusters)
    n_noise = int(np.sum(final_labels == -1))

    print(f"\nFinal DBSCAN Results (eps={best_eps}, min_pts={best_mpts}):")
    print(f"  Clusters found: {n_clusters}")
    print(f"  Noise points: {n_noise}")
    print(f"  Silhouette Score (All): {final_sil_all:.4f}")
    print(f"  Silhouette Score (Core): {final_sil_core:.4f}")

    cluster_rows = []
    for c in unique_clusters:
        mask = final_labels == c
        c_hours = [h for h in hours_range if mask[h]]
        avg_trips = float(np.mean(trip_counts[mask]))
        cluster_rows.append({
            "Cluster": c,
            "Hours": str(c_hours),
            "Size (hours)": int(np.sum(mask)),
            "Avg Trip Count": round(avg_trips, 2)
        })
        print(f"  Cluster {c}: Hours={c_hours}, Avg Trips={avg_trips:.0f}")
    if n_noise > 0:
        noise_hours = [h for h in hours_range if final_labels[h] == -1]
        print(f"  Noise (unclustered): Hours={noise_hours}")

    cluster_df = pd.DataFrame(cluster_rows)

    hour_output = pd.DataFrame({
        "Hour": hours_range,
        "Trip_Count": [int(trip_counts[h]) for h in hours_range],
        "Cluster": [int(final_labels[h]) for h in hours_range]
    })

    cluster_df.to_csv(os.path.join(output_dir, "dbscan_cluster_summary.csv"), index=False)
    hour_output.to_csv(os.path.join(output_dir, "dbscan_hour_assignments.csv"), index=False)
    print(f"\nOutputs saved to {output_dir}")

    plot_scatter(X, final_labels, best_eps, best_mpts, "dbscan_scatter.png", "(Best Config)")
    plot_trip_count_colored(hours_range, trip_counts, final_labels, best_eps, best_mpts)
    plot_grid_search_heatmap(grid_df, eps_values, min_pts_values)

    for eps_alt, mpts_alt in [(0.3, 3), (0.5, 5)]:
        alt_labels = run_dbscan(X_scaled, eps_alt, mpts_alt)
        fname = f"dbscan_scatter_eps{str(eps_alt).replace('.', '_')}_mpts{mpts_alt}.png"
        plot_scatter(X, alt_labels, eps_alt, mpts_alt, fname, "(Alternate)")

    print(f"Plots saved to {plots_dir}")

    return final_labels, trip_counts, n_clusters, final_sil_all, cluster_df


if __name__ == "__main__":
    run()
