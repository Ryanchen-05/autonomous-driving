import cv2
import numpy as np
import CV1003 as CV
img=cv2.imread('road map1.png')
if img is None:
   print('error !')
else:
    print('photos reading completed !')
height, width ,channels=img.shape
print(f'图片信息：\n像素长度:{height}，宽度:{width}，像素通道数:{channels}')
print('-'*30)
CV.cv_show('road map1',img)
img1=cv2.imwrite('road map1c.png',img)
if img1 is None:
   print('error !')
else:
    print('photos saving completed !')