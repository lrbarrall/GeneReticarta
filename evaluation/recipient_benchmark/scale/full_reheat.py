"""Build the private-input ReHeaT scale ladder and record peak builder RSS."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import statistics
import subprocess
import sys
import time

from build import BUILDER, REPO


def run(root, source, repeats):
    root.mkdir(parents=True, exist_ok=False)
    cases = []
    for cap in (50, 100, 250, 500):
        name = f"reheat-full-{cap}"
        measurements = []
        for repeat in range(repeats):
            output = root / (name if not repeat else f"{name}-repeat-{repeat}")
            probe = ("import resource, subprocess, sys; result=subprocess.run(sys.argv[1:]); "
                     "print('peak_rss='+str(resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss),file=sys.stderr); "
                     "raise SystemExit(result.returncode)")
            command = [sys.executable,"-c",probe,sys.executable,"-c",
                "from pathlib import Path; import runpy,sys; "
                "script,cap,*args=sys.argv[1:]; sys.path.insert(0,str(Path(script).parent)); "
                "main=runpy.run_path(script)['main']; main.__globals__['DISPLAY_CAP']=int(cap); "
                "sys.argv=[script,*args]; main()",
                str(BUILDER),str(cap),"--results",str(source),"--out",str(output),
                "--study",name,"--min-jaccard","0.10"]
            start=time.perf_counter()
            result=subprocess.run(command,cwd=REPO,env=dict(os.environ,PYTHONHASHSEED="0"),text=True,capture_output=True)
            if result.returncode:
                raise RuntimeError(result.stderr or result.stdout)
            lines=result.stderr
            peak=int(re.search(r"peak_rss=(\d+)",lines)[1])*(1 if sys.platform=="darwin" else 1024)
            measurements.append(dict(build_s=time.perf_counter()-start,peak_rss_bytes=peak))
            if repeat:shutil.rmtree(output)
        view=json.loads((root/name/"map_data.json").read_text())["views"]["context"]
        cases.append(dict(case=name,cap=cap,pathways=len(view["nodes"]),links=len(view["edges"]),
                          bytes=(root/name/"index.html").stat().st_size,measurements=measurements,
                          build_median_s=statistics.median(m["build_s"] for m in measurements),
                          peak_rss_median_bytes=statistics.median(m["peak_rss_bytes"] for m in measurements)))
        record=dict(platform=platform.platform(),machine=platform.machine(),python=platform.python_version(),
                    input_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),cutoff=0.10,cases=cases)
        (root/"build.json").write_text(json.dumps(record,indent=2)+"\n")
        print(name,cases[-1]["pathways"],cases[-1]["links"],flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("output",type=Path)
    parser.add_argument("full_reheat_tsv",type=Path)
    parser.add_argument("--repeats",type=int,default=3)
    args=parser.parse_args()
    run(args.output.resolve(),args.full_reheat_tsv.resolve(),args.repeats)
