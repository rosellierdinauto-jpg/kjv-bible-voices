import numpy as np,sys
sys.path.insert(0,'/home/claude/kjv-bible-voices/tool/voice')
from kokoro_onnx import Kokoro
k=Kokoro('/home/claude/voice/kokoro-v1.0.onnx','/home/claude/voice/voices-v1.0.bin'); g=k.get_voice_style
import record as B
m=lambda a,b,w:g(a)*w+g(b)*(1-w)
V=[B.voice('narrator')[0][0],g('am_michael'),m('bm_george','bm_fable',.7),g('af_heart'),m('af_bella','af_nicole',.75),g('bf_emma')]
a=np.stack([v.reshape(510,256).astype('<f4') for v in V]); a.tofile('/home/claude/voice/phone/voices.bin'); print(a.shape)
