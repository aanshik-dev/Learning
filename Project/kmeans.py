import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

script_dir = os.path.dirname(os.path.abspath(__file__))
plots_dir = os.path.join(script_dir, "Plots", "KMeans")
output_dir = os.path.join(script_dir, "Output", "KMeans")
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


# Count trips per hour to get trip frequency distribution
def get_hourly_trip_counts(hours):
    counts = np.zeros(24)
    for h in hours:
        counts[h] += 1
    return counts


# Build feature matrix: each row = [hour, trip_count_for_that_hour]
def build_feature_matrix(hours, trip_counts):
    X = np.array([[h, trip_counts[h]] for h in range(24)])
    return X


# Standardize features
def standardize(X):
    mean = np.mean(X, axis=0)
    std = np.std(X, axis=0)
    std[std == 0] = 1.0
    return (X - mean) / std, mean, std


# Run K-Means clustering
def run_kmeans(X, k, max_iter=300, tol=1e-4, seed=42):
    np.random.seed(seed)
    idx = np.random.choice(len(X), k, replace=False)
    centroids = X[idx].copy()

    for _ in range(max_iter):
        dists = np.linalg.norm(X[:, np.newaxis] - centroids[np.newaxis, :], axis=2)
        labels = np.argmin(dists, axis=1)

        new_centroids = np.array([
            X[labels == i].mean(axis=0) if np.sum(labels == i) > 0 else X[np.random.choice(len(X))]
            for i in range(k)
        ])

        if np.linalg.norm(new_centroids - centroids) < tol:
            break
        centroids = new_centroids

    dists = np.linalg.norm(X[:, np.newaxis] - centroids[np.newaxis, :], axis=2)
    labels = np.argmin(dists, axis=1)
    ssd = sum(np.sum((X[labels == i] - centroids[i]) ** 2) for i in range(k) if np.sum(labels == i) > 0)
    return centroids, labels, ssd


# Compute silhouette score (standard formula excluding self, 0 for singletons)
def silhouette_score(X, labels):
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


# Elbow method: run KMeans for k=2..10, track SSD
def elbow_method(X_scaled, k_range):
    ssds = []
    for k in k_range:
        _, _, ssd = run_kmeans(X_scaled, k)
        ssds.append(ssd)
    return ssds


# Plot elbow curve and save
def plot_elbow(k_range, ssds):
    plt.figure(figsize=(8, 5))
    plt.plot(k_range, ssds, marker="o", color="steelblue", linewidth=2)
    plt.xlabel("Number of Clusters (K)")
    plt.ylabel("Sum of Squared Distances (SSD)")
    plt.title("K-Means Elbow Method: SSD vs K")
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, "kmeans_elbow.png"), dpi=300)
    plt.close()


# Plot silhouette scores vs K
def plot_silhouette_vs_k(k_range, sil_scores):
    plt.figure(figsize=(8, 5))
    plt.plot(k_range, sil_scores, marker="s", color="green", linewidth=2)
    plt.xlabel("Number of Clusters (K)")
    plt.ylabel("Average Silhouette Score")
    plt.title("K-Means Silhouette Score vs K")
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, "kmeans_silhouette_vs_k.png"), dpi=300)
    plt.close()


# Plot scatter of final cluster assignments (hour vs trip count, colored by cluster)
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
    plt.title(f"K-Means Cluster Scatter Plot (K={k})")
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
    plt.grid(axis="y")
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, "kmeans_trip_count_colored.png"), dpi=300)
    plt.close()


# Main execution function
def run():
    print("=" * 60)
    print("K-MEANS CLUSTERING WITH ELBOW METHOD")
    print("=" * 60)

    csv_path = os.path.join(script_dir, "Dataset", "uber_clean.csv")
    df = pd.read_csv(csv_path)
    print(f"\nDataset loaded: {df.shape[0]} rows, {df.shape[1]} columns")

    hours = extract_hour(df)
    trip_counts = get_hourly_trip_counts(hours)
    X = build_feature_matrix(hours, trip_counts)
    hours_range = list(range(24))

    print("\nHourly trip counts (hour: count):")
    for h in hours_range:
        print(f"  Hour {h:02d}: {int(trip_counts[h])} trips")

    X_scaled, mean, std = standardize(X)

    k_range = list(range(2, 11))
    print("\nRunning elbow method for K = 2 to 10 ...")
    ssds = elbow_method(X_scaled, k_range)
    sil_scores = []
    for k in k_range:
        _, labels_k, _ = run_kmeans(X_scaled, k)
        sil_scores.append(silhouette_score(X_scaled, labels_k))

    metrics_df = pd.DataFrame({"K": k_range, "SSD": ssds, "Silhouette": sil_scores})
    print("\nK-Means Metrics (Elbow Method):")
    print(metrics_df.to_string(index=False))

    best_k = k_range[int(np.argmax(sil_scores))]
    print(f"\nBest K (by silhouette): {best_k}")

    centroids_scaled, labels, ssd = run_kmeans(X_scaled, best_k)
    sil = silhouette_score(X_scaled, labels)
    centroids_orig = centroids_scaled * std + mean

    print(f"\nFinal K-Means (K={best_k}) Results:")
    print(f"  SSD: {ssd:.4f}")
    print(f"  Silhouette Score: {sil:.4f}")

    cluster_rows = []
    print("\nCluster Summary:")
    for i in range(best_k):
        mask = labels == i
        cluster_hours = [h for h in hours_range if mask[h]]
        size = int(np.sum(mask))
        avg_trips = float(np.mean(trip_counts[mask])) if size > 0 else 0.0
        cluster_rows.append({
            "Cluster": i,
            "Hours": str(cluster_hours),
            "Size (hours)": size,
            "Avg Trip Count": round(avg_trips, 2),
            "Centroid Hour": round(centroids_orig[i, 0], 2),
            "Centroid Trip Count": round(centroids_orig[i, 1], 2)
        })
        print(f"  Cluster {i}: Hours={cluster_hours}, Avg Trips={avg_trips:.0f}")

    cluster_df = pd.DataFrame(cluster_rows)

    hour_output = pd.DataFrame({
        "Hour": hours_range,
        "Trip_Count": [int(trip_counts[h]) for h in hours_range],
        "Cluster": [int(labels[h]) for h in hours_range]
    })

    metrics_df.to_csv(os.path.join(output_dir, "kmeans_elbow_metrics.csv"), index=False)
    cluster_df.to_csv(os.path.join(output_dir, "kmeans_cluster_summary.csv"), index=False)
    hour_output.to_csv(os.path.join(output_dir, "kmeans_hour_assignments.csv"), index=False)
    print(f"\nOutputs saved to {output_dir}")

    plot_elbow(k_range, ssds)
    plot_silhouette_vs_k(k_range, sil_scores)
    plot_scatter(X, labels, centroids_orig, best_k)
    plot_hourly_cluster_bar(hours_range, labels, best_k)
    plot_trip_count_by_hour(hours_range, trip_counts, labels, best_k)
    print(f"Plots saved to {plots_dir}")

    return labels, trip_counts, best_k, sil, ssd, cluster_df, centroids_orig


if __name__ == "__main__":
    run()
