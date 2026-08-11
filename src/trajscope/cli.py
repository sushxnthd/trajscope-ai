import argparse, json
from dataclasses import asdict
from .core import attribute, critical_path
from .io import load_trace

def main() -> None:
    p=argparse.ArgumentParser(description='Rank likely failure-causing events in an agent trace.')
    p.add_argument('trace')
    p.add_argument('--top', type=int, default=5)
    args=p.parse_args()
    events=load_trace(args.trace)
    print(json.dumps({'critical_path':critical_path(events),'attribution':[asdict(x) for x in attribute(events)[:args.top]]}, indent=2))
if __name__=='__main__': main()
