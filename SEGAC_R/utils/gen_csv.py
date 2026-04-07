from __future__ import annotations

import re
import csv
import random


def convert_tntp_to_csv(tntp_path, csv_path, kappa=0.4, seed=0):
    random.seed(seed)

    # 读到 <END OF METADATA> 后面的边表
    edges = []
    with open(tntp_path, "r", encoding="utf-8", errors="ignore") as f:
        in_table = False
        for line in f:
            line = line.strip()
            if not line:
                continue
            if line.startswith("<END OF METADATA>"):
                in_table = True
                continue
            if not in_table:
                continue
            if line.startswith("~"):  # header
                continue

            # TNTP 行格式: init term capacity length free_flow_time ...
            # 末尾一般有 ';'
            line = line.replace(";", " ")
            parts = re.split(r"\s+", line)
            if len(parts) < 5:
                continue
            u = int(parts[0])
            v = int(parts[1])
            cost = float(parts[4])  # free_flow_time (min)

            # 论文式方差生成
            r = random.uniform(0.0, kappa)
            sigma = r * cost
            var = sigma * sigma
            edges.append((u, v, cost, var))

    with open(csv_path, "w", newline="", encoding="utf-8") as wf:
        w = csv.writer(wf)
        w.writerow(["From", "To", "Cost", "Var"])
        w.writerows(edges)

    print(f"wrote {len(edges)} edges to {csv_path}")


# 用法
if __name__ == "__main__":
    origin_maps_dir = "origin_maps/"
    target_maps_dir = "maps/"

    convert_tntp_to_csv(
        origin_maps_dir + "Anaheim_net.tntp",
        target_maps_dir + "Anaheim_network.csv",
        kappa=0.4,
        seed=0,
    )
