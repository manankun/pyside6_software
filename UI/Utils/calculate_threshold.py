import cv2
from PySide6.QtCore import QPointF


def calculate_rgb_mean(src_image, shape_type, points: list[QPointF] = None):
    # 读取图像
    image = src_image
    # 如果图像读取失败，返回 None
    if image is None:
        raise ValueError("图像无法读取，请检查路径是否正确。")

    # 如果没有提供point1和point2，计算整张图片的平均值
    if points is None:
        b_mean, g_mean, r_mean = cv2.mean(image)[:3]
        cropped_image = image
    else:
        array_points = [(round(point.x()), round(point.y())) for point in points]
        if shape_type == "rectangle":
            # 确定矩形区域
            x1, y1 = array_points[0]
            x2, y2 = array_points[1]
            x1, x2 = min(x1, x2), max(x1, x2)
            y1, y2 = min(y1, y2), max(y1, y2)
            # 提取矩形区域
            cropped_image = image[y1:y2, x1:x2]
            # 计算矩形区域的平均值
            r_mean, g_mean, b_mean = cv2.mean(cropped_image)[:3]
        else:
            print(f"Unsupported shapes: {shape_type}")
            b_mean, g_mean, r_mean = cv2.mean(image)[:3]
            cropped_image = image

    return r_mean, g_mean, b_mean, cropped_image


# # ------------测试------------ #
# image_path = r"C:\Users\29954\Desktop\images\1.jpg"  # 替换为你的图片路径
# src_image = cv2.imread(image_path)
# shape_points = [QPointF(137.41558441558442, 90.12987012987013), QPointF(204.6883116883117, 130.1298701298701)]
# # r_mean, g_mean, b_mean, cropped_image = calculate_rgb_mean(src_image, "rectangle", shape_points)
# r_mean, g_mean, b_mean, cropped_image = calculate_rgb_mean(src_image, "rectangle")
#
# print("RGB Mean:", r_mean, g_mean, b_mean)
