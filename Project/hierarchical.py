import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.cluster.hierarchy import dendrogram, linkage, fcluster

script_dir = os.path.dirname(os.path.abspath(__file__))
plots_dir = os.path.join(script_dir, "Plots", "Hierarchical")
output_dir = os.path.join(script_dir, "Output", "Hierarchical")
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


# Plot dendrogram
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
    plt.title(f"Hierarchical Agglomerative Clustering Dendrogram ({linkage_method.capitalize()} Linkage)")
    plt.grid(axis="y", linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, f"hierarchical_dendrogram_{linkage_method}.png"), dpi=300)
    plt.close()


# Plot scatter of clusters with distinct colors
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
    plt.title(f"Hierarchical Cluster Scatter Plot (K={k}, {linkage_method.capitalize()} Linkage)")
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
    plt.grid(axis="y")
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, f"hierarchical_trip_colored_{linkage_method}_k{k}.png"), dpi=300)
    plt.close()


# Compare silhouette across K values
def plot_silhouette_vs_k(k_range, sil_scores, linkage_method):
    plt.figure(figsize=(8, 5))
    plt.plot(k_range, sil_scores, marker="o", color="purple", linewidth=2)
    plt.xlabel("Number of Clusters (K)")
    plt.ylabel("Average Silhouette Score")
    plt.title(f"Hierarchical Clustering Silhouette vs K ({linkage_method.capitalize()} Linkage)")
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, f"hierarchical_silhouette_vs_k_{linkage_method}.png"), dpi=300)
    plt.close()


# Main execution function
def run():
    print("=" * 60)
    print("HIERARCHICAL AGGLOMERATIVE CLUSTERING WITH DENDROGRAM")
    print("=" * 60)

    csv_path = os.path.join(script_dir, "Dataset", "uber_clean.csv")
    df = pd.read_csv(csv_path)
    print(f"\nDataset loaded: {df.shape[0]} rows")

    hours = extract_hour(df)
    trip_counts = get_hourly_trip_counts(hours)
    X = build_feature_matrix(hours, trip_counts)
    hours_range = list(range(24))

    X_scaled, mean, std = standardize(X)

    linkage_methods = ["single", "complete", "centroid", "average"]
    comp_rows = []

    for linkage_method in linkage_methods:
        print(f"\n--- Linkage Method: {linkage_method.upper()} ---")

        Z = linkage(X_scaled, method=linkage_method)
        plot_dendrogram(Z, hours_range, linkage_method)

        k_range = list(range(2, 9))
        sil_scores = []
        for k in k_range:
            labels_k = fcluster(Z, k, criterion="maxclust")
            sil = silhouette_score(X_scaled, labels_k)
            sil_scores.append(sil)

        plot_silhouette_vs_k(k_range, sil_scores, linkage_method)

        best_k = k_range[int(np.argmax(sil_scores))]
        best_sil = max(sil_scores)
        print(f"  Best K: {best_k}, Silhouette: {best_sil:.4f}")

        final_labels = fcluster(Z, best_k, criterion="maxclust")
        final_sil = silhouette_score(X_scaled, final_labels)

        cluster_rows = []
        print(f"  Cluster Summary (K={best_k}):")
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

        sil_df = pd.DataFrame({"K": k_range, "Silhouette": sil_scores})
        sil_df.to_csv(os.path.join(output_dir, f"hierarchical_{linkage_method}_silhouette_vs_k.csv"), index=False)

        plot_scatter(X, final_labels, best_k, linkage_method)
        plot_trip_count_colored(hours_range, trip_counts, final_labels, best_k, linkage_method)

        comp_rows.append({
            "Linkage_Method": linkage_method,
            "Best_K": best_k,
            "Best_Silhouette": round(final_sil, 4)
        })

    print("\n--- Linkage Method Comparison ---")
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
    plt.title("Hierarchical Clustering: Linkage Method Comparison")
    plt.ylim(0, max(comp_df["Best_Silhouette"]) + 0.1)
    plt.grid(axis="y")
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, "hierarchical_linkage_comparison.png"), dpi=300)
    plt.close()

    best_lm_row = comp_df.loc[comp_df["Best_Silhouette"].idxmax()]
    best_lm = best_lm_row["Linkage_Method"]
    best_k_final = int(best_lm_row["Best_K"])
    Z_best = linkage(X_scaled, method=best_lm)
    best_final_labels = fcluster(Z_best, best_k_final, criterion="maxclust")
    best_sil_final = silhouette_score(X_scaled, best_final_labels)

    plot_scatter(X, best_final_labels, best_k_final, best_lm, filename="hierarchical_scatter.png")

    print(f"\nBest Linkage: {best_lm} (K={best_k_final}, Silhouette={best_sil_final:.4f})")
    print(f"Outputs saved to {output_dir}")
    print(f"Plots saved to {plots_dir}")

    return best_final_labels, trip_counts, best_k_final, best_sil_final, comp_df


if __name__ == "__main__":
    run()
