import pandas as pd, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","results")+os.sep
NAVY,BLUE,RED,GREEN,GREY,TXT="#14213D","#1F5FA8","#B5432F","#2E7D32","#9AA3AF","#1E1E24"
plt.rcParams.update({"font.family":"Liberation Sans","font.size":15,"axes.spines.top":False,"axes.spines.right":False,
  "axes.edgecolor":"#9AA3AF","axes.labelcolor":TXT,"xtick.color":TXT,"ytick.color":TXT,"savefig.dpi":250,
  "savefig.bbox":"tight","savefig.transparent":False})
# 1 funnel
F=pd.read_csv(R+"outcome_funnel.csv").set_index("init_grp")
st=["referred","examined","floor","approved1","is_law"]; lab=["referred","examined","floor","approved\n1st chamber","enacted"]
fig,ax=plt.subplots(figsize=(6.6,4.2))
for g,c in [("Government",BLUE),("Parliament",RED)]:
    ax.plot(range(5),F.loc[g,st],marker="o",ms=8,lw=3,color=c)
    ax.text(4.12,F.loc[g,"is_law"],f"{F.loc[g,'is_law']:.1f}%",va="center",fontsize=17,fontweight="bold",color=c)
ax.text(0.1,101,f"Government (n={int(F.loc['Government','n'])})",color=BLUE,fontsize=14,fontweight="bold",va="bottom")
ax.text(1.35,34,f"Parliament (n={int(F.loc['Parliament','n']):,})",color=RED,fontsize=14,fontweight="bold")
ax.set_xticks(range(5)); ax.set_xticklabels(lab,fontsize=13); ax.set_ylim(0,112); ax.set_xlim(-0.2,4.7)
ax.set_ylabel("% of bills reaching the stage"); ax.grid(axis="y",alpha=.25)
fig.savefig("img/funnel.png"); plt.close(fig)
# 2 day 60
D=pd.read_csv(R+"dl_conversions.csv"); d=D.days_presented.clip(lower=30)
fig,ax=plt.subplots(figsize=(6.6,3.9))
bins=np.arange(29.5,61.5,1); cnt,_=np.histogram(d,bins)
cols=[RED if b==60 else BLUE for b in range(30,61)]
ax.bar(range(30,61),cnt,color=cols,width=.85)
ax.axvline(60.5,color=NAVY,ls="--",lw=1.5); ax.text(59.3,cnt.max()*0.98,"60-day limit",ha="right",fontsize=13,color=NAVY)
ax.set_xlabel("days from presentation to publication"); ax.set_ylabel("conversion laws")
ax.set_xlim(29.3,61.5); ax.grid(axis="y",alpha=.25)
fig.savefig("img/day60.png"); plt.close(fig)
# 3 waits
seg=["presentation\n→ referral","referral\n→ examination","examination\n→ report"]
law=[6,14,29]; oth=[75,92.5,98]
fig,ax=plt.subplots(figsize=(6.6,3.9)); x=np.arange(3); w=.36
b1=ax.bar(x-w/2,law,w,color=GREEN,label="enacted laws"); b2=ax.bar(x+w/2,oth,w,color=GREY,label="bills not enacted")
for b,v in list(zip(b1,law))+list(zip(b2,oth)):
    ax.text(b.get_x()+b.get_width()/2,v+2,f"{v:g}",ha="center",fontsize=14,fontweight="bold",color=TXT)
ax.set_xticks(x); ax.set_xticklabels(seg,fontsize=13); ax.set_ylabel("median days (Chamber)")
ax.legend(frameon=False,fontsize=13,loc="upper left"); ax.set_ylim(0,118); ax.grid(axis="y",alpha=.25)
fig.savefig("img/waits.png"); plt.close(fig)
print("ok")
