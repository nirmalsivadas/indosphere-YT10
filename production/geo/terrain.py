# Arab-Indian Wars film terrain workflow, with a new regional extent
from pathlib import Path as P
from osgeo import gdal
import numpy as np,os
os.chdir(P(__file__).resolve().parent)
gdal.UseExceptions()
ds=gdal.Warp('', 'source/SR_LR.tif',format='MEM',outputBounds=(59,-32,145,54),dstSRS='EPSG:4326',width=4300,height=4300,resampleAlg='cubic')
h=ds.GetRasterBand(1).ReadAsArray().astype('f')
low=sum(np.roll(h,i,axis=ax) for i in (-3,-2,-1,1,2,3) for ax in (0,1))/12
tone=np.clip((h-192)*.78+(h-low)*1.5,-118,50)
data=gdal.GetDriverByName('GTiff').Create('relief.tif',4300,4300,3,gdal.GDT_Byte,options=['COMPRESS=DEFLATE','TILED=YES','PREDICTOR=2'])
data.SetProjection(ds.GetProjection());data.SetGeoTransform(ds.GetGeoTransform())
for i,(v,t) in enumerate([(227,.85),(208,.95),(162,.94)]):
 data.GetRasterBand(i+1).WriteArray(np.clip(v+tone*t,0,255).astype('uint8'))
data=None