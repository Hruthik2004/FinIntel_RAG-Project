#!/usr/bin/env python3
import argparse,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"backend"))
from app import db
from app.seed import seed
parser=argparse.ArgumentParser()
parser.add_argument("--count",type=int,default=240)
args=parser.parse_args()
db.init()
print(seed(args.count))
