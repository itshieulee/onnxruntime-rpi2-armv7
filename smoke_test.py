"""Native ARMv7 import and bundled multiplication-model acceptance."""
import argparse
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import platform
import struct
import sys

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path);a=p.parse_args()
    if platform.machine()!='armv7l' or struct.calcsize('P')!=4 or sys.version_info[:2]!=(3,13):
        raise SystemExit('Run on native armv7l / 32-bit CPython 3.13')
    import numpy as np
    import onnxruntime as ort
    if ort.__version__!='1.28.0':raise SystemExit('Unexpected runtime version')
    from onnxruntime.datasets import get_example
    model=Path(get_example('mul_1.onnx'))
    opts=ort.SessionOptions();opts.intra_op_num_threads=opts.inter_op_num_threads=1
    session=ort.InferenceSession(str(model),opts,providers=['CPUExecutionProvider'])
    inputs=session.get_inputs()
    if len(inputs)!=1 or inputs[0].type!='tensor(float)':raise ValueError('Unexpected bundled model input')
    shape=[n if isinstance(n,int) and n>0 else 1 for n in inputs[0].shape]
    x=np.arange(1,1+int(np.prod(shape)),dtype=np.float32).reshape(shape)
    result=session.run(None,{inputs[0].name:x})
    np.testing.assert_allclose(result[0],x*x,rtol=1e-6,atol=1e-6)
    report=dict(passed=True,utc=datetime.now(timezone.utc).isoformat(),machine=platform.machine(),
        python=platform.python_version(),numpy=np.__version__,runtime=ort.__version__,
        providers=session.get_providers(),input_shape=shape,model_sha256=hashlib.sha256(model.read_bytes()).hexdigest(),
        scope='Native import and bundled Mul fixture only; not application accuracy, latency or energy validation')
    raw=json.dumps(report,indent=2);print(raw)
    if a.output:a.output.write_text(raw+'\n')

if __name__=='__main__':main()
