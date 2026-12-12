from PIL import Image, ImageDraw, ImageFilter
from pathlib import Path
import numpy as np
p=Path(__file__).parent
src=Image.open(p/'concepts/01-hero.png').convert('RGB')
W,H=src.size
# Coordinates manually traced against the generated concept. Crops are illustrative, not product photography.
def cut(name,points):
 pts=[(round(x*W/1648),round(y*H/928)) for x,y in points];mask=Image.new('L',src.size);ImageDraw.Draw(mask).polygon(pts,fill=255);mask=mask.filter(ImageFilter.GaussianBlur(.55));out=src.copy().convert('RGBA');out.putalpha(mask);bbox=mask.getbbox();out=out.crop(bbox);out.save(p/'assets'/f'{name}.webp',quality=94,method=6);print(name,out.size)
cut('handoff',[(250,0),(530,0),(625,50),(700,83),(753,127),(798,159),(828,163),(847,156),(870,159),(894,166),(923,160),(948,170),(978,180),(1007,207),(1035,241),(1057,267),(1069,280),(1094,272),(1130,274),(1166,294),(1197,310),(1233,330),(1264,349),(1286,365),(1337,385),(1379,404),(1390,425),(1355,471),(1312,499),(1238,480),(1193,463),(1149,447),(1102,433),(1065,422),(1028,414),(995,410),(957,397),(919,382),(887,374),(850,354),(809,321),(778,295),(740,279),(703,247),(658,213),(614,182),(564,153),(520,125),(458,103),(400,86),(357,61),(319,33)])
cut('cup',[(0,683),(54,675),(111,658),(166,656),(218,663),(257,675),(283,691),(316,681),(351,646),(384,623),(424,616),(466,619),(513,633),(549,656),(571,687),(581,724),(573,770),(550,811),(527,848),(490,876),(452,890),(409,888),(370,874),(342,853),(320,826),(292,811),(268,830),(234,848),(200,871),(164,898),(123,928),(0,928)])
cut('plate',[(1005,928),(1011,861),(1030,807),(1060,753),(1104,705),(1164,672),(1215,650),(1272,636),(1304,614),(1341,592),(1371,588),(1402,594),(1444,614),(1474,645),(1492,682),(1501,704),(1547,710),(1604,732),(1648,757),(1648,928)])
cut('pastry',[(1061,928),(1059,891),(1074,850),(1098,810),(1127,776),(1154,745),(1189,713),(1225,695),(1263,682),(1303,688),(1330,707),(1341,731),(1335,755),(1326,773),(1337,780),(1364,770),(1396,776),(1421,795),(1437,821),(1434,850),(1418,881),(1391,908),(1370,928)])
# Cream paper: sampled from a region away from generated text? generate a fine paper texture instead.
rng=np.random.default_rng(19);n=rng.normal(0,1.9,(512,512,1));base=np.array([249,232,199])[None,None,:];arr=np.uint8(np.clip(base+n,0,255));Image.fromarray(arr).save(p/'assets/paper.webp',quality=75)
