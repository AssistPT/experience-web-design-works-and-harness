from PIL import Image
import numpy as np
for world in ('substrata','afterlight'):
 a=np.asarray(Image.open('evidence/'+world+'-00.png').convert('RGB')).astype(int)
 b=np.asarray(Image.open('evidence/'+world+'-reverse.png').convert('RGB')).astype(int)
 d=np.abs(a-b)
 print(world,a.shape,'pixels',np.any(d,axis=-1).sum(),'mae',d.mean(),'max',d.max())
