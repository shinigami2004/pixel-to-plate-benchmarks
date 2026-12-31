from build import *
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import MaxNLocator,FormatStrFormatter
from matplotlib.lines import Line2D
mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.edgecolor':'#a6b4bf','xtick.color':'#42566b','ytick.color':'#243c50','axes.labelcolor':'#203d54','axes.grid':False,'text.color':'#152f46','ytick.major.size':0,'xtick.major.size':3,'pdf.fonttype':42,'savefig.facecolor':'white','axes.labelpad':9})
pal=['#58738c','#366498','#28465a','#6892b9','#3062ac','#264688','#139b8c','#07695e','#916aba','#653994','#409753','#1a6537','#c65a1b','#b03857','#852756']
col=dict(zip(models,pal));navy='#16334c';teal='#087d78';orange='#c65220'
heat=LinearSegmentedColormap.from_list('lagoon',['#f1f5fa','#bee5de','#52bbb1','#0f747b','#183651']);heat.set_bad('#ebedf0')
idx=[]
def emit(fig,key,name,cap,src):
 target=F/group;target.mkdir(exist_ok=True);stem=target/key
 for ext in ['pdf','png']:fig.savefig(stem.with_suffix('.'+ext),dpi=300,bbox_inches='tight',pad_inches=.16)
 plt.close(fig);idx.append(dict(group=group,key=key,name=name,caption=cap,file=stem.relative_to(O).as_posix(),data=src+'.csv'))
def dots(df,cols,labels,xlab,key,name,cap,src,mode='',unit=False,ci=None):
 a=df[cols];n=len(a);fig,ax=plt.subplots(figsize=(10.4,max(2,n*.36+.7)))
 ys=np.arange(n);ax.set_yticks(ys,list(a.index));ax.tick_params(axis='y',pad=9);ax.set_ylim(n-.45,-.55);ax.set_xlabel(xlab)
 for j in range(0,n,2):ax.axhspan(j-.47,j+.47,color='#f4f8fa',zorder=-1)
 if len(cols)==2:ax.hlines(ys,a.min(axis=1),a.max(axis=1),lw=2,color='#a5bfcb')
 if ci:ax.hlines(ys,df[ci[0]],df[ci[1]],color='#72959f',lw=2.5)
 if mode=='delta':ax.axvline(0,color='#74828a',ls='--',lw=1)
 for j,k in enumerate(cols):
  y=ys+(0 if len(cols)<=2 else .18*(j-(len(cols)-1)/2))
  c=([teal,'#e67836','#514699'][j] if len(cols)>1 else [col[m] for m in a.index])
  ax.scatter(a[k],y,c=c,marker=['o','D','s'][j],s=[49,31,28][j],lw=.6,edgecolor='white',label=labels[j],zorder=4)
  for i,v in enumerate(a[k]):
   s='—' if pd.isna(v) else str(int(v)) if mode=='int' else f'{v:.3f}'
   ax.text(1.017+j*.116,i,s,transform=ax.get_yaxis_transform(),ha='left',va='center',fontsize=9.2,color=([teal,'#ac4815','#524596'][j] if len(cols)>1 else navy),fontweight='bold' if j==0 else 'normal')
  ax.text(1.017+j*.116,-.82,labels[j],transform=ax.get_yaxis_transform(),fontsize=8.6,fontweight='bold',color=([teal,'#ac4815','#524596'][j] if len(cols)>1 else navy))
 if len(cols)>1:ax.legend(loc='lower left',ncol=3,bbox_to_anchor=(0,1),frameon=False,borderaxespad=0)
 if unit:ax.set_xlim(-.015,1.015)
 elif mode=='int':ax.xaxis.set_major_locator(MaxNLocator(integer=True,nbins=6))
 elif mode!='time':ax.xaxis.set_major_formatter(FormatStrFormatter('%.3f'))
 fig.subplots_adjust(right=.93-len(cols)*.085)
 emit(fig,key,name,cap,src)
def tiles(keys,key,name,label,cap,leg=None):
 valid=[m for m in models if any(E.loc[E.model==m,k].notna().any() for k in keys)]
 nc=3 if len(valid)>2 else len(valid);nr=(len(valid)+nc-1)//nc
 fig,arr=plt.subplots(nr,nc,squeeze=False,figsize=(10.6 if nc>1 else 7.6,1.56*nr+.65 if nr>1 else 3.4),sharex=True,sharey=len(keys)==1 and keys[0] in ['p','r','ap','ap50','f1'])
 for ax in arr.flat:ax.set_visible(False)
 for l,m in enumerate(valid):
  ax=arr.flat[l];ax.set_visible(True);q=E[E.model==m]
  for j,k in enumerate(keys):
   if q[k].isna().all():continue
   cc=[teal,orange,'#67509c'][j] if len(keys)>1 else col[m]
   ax.plot(q.epoch,q[k],lw=1.55,color=cc)
   if k=='ap':ax.scatter(S.loc[m,'peak_epoch'],S.loc[m,'ap'],s=22,color=orange,zorder=3,edgecolor='white',lw=.6)
  ax.text(0,1.017,m,ha='left',va='bottom',fontsize=9.8,fontweight='bold',transform=ax.transAxes,color=col[m])
  ax.set_xticks([1,10,20,30,40,50]);ax.tick_params(labelsize=8)
  ax.yaxis.set_major_locator(MaxNLocator(nbins=3));ax.set_xlim(1,50)
  ax.ticklabel_format(axis='y',style='plain',useOffset=False)
  if l+nc>=len(valid):ax.tick_params(labelbottom=True)
 if leg:fig.legend([Line2D([0],[0],color=x,lw=2.4) for x in [teal,orange,'#67509c'][:len(leg)]],leg,ncol=len(leg),frameon=False,loc='upper center',bbox_to_anchor=(.51,1.035))
 fig.supylabel(label,x=.018,fontsize=11);fig.supxlabel('Epoch',fontsize=11,y=.005)
 fig.subplots_adjust(wspace=.37,hspace=.57,bottom=.11 if nr>1 else .22,left=.105,top=.91 if nr>1 else .81,right=.99)
 emit(fig,key,name,cap+' Panels include runs with an available series.','Epochs_750')
def matrix(d,key,name,cap,src,fmt='.3f',size=(10,9),annotate=True):
 fig,ax=plt.subplots(figsize=size);z=d.values.astype(float)
 low=np.nanmin(z);high=np.nanmax(z)
 pic=ax.imshow(z,cmap=heat,aspect='auto',interpolation='nearest')
 ax.set_xticks(np.arange(len(d.columns)),d.columns,rotation=45,ha='right',fontsize=8.6);ax.set_yticks(np.arange(len(d)),[str(x).replace('_',' ') for x in d.index],fontsize=8.7)
 ax.spines['bottom'].set_visible(False);ax.tick_params(axis='x',length=0)
 if annotate:
  for (i,j),v in np.ndenumerate(z):
   ax.text(j,i,'—' if np.isnan(v) else format(v,fmt),fontsize=8 if d.shape[1]<12 else 7.3,ha='center',va='center',color='white' if v>low+.6*(high-low) else navy)
 else:fig.colorbar(pic,ax=ax,fraction=.025,pad=.02)
 emit(fig,key,name,cap,src)
group='01_Validation'
v='The 15 runs used 50 epochs at 640 px. Each pair comes from the same training log. Validation routines and physical batch sizes differ.'
dots(S,['ap','end_ap'],['Peak','Final'],'Validation mAP at IoU 0.50–0.95','peak','Peak and final validation mAP',v+' The expanded axis makes small differences visible.','Validation_15')
dots(S,['peak_epoch'],['Epoch'],'Epoch of maximum validation mAP50–95','when','Timing of the validation peak','Epochs are numbered 1–50. The first maximum is reported. Selection by trainer fitness can produce a different checkpoint.','Validation_15','int')
dots(S,['drop'],['Change'],'Peak minus final validation mAP50–95','drop','Change after the peak','A positive value indicates a lower score at epoch 50. A single decline does not establish overfitting.','Validation_15')
dots(S,['mean_last5','end_ap'],['Mean','Final'],'Validation mAP50–95','tail','Last five epochs and final score','The mean spans epochs 46–50. Variation within a run does not estimate variation across seeds.','Validation_15')
for k,label,short in [('ap','mAP50–95','AP'),('ap50','mAP50','AP50'),('p','Precision','P'),('r','Recall','R'),('f1','F1 from aggregate precision and recall','F1')]:
 note='The Torchvision runs use a fixed score of 0.25 at IoU 0.50. Other validation routines use different operating points.' if k in ['p','r','f1'] else 'Validation metrics are descriptive across trainers.'
 if k=='f1':note+=' F1 here is 2PR/(P+R) from the logged averages and differs from mean per-class F1.'
 if k!='ap':dots(S,[k,'end_'+k],['At peak','Final'],label,'val_'+k,label+' at peak and final epochs','At peak uses the epoch selected by mAP50–95. '+note,'Validation_15')
 tiles([k],'curve_'+k,label+' across 50 epochs',label if k!='f1' else 'F1 from P and R',note+(' Orange marks each maximum.' if k=='ap' else ''))
matrix(S[['p','r','f1','ap50','ap','end_ap']].rename(columns=dict(p='Precision',r='Recall',f1='F1 from P, R',ap50='mAP50',ap='mAP50–95',end_ap='Final mAP')),'profile','Validation profile','All columns except the last refer to one common epoch per model, chosen by validation mAP50–95. The final column uses epoch 50.','Validation_15',size=(8,6.4))
group='02_Training'
dots(S,['batch'],['Batch'],'Images per training microbatch','batch','Physical batch size','RetinaNet and Faster R-CNN accumulate gradients over two microbatches of four. Other trainers can apply their own accumulation rules.','Validation_15','int')
dots(S,['minutes'],['Minutes'],'Recorded training time (min)','duration','Recorded training duration','The logs span different hardware and timing boundaries. YOLOv5 logs lack a comparable time field.','Validation_15','time')
for k,label in [('box','Box regression'),('cls','Classification'),('obj','Objectness'),('dfl','Distribution focal loss'),('l1','L1 regression')]:
 tiles(['train_'+k,'val_'+k],'loss_'+k,label+' loss histories',label if 'loss' in label else label+' loss','Each panel has its own vertical scale. Compare trajectories within a model. RT-DETR-L uses GIoU for its box term. Torchvision did not log validation loss.',['Training','Validation'])
tiles(['rpn_obj','rpn_box'],'rpn','Faster R-CNN region proposals','Proposal loss','The proposal network predicts foreground likelihood and region coordinates.',['Objectness','Regression'])
tiles(['lr','lr1','lr2'],'lr','Learning-rate schedules','Learning rate','Optimizer groups use the original log order. Coincident lines overlap.',['Group 0 or single','Group 1','Group 2'])
for ks,key,n,l,labels in [(['val_ap75'],'val75','Validation AP at IoU 0.75','AP75',None),(['AP_small','AP_medium','AP_large'],'size_ap','Validation AP by object size','AP',['Small','Medium','Large']),(['AR_small','AR_medium','AR_large'],'size_ar','Validation recall by object size','Average recall',['Small','Medium','Large']),(['AR1','AR10','AR100'],'limits','Validation recall by detection limit','Average recall',['1','10','100']),(['peak_MiB'],'memory','Peak memory recorded per epoch','Memory (MiB)',None),(['val/inference_ms','val/NMS_ms'],'v7_time','YOLOv7 validation timing','Time (ms)',['Inference','Suppression']),(['metrics/macro_F1(B)'],'v7_f1','YOLOv7 class-averaged F1','Macro F1',None),(['train/total_loss'],'v7_loss','YOLOv7 combined training loss','Total loss',None)]:tiles(ks,key,n,l,'This metric is present only in the indicated native logs.',labels)
print('TRAIN READY',flush=True)
group='03_Common_test'
ref='Nine checkpoints share the same 51 test photographs. '
for cols,labs,key,name,cap,mode in [
 (['mAP50','mAP75','mAP50_95'],['AP50','AP75','Mean'],'test_ap','Held-out localization','Mean averages precision over ten IoU thresholds from 0.50 through 0.95.',''),
 (['precision','recall'],['P','R'],'test_pr','Test precision and recall','Values use the descriptive mean-F1 operating point.',''),
 (['macro_F1','weighted_F1'],['Macro','Weighted'],'test_f1','Class-averaged F1','Macro gives equal weight to supported classes. Weighted F1 uses annotation counts.',''),
 (['box_P','box_R','Box F1'],['P','R','F1'],'fixed','Box metrics at confidence 0.25','One-to-one overlap matching uses IoU 0.50 and class agreement.',''),
 (['TP'],['TP'],'tp','Correct detections','Matched objects at confidence 0.25 out of 610 annotated instances.','int'),
 (['FP','FN'],['FP','FN'],'errors','False positives and misses','Extra boxes and missed objects at confidence 0.25. A label error contributes to both counts.','int'),
 (['set_P','set_R','set_F1'],['P','R','F1'],'lists','Ingredient-list performance','Repeated labels collapse within a photo. A class that appears several times only needs to be identified once.',''),
 (['exact'],['Exact'],'exact','Complete ingredient lists','Number of test photos with exactly the annotated ingredient set, without additions or omissions.','int'),
 (['exact_rate'],['Fraction'],'rate','Fraction of complete ingredient lists','Exact photo count divided by 51.',''),
 (['inference_ms'],['ms'],'latency','Observed inference time','Timing boundaries differ. Torchvision includes transforms and postprocessing. These observations cannot establish deployment speed.','time'),
 (['parameters_M'],['Millions'],'params','Detector size in millions of parameters','Parameter count describes model capacity. It does not measure peak memory.','time')]:
 dots(test,cols,labs,{'exact':'Photographs out of 51','tp':'Matched boxes','errors':'Box count','params':'Parameters (millions)','latency':'Time (ms per image)'}.get(key,name),key,name,ref+cap,'Common_test_9',mode)
for k,low,hi,name,mode in [('Box F1','low','high','Box F1',''),('delta','low_delta','high_delta','Box F1 difference from YOLO26n','delta')]:
 dots(test,[k],['Estimate'],name,'ci_'+low,name+' with 95% intervals',ref+'Percentile intervals use 10,000 image resamples. Differences use paired draws. These intervals apply only to fixed-threshold box F1.','Common_test_9',mode,ci=(low,hi))
for k,label in [('FP','False positives'),('FN','Misses'),('TP','True positives')]:
 matrix(I.pivot(index='Photo',columns='model',values=k)[tested],'photos_'+k,label+' by photograph','Photo IDs follow the study order. Each cell counts boxes at confidence 0.25.','Photo_errors','.0f',(8,12.5))
group='04_Curves_and_classes'
for k,x,y in [('PR','Recall','Precision'),('F1','Confidence','F1'),('P','Confidence','Precision'),('R','Confidence','Recall'),('IoU','Intersection over union','mAP')]:
 fig,ax=plt.subplots(figsize=(10.2,5))
 for i,m in enumerate(tested):
  z=U[(U.model==m)&(U.curve==k)]
  a,b=(J.columns.astype(float),J.loc[m].values) if k=='IoU' else (z.x,z.y)
  ax.plot(a,b,color=col[m],label=m,ls=['-','--',':'][i%3],marker='o' if k=='IoU' else None,ms=4,lw=1.85)
 ax.set(xlabel=x,ylabel=y,ylim=(-.01,1.01),xlim=(.495,.955) if k=='IoU' else (0,1));ax.legend(loc='center left',bbox_to_anchor=(1.01,.5),frameon=False)
 emit(fig,'test_'+k+'_curve',y+' by '+x.lower(),ref+'Lines show means across the 28 represented ingredient classes. The threshold sweep is descriptive.','AP_by_IoU' if k=='IoU' else 'Curve_points')
for k in ['precision','recall','F1','AP50','AP75','AP50_95']:
 v=C[C.protocol=='Common test'].pivot(index='ingredient',columns='model',values=k)[tested]
 matrix(v,'classes_'+k,k.replace('50_95','50–95').capitalize().replace('Ap','AP')+' by ingredient','Only 28 classes have test objects. Dashes mark unsupported categories. Color intensity follows the observed range in this figure.','Class_metrics')
for tag in ['Counts','Fractions']:
 for typ in ['matched','missed']:
  def per(m):
   a=matrices[m,tag]
   s=pd.Series(np.diag(a)[:-1],index=a.index[:-1]) if typ=='matched' else a.iloc[-1,:-1].copy()
   return s.where(matrices[m,'Counts'].sum(axis=0).iloc[:-1]>0)
  matrix(pd.DataFrame({m:per(m) for m in tested}),tag+'_'+typ,('Correct class' if typ=='matched' else 'Background prediction')+' by annotated class, '+tag.lower(),'Diagonal entries show correct matches. The background row captures unmatched annotations. Full matrices with off-diagonal errors are in Confusion.csv.','Confusion','.0f' if tag=='Counts' else '.3f')
group='05_Separate_replay'
for keys,labels,key in [(['mAP50','mAP75','mAP50-95'],['AP50','AP75','Mean'],'AP'),(['Precision','Recall'],['P','R'],'PR'),(['Macro F1','Weighted F1'],['Macro','Weighted'],'F1')]:
 dots(replay,keys,labels,'Export replay score','replay_'+key,'YOLOv5 prediction replay, '+key,'Two saved detection exports were rescored separately. Checkpoint identity cannot be established from the exports.','Prediction_replay_2')
matrix(C[C.protocol=='Prediction replay'].pivot(index='ingredient',columns='model',values=['AP50','AP75','AP50_95','F1']).rename(columns={'AP50_95':'AP'}).pipe(lambda a:a.set_axis([f'{x} / {y}' for x,y in a.columns],axis=1)),'v5_classes','YOLOv5 classes in replay','AP averages ten IoU thresholds. Missing test categories have no score.','Class_metrics',size=(8.5,10))
save(pd.DataFrame(idx),'Review_figures');print('FIGURES',len(idx))

