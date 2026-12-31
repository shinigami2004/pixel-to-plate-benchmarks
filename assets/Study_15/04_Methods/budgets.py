"""Build the 15-model validation supplement from the recorded series. Python 3.11, Matplotlib."""
from pathlib import Path
import csv, statistics as st, math, hashlib
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import FormatStrFormatter,MaxNLocator
from matplotlib.lines import Line2D
out=Path(__file__).resolve().parents[1]
d=out/'02_Data'
group='00_Comparison'
figs=out/'03_Figures'/group
figs.mkdir(exist_ok=True,parents=True)
def rows(n):
 with (d/n).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def save(n,v):
 with (d/n).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(v[0]));w.writeheader();w.writerows(v)
for r in rows('Sources.csv'):
 assert hashlib.sha256((out.parent/r['source']).read_bytes()).hexdigest()==r['sha256'],r['source']
ep=rows('Epochs_750.csv')
logs=rows('Validation_15.csv')
assert len(ep)==750 and len(logs)==15
snap=[];windows=[];budget=[]
for r in logs:
 m=r['model'];z=[e for e in ep if e['model']==m];a=[float(e['ap']) for e in z]
 assert [int(e['epoch']) for e in z]==list(range(1,51))
 assert math.isclose(max(a),float(r['ap'])) and int(r['peak_epoch'])==a.index(max(a))+1
 def first(n):return next(i+1 for i in range(51-n) if min(a[i:i+n])>=.60)
 best=max(a);last=a[-10:]
 values=dict(model=m,first_600=first(1),start_five_600=first(5),confirmed_600=first(5)+4,near_peak=sum(v>=best-.01 for v in a),mean_41_50=st.mean(last),sd_41_50=st.stdev(last),gap_50_95=float(r['ap50'])-best,early_mean=st.mean(a[:10]),late_minus_early=st.mean(last)-st.mean(a[:10]),gain_after_10=best-max(a[:10]),gain_after_25=best-max(a[:25]))
 snap.append(values)
 for i in range(0,50,5):windows.append(dict(model=m,start=i+1,end=i+5,mean_ap=st.mean(a[i:i+5])))
 for i in (5,10,15,20,25,30,35,40,45,50):
  v=max(a[:i]);budget.append(dict(model=m,budget=i,best_so_far=v,first_peak_epoch=a.index(v)+1,ap_at_budget=a[i-1],remaining_gain=best-v))
save('Learning_15.csv',snap);save('Windows_150.csv',windows);save('Budget_150.csv',budget)
mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.edgecolor':'#aabcc3','xtick.color':'#38586b','ytick.color':'#113248','axes.labelcolor':'#163a50','axes.grid':False,'text.color':'#17394b','ytick.major.size':0,'xtick.major.size':3,'pdf.fonttype':42,'axes.labelpad':9})
teal='#00796e';navy='#153657';coral='#b74c28'
index=[]
def emit(fig,key,name,cap,src='Learning_15'):
 for ext in ('png','pdf'):fig.savefig(figs/(key+'.'+ext),dpi=300,bbox_inches='tight',pad_inches=.18,facecolor='white',metadata={'Creator':'Pixel to Plate'})
 plt.close(fig)
 index.append(dict(group=group,key=key,name=name,caption=cap,file='03_Figures/'+group+'/'+key,data=src+'.csv'))
def matrix(data,col,labels,key,title,cap,src):
 fig,ax=plt.subplots(figsize=(11.3,6.35))
 order=[r['model'] for r in logs]
 vals=[[q[col] for q in data if q['model']==m] for m in order]
 palette=LinearSegmentedColormap.from_list('lagoon',['#f0f5f8','#b6e1d7','#70c8bc','#096f72','#143a57'])
 ax.imshow(vals,vmin=.590,vmax=.648,cmap=palette,aspect='auto')
 ax.set_yticks(range(15),order);ax.set_xticks(range(10),labels)
 ax.xaxis.tick_top();ax.tick_params(axis='both',length=0,pad=9)
 for i,v in enumerate(vals):
  for j,x in enumerate(v):ax.text(j,i,f'{x:.3f}',color='white' if x>=.627 else navy,ha='center',va='center',fontsize=9.4)
 ax.spines['bottom'].set_visible(False)
 emit(fig,key,title,cap+' Darker cells indicate higher AP. Colour is clipped below 0.590. The labels show the measured values.',src)
matrix(windows,'mean_ap',[f'{i+1}–{i+5}' for i in range(0,50,5)],'windows','Learning in five-epoch windows','Each cell averages validation mAP50–95 over the five indicated epochs. Read across a row to see when gains slowed.','Windows_150')
matrix(budget,'best_so_far',[str(i) for i in range(5,51,5)],'budget','Best AP available by each epoch budget','Each column includes only epochs up to that limit. Later improvements may be small. Equal epochs do not imply equal GPU time.','Budget_150')
def dot(k,title,cap,label,k2=None,legend=None,integer=False,asc=False):
 data=sorted(snap,key=lambda r:r[k],reverse=not asc)
 fig,ax=plt.subplots(figsize=(10.7,6.1))
 ax.set_yticks(range(15),[v['model'] for v in data]);ax.set_ylim(14.55,-.55);ax.tick_params(axis='y',pad=10)
 allv=[v[n] for v in data for n in ([k,k2] if k2 else [k])]
 lo=min(allv);hi=max(allv);span=max(hi-lo,.001)
 if integer or k in ['sd_41_50','gain_after_25']:lo=0;span=hi
 ax.set_xlim(lo-.035*span,hi+.15*span)
 for i,v in enumerate(data):
  if i%2==0:ax.axhspan(i-.49,i+.49,color='#f2f6f9',zorder=-2)
  x=v[k];y=v[k2] if k2 else None
  if k2:
   ax.plot([y,x],[i,i],lw=2,c='#9ab5c2',zorder=1);ax.scatter(y,i,color=coral,s=44,zorder=3)
  ax.scatter(x,i,s=48,c=teal,zorder=4)
  ax.text(hi+.12*span,i,str(x) if integer else f'{x:.3f}',va='center',ha='right',fontsize=10,fontweight='bold',color=navy)
 ax.xaxis.set_major_locator(MaxNLocator(nbins=7,integer=integer))
 if not integer:ax.xaxis.set_major_formatter(FormatStrFormatter('%.3f'))
 if legend:ax.legend(handles=[Line2D([],[],marker='o',ls='',color=c,label=t) for c,t in zip([coral,teal],legend)],loc='lower center',bbox_to_anchor=(.5,1),frameon=False,ncol=2)
 ax.set_xlabel(label)
 emit(fig,k,title,cap)
dot('confirmed_600','When did validation AP stay above 0.600?','Orange marks the first epoch at or above 0.600. The second point and number mark completion of five consecutive qualifying epochs. The threshold is descriptive.','Epoch','first_600',['First qualifying epoch','Five consecutive epochs confirmed'],True,True)
dot('near_peak','How often did each run stay near its peak?','Count of epochs within 0.010 mAP50–95 of that run’s best score. A run can be consistent even if its absolute AP is modest.','Epochs within 0.010 of the run maximum',integer=True)
dot('mean_41_50','Performance over the final ten epochs','Mean validation mAP50–95 over epochs 41–50. This gives each late epoch equal weight and reduces the influence of a single high score. The axis is expanded.','Mean validation mAP50–95')
dot('sd_41_50','Variation in the final ten epochs','Sample standard deviation over epochs 41–50. A small value describes one training trajectory. It cannot estimate repeatability across seeds.','Within-run standard deviation of mAP50–95',asc=True)
dot('gain_after_25','What did the second half add?','Best validation mAP50–95 through epoch 50 minus the best through epoch 25. Zero means the later epochs did not improve the earlier maximum.','Additional validation mAP50–95')
dot('gap_50_95','How much does the overlap rule matter?','mAP50 minus mAP50–95 at the same peak mAP50–95 epoch. A larger gap means performance fell more under the stricter average. This measure does not isolate the cause. The axis is expanded.','Absolute difference in AP',asc=True)
save('Figures.csv',index+rows('Review_figures.csv'))
print('Generated',len(index),'comparison pairs.')


