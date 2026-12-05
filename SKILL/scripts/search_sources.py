"""Portable stable retrieval across the bundled source corpus."""
import argparse,json,sys
sys.dont_write_bytecode=True
from portable_runtime import search

if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf8')
    parser=argparse.ArgumentParser();parser.add_argument('query')
    parser.add_argument('--limit',type=int,default=5);parser.add_argument('--group',choices=['YF','BJ'])
    args=parser.parse_args()
    for item in search(args.query,args.limit,args.group):
        print(json.dumps(item,ensure_ascii=False))
