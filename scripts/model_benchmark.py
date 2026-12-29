"""Offline comparative supervised models on independently generated, labeled synthetic cases.
Labels are simulated; not trained or evaluated on actual fraud. No model deployed."""
import json
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import average_precision_score,roc_auc_score,precision_recall_fscore_support
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
rng=np.random.default_rng(19873)
n=12000
y=rng.binomial(1,.06,n)
x=np.column_stack([rng.lognormal(6+y*1.3,.9),rng.poisson(1+y*2),rng.binomial(1,.04+y*.32),rng.normal(0,1,n)+y*.7])
xtr,xte,ytr,yte=train_test_split(x,y,test_size=.25,random_state=19873,stratify=y)
results=[]
for name,model in [("logistic_regression",make_pipeline(StandardScaler(),LogisticRegression(class_weight="balanced",random_state=19873))),("random_forest",RandomForestClassifier(n_estimators=100,class_weight="balanced",random_state=19873,n_jobs=2))]:
    model.fit(xtr,ytr); p=model.predict_proba(xte)[:,1]; pred=p>=.5
    precision,recall,f1,_=precision_recall_fscore_support(yte,pred,average="binary",zero_division=0)
    results.append({"model":name,"roc_auc":roc_auc_score(yte,p),"average_precision":average_precision_score(yte,p),"precision_at_0.5":precision,"recall_at_0.5":recall,"f1_at_0.5":f1})
print(json.dumps({"data":"synthetic independently generated labels and features","train":len(ytr),"test":len(yte),"positive_test":int(yte.sum()),"results":results,"warning":"Toy separability experiment, not actual fraud performance or deployed model."},indent=2))
