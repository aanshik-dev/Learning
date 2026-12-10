import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import skfuzzy as fuzz

script_dir = os.path.dirname(os.path.abspath(__file__))
plots_dir = os.path.join(script_dir, "Plots", "FuzzyCMeans")
output_dir = os.path.join(script_dir, "Output", "FuzzyCMeans")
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


# Fuzzy Partition Coefficient (FPC)
def fuzzy_partition_coefficient(U):
    n = U.shape[1]
    return float(np.sum(U ** 2) / n)


# Compute silhouette score using crisp labels (excluding self, 0 for singletons)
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


# Run Fuzzy C-Means using skfuzzy
def run_fcm(X_scaled, c, m=2.0, max_iter=300, error=1e-6, seed=42):
    data = X_scaled.T
    np.random.seed(seed)
    cntr, U, U0, d, jm, p, fpc = fuzz.cluster.cmeans(
        data, c=c, m=m, error=error, maxiter=max_iter, seed=seed
    )
    labels = np.argmax(U, axis=0)
    return cntr, U, labels, fpc


# Plot membership heatmap
def plot_membership_heatmap(U, hours_range, c):
    plt.figure(figsize=(12, 5))
    im = plt.imshow(U, cmap="YlOrRd", aspect="auto")
    plt.xlabel("Hour of Day")
    plt.ylabel("Cluster")
    plt.title(f"Fuzzy C-Means Membership Degrees (C={c})")
    plt.xticks(hours_range, [str(h) for h in hours_range])
    plt.yticks(range(c), [f"C{i}" for i in range(c)])
    plt.colorbar(im, label="Membership Degree")
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, f"fcm_membership_heatmap_c{c}.png"), dpi=300)
    plt.close()


# Plot FPC and silhouette vs number of clusters C
def plot_metrics_vs_c(c_range, fpc_scores, sil_scores):
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    axes[0].plot(c_range, fpc_scores, marker="o", color="steelblue", linewidth=2)
    axes[0].set_xlabel("Number of Clusters (C)")
    axes[0].set_ylabel("Fuzzy Partition Coefficient (FPC)")
    axes[0].set_title("FCM: FPC vs C (closer to 1 = better)")
    axes[0].grid(True)

    axes[1].plot(c_range, sil_scores, marker="s", color="green", linewidth=2)
    axes[1].set_xlabel("Number of Clusters (C)")
    axes[1].set_ylabel("Average Silhouette Score")
    axes[1].set_title("FCM: Silhouette Score vs C")
    axes[1].grid(True)

    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, "fcm_metrics_vs_c.png"), dpi=300)
    plt.close()


# Plot scatter of crisp cluster assignments with distinct colors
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
    plt.title(f"Fuzzy C-Means Cluster Scatter Plot (C={c})")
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
    plt.grid(axis="y")
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, f"fcm_trip_count_colored_c{c}.png"), dpi=300)
    plt.close()


# Main execution function
def run():
    print("=" * 60)
    print("FUZZY C-MEANS CLUSTERING")
    print("=" * 60)

    csv_path = os.path.join(script_dir, "Dataset", "uber_clean.csv")
    df = pd.read_csv(csv_path)
    print(f"\nDataset loaded: {df.shape[0]} rows")

    hours = extract_hour(df)
    trip_counts = get_hourly_trip_counts(hours)
    X = build_feature_matrix(hours, trip_counts)
    hours_range = list(range(24))

    X_scaled, mean, std = standardize(X)

    c_range = list(range(2, 9))
    fpc_scores = []
    sil_scores = []
    metrics_rows = []

    print("\nEvaluating Fuzzy C-Means for C = 2 to 8 ...")
    for c in c_range:
        cntr, U, labels, fpc = run_fcm(X_scaled, c)
        sil = silhouette_score(X_scaled, labels)
        fpc_scores.append(fpc)
        sil_scores.append(sil)
        metrics_rows.append({"C": c, "FPC": round(fpc, 4), "Silhouette": round(sil, 4)})
        print(f"  C={c}: FPC={fpc:.4f}, Silhouette={sil:.4f}")

    metrics_df = pd.DataFrame(metrics_rows)
    print("\nFuzzy C-Means Metrics:")
    print(metrics_df.to_string(index=False))
    metrics_df.to_csv(os.path.join(output_dir, "fcm_metrics_vs_c.csv"), index=False)

    best_c = c_range[int(np.argmax(sil_scores))]
    print(f"\nBest C (by silhouette): {best_c}")

    cntr, U, labels, fpc = run_fcm(X_scaled, best_c)
    final_sil = silhouette_score(X_scaled, labels)
    final_fpc = fpc
    centroids_orig = cntr * std + mean

    print(f"\nFinal Fuzzy C-Means (C={best_c}) Results:")
    print(f"  FPC: {final_fpc:.4f}")
    print(f"  Silhouette Score: {final_sil:.4f}")

    cluster_rows = []
    print(f"\nCluster Summary (Crisp Assignment, C={best_c}):")
    for i in range(best_c):
        mask = labels == i
        c_hours = [h for h in hours_range if mask[h]]
        avg_trips = float(np.mean(trip_counts[mask])) if np.any(mask) else 0.0
        avg_membership = float(np.mean(U[i]))
        cluster_rows.append({
            "Cluster": i,
            "Hours": str(c_hours),
            "Size (hours)": int(np.sum(mask)),
            "Avg Trip Count": round(avg_trips, 2),
            "Avg Membership": round(avg_membership, 4),
            "Centroid Hour": round(centroids_orig[i, 0], 2),
            "Centroid Trip Count": round(centroids_orig[i, 1], 2)
        })
        print(f"  Cluster {i}: Hours={c_hours}, Avg Trips={avg_trips:.0f}, Avg Membership={avg_membership:.4f}")

    cluster_df = pd.DataFrame(cluster_rows)

    membership_rows = []
    for h in hours_range:
        row = {"Hour": h, "Trip_Count": int(trip_counts[h]), "Crisp_Cluster": int(labels[h])}
        for i in range(best_c):
            row[f"Membership_C{i}"] = round(float(U[i, h]), 4)
        membership_rows.append(row)
    membership_df = pd.DataFrame(membership_rows)

    cluster_df.to_csv(os.path.join(output_dir, f"fcm_cluster_summary_c{best_c}.csv"), index=False)
    membership_df.to_csv(os.path.join(output_dir, f"fcm_membership_degrees_c{best_c}.csv"), index=False)
    print(f"\nOutputs saved to {output_dir}")

    plot_metrics_vs_c(c_range, fpc_scores, sil_scores)
    plot_membership_heatmap(U, hours_range, best_c)
    plot_scatter(X, labels, centroids_orig, best_c)
    plot_stacked_membership(U, hours_range, best_c)
    plot_trip_count_colored(hours_range, trip_counts, labels, best_c)
    print(f"Plots saved to {plots_dir}")

    return labels, trip_counts, best_c, final_sil, final_fpc, cluster_df, U


if __name__ == "__main__":
    run()
