# import cv2
# import numpy as np
#
#
# def calculate_rgb_mean(image_path):
#     # 读取图像
#     image = cv2.imread(image_path)
#
#     if image is None:
#         raise ValueError("无法读取图片，请检查路径是否正确。")
#
#     # 计算平均 RGB 值
#     mean_values = cv2.mean(image)[:3]
#     mean_values = [round(v) for v in mean_values]  # 四舍五入为整数
#
#     return mean_values
#
#
# if __name__ == "__main__":
#     image_path = r"C:\Users\29954\Desktop\images\1.jpg"
#     mean_rgb = calculate_rgb_mean(image_path)
#     print(f"图片的平均RGB值: R={mean_rgb[2]}, G={mean_rgb[1]}, B={mean_rgb[0]}")
