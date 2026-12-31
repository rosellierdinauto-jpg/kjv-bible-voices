"""Kokoro-82M with its numbers kept in 8 bits. They are turned back when the model is opened, so it is as quick as the full one."""
import onnx,numpy as np,math
from onnx import numpy_helper as nh, helper as h, TensorProto as T
m=onnx.load('kokoro-v1.0.onnx'); g=m.graph; keep=[];new=[];nodes=[]
for t in g.initializer:
    n=math.prod(t.dims)
    if t.data_type!=T.FLOAT or n<4096 or len(t.dims)<2: keep.append(t); continue
    a=nh.to_array(t); ax=tuple(range(2,a.ndim)) if (a.ndim==3 and 'LSTM' in t.name) else tuple(range(1,a.ndim))
    s=np.maximum(np.abs(a).max(axis=ax,keepdims=True),1e-9)/127.
    q=np.clip(np.round(a/s),-127,127).astype(np.int8)
    new+=[nh.from_array(q,t.name+'__q'),nh.from_array(s.astype(np.float32),t.name+'__s')]
    nodes+=[h.make_node('Cast',[t.name+'__q'],[t.name+'__f'],to=T.FLOAT,name=t.name+'__c'),h.make_node('Mul',[t.name+'__f',t.name+'__s'],[t.name],name=t.name+'__m')]
del g.initializer[:]; g.initializer.extend(keep+new); old=list(g.node); del g.node[:]; g.node.extend(nodes+old)
# how long each sound lasts, for the mouth
r=[n for n in old if n.op_type=='Round'][0]; c=[n for n in old if r.output[0] in n.input]; print(r.name,r.output,[(x.op_type,x.output) for x in c])
g.output.append(h.make_tensor_value_info(c[0].output[0] if c[0].op_type=='Clip' else r.output[0],T.FLOAT,None))
onnx.save(m,'phone/model.onnx')
