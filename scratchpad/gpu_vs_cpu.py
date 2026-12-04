import json, pathlib

orig = json.loads(pathlib.Path(r"E:\work\research-few-shot\experiments\augmentation_sensitivity\results\augmentation_sensitivity.json").read_text(encoding="utf-8"))
smoke = json.loads(pathlib.Path(r"E:\work\research-few-shot\scratchpad\aug_smoke.json").read_text(encoding="utf-8"))

print("ORIGINAL (CPU, Nov 14) episode 0:")
print("  canonical_view_max_abs_diff:", orig["episode_meta"][0].get("canonical_view_max_abs_diff"))
print("  episode_seconds:", orig["episode_meta"][0].get("episode_seconds"))
for cond in ("views1", "views8", "geo8", "photo8"):
    r = orig["conditions"][cond]["per_episode"][0]
    print(f"  {cond:10s} alpha={r['lw_alpha']:.6f} cond={r['cov_cond']:.1f} ind={r['ind_acc_pct']:.6f} tr={r['tr_acc_pct']:.6f}")

print("\nSMOKE (CUDA, now) episode 0:")
print("  canonical_view_max_abs_diff:", smoke["episode_meta"][0].get("canonical_view_max_abs_diff"))
print("  episode_seconds:", smoke["episode_meta"][0].get("episode_seconds"))
for cond in ("views1", "views8", "geo8", "photo8"):
    r = smoke["conditions"][cond]["per_episode"][0]
    print(f"  {cond:10s} alpha={r['lw_alpha']:.6f} cond={r['cov_cond']:.1f} ind={r['ind_acc_pct']:.6f} tr={r['tr_acc_pct']:.6f}")

print("\n=== DELTAS (CUDA - CPU) ===")
for cond in ("views1", "views8", "geo8", "photo8"):
    a = orig["conditions"][cond]["per_episode"][0]
    b = smoke["conditions"][cond]["per_episode"][0]
    print(f"  {cond:10s} d_ind={b['ind_acc_pct']-a['ind_acc_pct']:+.6f}  d_tr={b['tr_acc_pct']-a['tr_acc_pct']:+.6f}  "
          f"d_alpha={b['lw_alpha']-a['lw_alpha']:+.8f}  d_cond={b['cov_cond']-a['cov_cond']:+.1f}")
