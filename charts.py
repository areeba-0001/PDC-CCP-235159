"""Generate required graphs from measured summary.csv."""
import argparse,csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--evidence",default="evidence");a=parser.parse_args()
    p=Path(a.evidence)
    rows=list(csv.DictReader((p/"summary.csv").open()))
    x=[int(r["workers"]) for r in rows[1:]]
    for key,title,ylabel,ideal in [("speedup","Speedup versus workers","Speedup (×)",x),("efficiency","Efficiency versus workers","Efficiency (%)",[100]*len(x))]:
        y=[float(r[key])*(100 if key=="efficiency" else 1) for r in rows[1:]]
        fig,ax=plt.subplots(figsize=(6.8,3.15))
        ax.plot(x,ideal,"--",color="#888",label="Ideal")
        ax.plot(x,y,"o-",color="#204e6e",label="Measured")
        if key=="speedup":ax.axhline(2,color="#b76d38",linestyle=":",label="4-worker target (2×)")
        for xx,yy in zip(x,y):ax.annotate(f"{yy:.2f}",(xx,yy),xytext=(0,7),textcoords="offset points",ha="center",fontsize=9)
        ax.set_xticks(x);ax.set_xlabel("Worker processes");ax.set_ylabel(ylabel);ax.set_title(title,color="black",fontweight="bold");ax.grid(alpha=.22);ax.set_ylim(bottom=0);ax.legend(fontsize=8);fig.tight_layout();fig.savefig(p/f"{key}.png",dpi=170);plt.close(fig)

if __name__=="__main__":main()
