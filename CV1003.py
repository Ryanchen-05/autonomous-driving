import cv2
def cv_show(name,img):
    height, width = img.shape[:2]
    max_width = 1200
    # 计算等比例的高度*
    ratio = max_width / width
    new_height = int(height * ratio)
    resized_img = cv2.resize(img, (max_width, new_height))
    cv2.imshow(name, resized_img)
    cv2.waitKey(0)
    cv2.destroyAllWindows()