import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
s=json.load(open("results/summary.json"))
cfgs=[c for c in s["configs"] if c["eligible"]>=5][:12]
fig,ax=plt.subplots(figsize=(7,3.6))
y=[c["config"].replace(".s3.us-east-2.amazonaws.com"," (S3)") for c in cfgs][::-1]; x=[c["rate_pct"] for c in cfgs][::-1]
ax.barh(y,x,color="#38618c")
for i,c in enumerate(cfgs[::-1]):
    ax.text(c["rate_pct"]+3,i,f'{c["strict"]}/{c["eligible"]}',va="center",fontsize=8)
ax.set_xlabel("Strict CORS-blocked share of eligible episodes (%)")
ax.set_xlim(0,112); ax.set_title("Strict rate by hosting configuration")
plt.tight_layout(); plt.savefig("figures/fig2_configs.pdf"); plt.savefig("figures/fig2_configs.png",dpi=150)
# funnel
fig,ax=plt.subplots(figsize=(7,2.8))
labels=["frame feeds","sample scanned","declared VTT","eligible","strict"]
vals=[s["frame"]["feeds"],s["sample_scanned"],s["checked_declared"],s["eligible"],s["strict"]]
ax.bar(labels,vals,color=["#999999","#b0c4de","#6a9cc6","#38618c","#c0392b"])
for i,v in enumerate(vals): ax.text(i,v,str(v),ha="center",va="bottom")
ax.set_ylabel("count"); ax.set_ylim(0,8600); ax.set_title("CaptionOrigin funnel")
plt.tight_layout(); plt.savefig("figures/fig1_funnel.pdf"); plt.savefig("figures/fig1_funnel.png",dpi=150)
print("figures done")
