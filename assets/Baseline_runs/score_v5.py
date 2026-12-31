"""Rescore exported YOLOv5 detections. Run from Baseline_runs using Python 3.11, numpy and PyYAML.
Uses the 640 px project annotation table. No weights are loaded or altered.
"""
from pathlib import Path
from collections import defaultdict
import csv, json
import numpy as np
import yaml

base=Path(__file__).resolve().parent
root=base.parents[1]
def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def write(p,data):
    with p.open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(data)
def score(model):
    classes=yaml.safe_load((base/model/'Run/ai_cook.yaml').read_text())['names']
    annot=defaultdict(list)
    for r in read(root/'Annotations.csv'):
        x,y,w,h=(float(r[k]) for k in ('x','y','width','height'))
        annot[Path(r['File']).stem].append([classes.index(r['Ingredient']),x,y,x+w,y+h])
    labels=base/model/'Test/labels'
    assert len(annot)==51 and set(annot)=={f.stem for f in labels.glob('*.txt')}
    preds=[]; targets=[]; flags=[]
    for stem,truth in sorted(annot.items()):
        gt=np.asarray(truth,dtype=np.float64)
        p=np.loadtxt(labels/(stem+'.txt'),ndmin=2)
        assert p.shape[1]==6 and np.isfinite(p).all() and (p[:,0]%1==0).all() and ((p[:,0]>=0)&(p[:,0]<30)).all()
        assert ((p[:,1:]>=0)&(p[:,1:]<=1)).all()
        # YOLO exports are in [class, centre_x, centre_y, width, height, confidence].
        a=(p[:,1:3]-p[:,3:5]/2)*640
        b=(p[:,1:3]+p[:,3:5]/2)*640
        intersection=np.maximum(0,np.minimum(gt[:,None,3:5],b)-np.maximum(gt[:,None,1:3],a)).prod(axis=2)
        union=(gt[:,3:5]-gt[:,1:3]).prod(axis=1)[:,None]+(b-a).prod(axis=1)-intersection
        iou=intersection/(union+1e-7)
        ok=np.zeros((len(p),10),dtype=bool)
        for k,threshold in enumerate(np.linspace(.5,.95,10)):
            i,j=np.where((iou>=threshold)&(gt[:,0,None]==p[:,0]))
            if len(i):
                # As in the saved YOLOv5 validator, choose one match per prediction, then per target.
                order=iou[i,j].argsort()[::-1]
                order=order[np.unique(j[order],return_index=True)[1]]
                order=order[np.unique(i[order],return_index=True)[1]]
                ok[j[order],k]=True
        preds.append(p);targets.extend(gt[:,0]);flags.append(ok)
    pred=np.vstack(preds);targets=np.asarray(targets)
    order=np.argsort(-pred[:,5]);pred=pred[order];hit=np.vstack(flags)[order]
    grid=np.linspace(0,1,1000);levels=np.linspace(0,1,101)
    ids,counts=np.unique(targets.astype(int),return_counts=True)
    assert len(ids)==28 and sum(counts)==610
    P=np.zeros((len(ids),len(grid)));R=np.zeros_like(P);ap=np.zeros((len(ids),10))
    for i,c in enumerate(ids):
        sel=pred[:,0]==c
        if not sel.any():continue
        tp=hit[sel].cumsum(axis=0)
        rec=tp/counts[i];prec=tp/np.arange(1,len(tp)+1)[:,None]
        P[i]=np.interp(-grid,-pred[sel,5],prec[:,0],left=1)
        R[i]=np.interp(-grid,-pred[sel,5],rec[:,0],left=0)
        for k in range(10):
            xp=np.r_[0.,rec[:,k],1.]
            fp=np.maximum.accumulate(np.r_[1.,prec[:,k],0.][::-1])[::-1]
            ap[i,k]=np.trapezoid(np.interp(levels,xp,fp),levels)
    f=2*P*R/(P+R+1e-16)
    best=np.convolve(np.pad(f.mean(0),(50,50),mode='edge'),np.ones(101)/101,'valid').argmax()
    cols=['Class','Objects','Precision','Recall','F1','AP50','AP75','AP50-95']
    sample=[[classes[c],counts[i],P[i,best],R[i,best],f[i,best],ap[i,0],ap[i,5],ap[i].mean()] for i,c in enumerate(ids)]
    write(base/model/'Test/Rescored_classes.csv',[cols]+sample)
    return [model,51,610,len(pred),P[:,best].mean(),R[:,best].mean(),f[:,best].mean(),np.average(f[:,best],weights=counts),ap[:,0].mean(),ap[:,5].mean(),ap.mean(),grid[best]]
if __name__=='__main__':
    report=[['Model','Images','Objects','Predictions','Precision','Recall','Macro F1','Weighted F1','mAP50','mAP75','mAP50-95','Confidence']]
    for model in ('YOLOv5s','YOLOv5x'):
        values=score(model);report.append(values)
        print(model,[round(float(x),5) for x in values[4:]])
    write(base/'Test_replay.csv',report)

