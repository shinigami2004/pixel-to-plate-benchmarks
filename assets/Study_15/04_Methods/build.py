from pathlib import Path
import pandas as pd,numpy as np, json,hashlib,shutil,sys,os
O=Path(__file__).resolve().parents[1];R=O.parent;B=R/'01_YOLO/Baseline_runs';D=O/'02_Data';F=O/'03_Figures';W=O/'04_Methods/work'
def read(p):
 d=pd.read_csv(p,skipinitialspace=True);d.columns=d.columns.str.strip()
 return d
def save(df,n): df.to_csv(D/(n+'.csv'),index=False,encoding='utf-8-sig')
base=read(B/'All_runs.csv').set_index('Detector')
test=read(R/'Comparison.csv').set_index('Detector'); replay=read(B/'Test_replay.csv').set_index('Model')
models=list(base.index);tested=list(test.index)
def folder(m):
 return (B if m.startswith('YOLOv') else R/('01_YOLO' if m.startswith('YOLO') else '02_Alternative_Models'))/m
paths=[B/'All_runs.csv',B/'Test_replay.csv',R/'Comparison.csv',B/'Methods.txt',R/'Methods.txt',R/'Nine_detectors.xlsx',B/'Validation.xlsx']
save(test.reset_index(),'Common_test_9');save(replay.reset_index(),'Prediction_replay_2')
ep=[];sm=[];cl=[];iou=[];pts=[];ims=[];raws=[];matrices={}
for m in models:
 f=folder(m);a=f/'Run/Epochs.csv';b=f/'Run/results.csv';paths.extend([a,b]);q=read(a);raw=read(b)
 assert len(raw)==len(q)==50,(m,len(raw),len(q))
 raws.append(raw.assign(Detector=m,Report_epoch=range(1,51)))
 z=q.rename(columns={'Epoch':'epoch','Precision':'p','Recall':'r','mAP50':'ap50','mAP50-95':'ap'})[['epoch','p','r','ap50','ap']].copy()
 assert np.array_equal(z.epoch,np.arange(1,51)),m
 z['epoch']=z.epoch.astype(int)
 z['f1']=2*z.p*z.r/(z.p+z.r).replace(0,np.nan)
 z.insert(0,'model',m)
 for c,v in [('train_box',['train/box_loss','train/giou_loss','bbox_regression','loss_box_reg']),('train_cls',['train/cls_loss','classification','loss_classifier']),('val_box',['val/box_loss','val/giou_loss']),('val_cls',['val/cls_loss']),('lr',['lr/pg0','x/lr0','lr']),('lr1',['lr/pg1','x/lr1']),('lr2',['lr/pg2','x/lr2']),('rpn_obj',['loss_objectness']),('rpn_box',['loss_rpn_box_reg']),('val_ap75',['metrics/mAP75(B)','mAP75']),('minutes',[])]:
  z[c]=next((raw[vv] for vv in v if vv in raw),np.nan)
 for role in ['train','val']:
  for loss in ['obj','dfl','l1']:
   k=role+'/'+loss+'_loss'
   if k in raw:z[role+'_'+loss]=raw[k]
 if 'time' in raw:z.minutes=raw.time/60
 if 'seconds' in raw:z.minutes=raw.seconds.cumsum()/60
 for k in ['AP_small','AP_medium','AP_large','AR1','AR10','AR100','AR_small','AR_medium','AR_large','peak_MiB','val/inference_ms','val/NMS_ms','metrics/macro_F1(B)','train/total_loss']:
  if k in raw:z[k]=raw[k]
 i=z.ap.idxmax();row=base.loc[m]
 assert abs(z.ap.max()-row['Peak mAP50-95'])<1e-6 and i+1==row['Peak epoch'] and abs(z.ap.iloc[-1]-row['Final mAP50-95'])<1e-6,m
 s=dict(model=m,batch=int(row.Batch),epochs=50,pixels=640,peak_epoch=i+1,minutes=z.minutes.iloc[-1],evidence='Common test' if m in tested else 'Prediction replay' if m in replay.index else 'Validation only')
 for k in ['ap','ap50','p','r','f1']:
  s[k]=z[k].iloc[i];s['end_'+k]=z[k].iloc[-1];s['max_'+k]=z[k].max();s['arg_'+k]=z[k].idxmax()+1
 s['drop']=s['ap']-s['end_ap'];s['mean_last5']=z.ap.tail().mean();s['sd_last5']=z.ap.tail().std()
 ep.append(z);sm.append(s)
 if m in tested or m in replay.index:
  p=f/'Test'/('Classes.csv' if m in tested else 'Rescored_classes.csv');paths.append(p)
  d=read(p);d.columns=['ingredient','objects','precision','recall','F1','AP50','AP75','AP50_95'];d.loc[d.objects==0,d.columns[2:]]=np.nan
  assert d.objects.sum()==610 and (d.objects>0).sum()==28
  cl.append(d.assign(model=m,protocol=s['evidence']))
 if m in tested:
  for tag in ['AP_by_IoU','Images','PR_points','F1_points','P_points','R_points','Counts','Fractions']:
   p=f/'Test'/(tag+'.csv');paths.append(p);d=read(p)
   if tag=='AP_by_IoU':
    d=d[d.ingredient.isin(cl[-1].query('objects>0').ingredient)]
    assert abs(d.iloc[:,1:].mean().mean()-test.loc[m,'mAP50_95'])<1e-5,(m,d.shape,d.iloc[:,1:].mean().mean())
    iou.append(dict(model=m,**d.iloc[:,1:].mean().to_dict()))
   elif tag=='Images':
    assert len(d)==51 and all(d[k].sum()==test.loc[m,k] for k in ('TP','FP','FN'))
    ims.append(d.assign(model=m))
   elif tag in ['Counts','Fractions']:matrices[m,tag]=d.set_index('Predicted')
   else:
    data=d.iloc[:,:2].copy();data.columns=['x','y'];pts.append(data.assign(model=m,curve=tag.split('_')[0]))
E=pd.concat(ep,ignore_index=True);S=pd.DataFrame(sm).set_index('model');C=pd.concat(cl,ignore_index=True);J=pd.DataFrame(iou).set_index('model');U=pd.concat(pts,ignore_index=True);I=pd.concat(ims,ignore_index=True)
assert E.shape[0]==750 and len(S)==15 and len(test)==9 and len(replay)==2
test['box_P']=test.TP/(test.TP+test.FP);test['box_R']=test.TP/(test.TP+test.FN)
test['exact_rate']=test.exact/51
assert np.allclose(2*test.TP/(2*test.TP+test.FP+test.FN),test['Box F1'])
save(test.reset_index(),'Common_test_9');save(S.reset_index(),'Validation_15');save(E,'Epochs_750');save(pd.concat(raws,ignore_index=True),'Native_logs_750');save(C,'Class_metrics');save(J.reset_index(),'AP_by_IoU');save(U,'Curve_points');save(I,'Photo_errors')
save(pd.concat([d.reset_index().assign(model=m,scale=t) for (m,t),d in matrices.items()]),'Confusion')
save(pd.DataFrame([dict(source=p.relative_to(R).as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in paths]),'Sources')
print(S[['ap','ap50','p','r','f1','minutes']].round(3).to_string());print(E.isna().sum()[E.isna().sum()>740]);print(U.groupby('curve').size());print('DATA READY',flush=True)

