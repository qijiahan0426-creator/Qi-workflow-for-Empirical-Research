"""
Generate a simulated scatter map of China's digital talent hotspots
for 2016 vs 2025. Runs entirely on synthetic data that reflects the
"east coast concentration + inland catch-up" storyline from the memo.

Usage:
    /Users/qijiahan/Desktop/stata操作员/.venv/bin/python \
        projects/demo_paper/docs/simulated_digital_talent_map.py
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import requests
from matplotlib.patches import Polygon

REPO_ROOT = Path("/Users/qijiahan/Desktop/stata操作员")
PICTURE_DIR = REPO_ROOT / "picture"
PICTURE_DIR.mkdir(parents=True, exist_ok=True)

CITIES = [
    {"city": "Beijing", "province": "Beijing", "lat": 39.9042, "lon": 116.4074, "talent_2016": 260, "talent_2025": 520, "infra_2016": 82, "infra_2025": 95},
    {"city": "Shanghai", "province": "Shanghai", "lat": 31.2304, "lon": 121.4737, "talent_2016": 235, "talent_2025": 500, "infra_2016": 80, "infra_2025": 94},
    {"city": "Shenzhen", "province": "Guangdong", "lat": 22.5431, "lon": 114.0579, "talent_2016": 210, "talent_2025": 480, "infra_2016": 78, "infra_2025": 93},
    {"city": "Guangzhou", "province": "Guangdong", "lat": 23.1291, "lon": 113.2644, "talent_2016": 165, "talent_2025": 340, "infra_2016": 74, "infra_2025": 89},
    {"city": "Hangzhou", "province": "Zhejiang", "lat": 30.2741, "lon": 120.1551, "talent_2016": 180, "talent_2025": 420, "infra_2016": 76, "infra_2025": 92},
    {"city": "Chengdu", "province": "Sichuan", "lat": 30.5728, "lon": 104.0668, "talent_2016": 95, "talent_2025": 220, "infra_2016": 66, "infra_2025": 84},
    {"city": "Chongqing", "province": "Chongqing", "lat": 29.5630, "lon": 106.5516, "talent_2016": 80, "talent_2025": 190, "infra_2016": 63, "infra_2025": 82},
    {"city": "Wuhan", "province": "Hubei", "lat": 30.5928, "lon": 114.3055, "talent_2016": 100, "talent_2025": 240, "infra_2016": 68, "infra_2025": 87},
    {"city": "Xi'an", "province": "Shaanxi", "lat": 34.3416, "lon": 108.9398, "talent_2016": 85, "talent_2025": 200, "infra_2016": 64, "infra_2025": 84},
    {"city": "Nanjing", "province": "Jiangsu", "lat": 32.0603, "lon": 118.7969, "talent_2016": 90, "talent_2025": 205, "infra_2016": 70, "infra_2025": 88},
    {"city": "Suzhou", "province": "Jiangsu", "lat": 31.2989, "lon": 120.5853, "talent_2016": 85, "talent_2025": 210, "infra_2016": 71, "infra_2025": 90},
    {"city": "Tianjin", "province": "Tianjin", "lat": 39.3434, "lon": 117.3616, "talent_2016": 78, "talent_2025": 165, "infra_2016": 67, "infra_2025": 85},
    {"city": "Qingdao", "province": "Shandong", "lat": 36.0671, "lon": 120.3826, "talent_2016": 70, "talent_2025": 155, "infra_2016": 65, "infra_2025": 83},
    {"city": "Changsha", "province": "Hunan", "lat": 28.2282, "lon": 112.9388, "talent_2016": 68, "talent_2025": 160, "infra_2016": 62, "infra_2025": 82},
]


def build_dataframe() -> pd.DataFrame:
    rows = []
    for entry in CITIES:
        base = {k: entry[k] for k in ["city", "province", "lat", "lon"]}
        rows.append({**base, "year": 2016, "digital_talent_k": entry["talent_2016"], "infra_index": entry["infra_2016"]})
        rows.append({**base, "year": 2025, "digital_talent_k": entry["talent_2025"], "infra_index": entry["infra_2025"]})
    df = pd.DataFrame(rows)
    df.to_csv(Path("/tmp/digital_talent_map.csv"), index=False)
    return df


def fetch_china_geometry() -> dict:
    geojson_url = "https://raw.githubusercontent.com/datasets/geo-countries/master/data/countries.geojson"
    resp = requests.get(geojson_url, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    for feature in data["features"]:
        if feature["properties"].get("name") == "China":
            return feature["geometry"]
    raise RuntimeError("China geometry not found in geojson")


def iter_polygon_rings(geometry: dict):
    gtype = geometry["type"]
    if gtype == "Polygon":
        yield from geometry["coordinates"]
    elif gtype == "MultiPolygon":
        for polygon in geometry["coordinates"]:
            yield from polygon
    else:
        raise ValueError(f"Unsupported geometry type: {gtype}")


def main() -> None:
    df = build_dataframe()
    china_geom = fetch_china_geometry()

    fig, axes = plt.subplots(1, 2, figsize=(14, 6), sharey=True)
    scatter_plots = []
    for ax, year in zip(axes, [2016, 2025]):
        ax.set_facecolor("#F7F9FC")
        for ring in iter_polygon_rings(china_geom):
            poly = Polygon(ring, facecolor="#E6EDF5", edgecolor="#C7D3E3", linewidth=0.5)
            ax.add_patch(poly)
        subset = df[df["year"] == year]
        sizes = 25 + (subset["digital_talent_k"] ** 1.1)
        scatter = ax.scatter(
            subset["lon"],
            subset["lat"],
            s=sizes,
            c=subset["infra_index"],
            cmap="plasma",
            alpha=0.9,
            edgecolors="white",
            linewidth=0.6,
            zorder=3,
        )
        scatter_plots.append(scatter)
        top_cities = subset.sort_values("digital_talent_k", ascending=False).head(6)
        for _, row in top_cities.iterrows():
            ax.text(
                row["lon"] + 0.8,
                row["lat"] + 0.4,
                f"{row['city']}\\n{row['digital_talent_k']}k",
                fontsize=8.2,
                color="#1f2430",
                weight="bold",
                zorder=4,
            )
        ax.set_title(f"{year} 数字人才热点", fontsize=13, loc="left", pad=8)
        ax.set_xlim(73, 136)
        ax.set_ylim(18, 54)
        ax.set_xticks(range(80, 141, 10))
        ax.set_yticks(range(20, 55, 5))
        ax.tick_params(axis="both", labelsize=8)
        ax.set_xlabel("经度 (°E)", fontsize=9)
    axes[0].set_ylabel("纬度 (°N)", fontsize=9)

    cbar = fig.colorbar(scatter_plots[-1], ax=axes, orientation="vertical", fraction=0.025, pad=0.02)
    cbar.set_label("数字基础设施指数 (0-100)", fontsize=9)

    fig.suptitle("模拟：数字人才在中国主要城市的区域集中 (2016 vs 2025)", fontsize=15, y=0.98)
    fig.text(0.5, 0.04, "散点面积 ∝ 数字人才数量 (千人)，颜色表示基础设施成熟度", ha="center", fontsize=10)
    fig.text(0.5, 0.01, "仅用于情景模拟，基于“东强西弱、沿海集聚”假设", ha="center", fontsize=8, color="#4a4a4a")

    output_path = PICTURE_DIR / "20260304_digital_talent_scatter.png"
    fig.tight_layout(rect=[0, 0.05, 1, 0.95])
    fig.savefig(output_path, dpi=220)
    plt.close(fig)

    print(f"Saved CSV -> /tmp/digital_talent_map.csv")
    print(f"Saved PNG -> {output_path}")


if __name__ == "__main__":
    main()
