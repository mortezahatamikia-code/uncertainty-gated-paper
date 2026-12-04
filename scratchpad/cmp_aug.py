import json, pathlib

old = json.loads(pathlib.Path(r"E:\work\research-few-shot\experiments\augmentation_sensitivity\results\augmentation_sensitivity.json").read_text(encoding="utf-8"))
new = json.loads(pathlib.Path(r"E:\work\research-few-shot\experiments\augmentation_sensitivity\results\augmentation_sensitivity_2026-12-04.json").read_text(encoding="utf-8"))

print(f"{'condition':13s} {'col':8s} {'OLD (Nov14, CPU)':>18s} {'NEW (Dec04, GPU)':>18s} {'delta':>10s}")
print("-" * 74)
for cond in ("views1", "views2", "views4", "views8", "replicate8", "geo8", "photo8"):
    a = old["conditions"][cond]["aggregate"]
    b = new["conditions"][cond]["aggregate"]
    for col, lab in (("lw_alpha", "rho*"), ("cov_cond", "kappa"),
                     ("ind_acc_pct", "ind%"), ("tr_acc_pct", "trans%")):
        av, bv = a[col + "_mean"], b[col + "_mean"]
        d = bv - av
        if col == "cov_cond":
            print(f"{cond:13s} {lab:8s} {av:18.1f} {bv:18.1f} {d:+10.1f}")
        elif col == "lw_alpha":
            print(f"{cond:13s} {lab:8s} {av:18.4f} {bv:18.4f} {d:+10.4f}")
        else:
            print(f"{cond:13s} {lab:8s} {av:18.2f} {bv:18.2f} {d:+10.2f}")
    print()

print("=" * 74)
print(f"total_seconds:  OLD {old['total_seconds']:.0f}s   NEW {new['total_seconds']:.0f}s   "
      f"speedup {old['total_seconds']/new['total_seconds']:.1f}x")
print(f"device:         OLD {old['protocol']['device']}   NEW {new['protocol']['device']}")

# per-episode identity on views8 transductive
o8 = [e["tr_acc_pct"] for e in old["conditions"]["views8"]["per_episode"]]
n8 = [e["tr_acc_pct"] for e in new["conditions"]["views8"]["per_episode"]]
same = sum(1 for x, y in zip(o8, n8) if abs(x - y) < 1e-9)
print(f"\nviews8 transductive, episode-wise identical: {same}/30  max|delta|={max(abs(x-y) for x,y in zip(o8,n8)):.6f}")
o1 = [e["ind_acc_pct"] for e in old["conditions"]["views1"]["per_episode"]]
n1 = [e["ind_acc_pct"] for e in new["conditions"]["views1"]["per_episode"]]
print(f"views1 inductive,    episode-wise identical: {sum(1 for x,y in zip(o1,n1) if abs(x-y)<1e-9)}/30  "
      f"max|delta|={max(abs(x-y) for x,y in zip(o1,n1)):.6f}")
