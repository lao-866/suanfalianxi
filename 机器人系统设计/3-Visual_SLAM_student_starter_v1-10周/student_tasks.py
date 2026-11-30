
import numpy as np

from provided_validation import (
    points,
    matrix,
    translation,
    intrinsics,
    bits,
    matching_inputs,
    pose_inputs
)


def hamming_bits(a, b):
    """T1: 计算两个等长二进制字符串的不同位数"""
    bits(a, b)

    count = 0
    for bit_a, bit_b in zip(a, b):
        if bit_a != bit_b:
            count += 1

    return count


def world_to_camera(P_w, R_cw, t_cw):
    """T2: 世界坐标系转换到相机坐标系"""
    P_w = points(P_w, 3)
    R_cw = matrix(R_cw, (3, 3), 'R_cw')
    t_cw = translation(t_cw)

    # 行向量存储，因此旋转矩阵需要转置
    P_c = P_w @ R_cw.T + t_cw

    return P_c


def project_pinhole(P_c, K):
    """T3: 针孔相机投影"""
    P_c = points(P_c, 3)
    K = intrinsics(K)

    if np.any(P_c[:, 2] <= 0):
        raise ValueError('All depths must be positive')

    x = P_c[:, 0] / P_c[:, 2]
    y = P_c[:, 1] / P_c[:, 2]

    u = K[0, 0] * x + K[0, 2]
    v = K[1, 1] * y + K[1, 2]

    pixels = np.column_stack((u, v))

    return pixels


def reprojection_scores(observed, predicted):
    """T4: 计算重投影误差"""
    observed = points(observed, 2)
    predicted = points(predicted, 2)

    if observed.shape != predicted.shape:
        raise ValueError('Pixel arrays must have equal shapes')

    # 观测值减去预测值
    residuals = observed - predicted

    # 每个点的二维误差平方和
    per_point_squared = np.sum(residuals ** 2, axis=1)

    # 总平方误差
    sse = float(np.sum(per_point_squared))

    # 每个点的均方根误差
    pixel_rmse = float(np.sqrt(sse / len(observed)))

    return {
        'residuals': residuals,
        'per_point_squared': per_point_squared,
        'sse': sse,
        'pixel_rmse': pixel_rmse
    }


def match_orb_descriptors(des1, des2):
    """T5: ORB特征描述子匹配"""
    checked = matching_inputs(des1, des2)

    if checked is None:
        return []

    des1, des2 = checked

    import cv2

    # 使用汉明距离，开启交叉验证
    matcher = cv2.BFMatcher(
        cv2.NORM_HAMMING,
        crossCheck=True
    )

    # 进行特征匹配
    matches = matcher.match(des1, des2)

    # 按照距离从小到大排序
    matches = sorted(matches, key=lambda m: m.distance)

    return matches


def recover_one_pose(E, pts1, pts2, K, mask=None):
    """T6: 根据本质矩阵恢复相机位姿"""
    E, pts1, pts2, K, mask = pose_inputs(
        E, pts1, pts2, K, mask
    )

    import cv2

    # 复制mask，避免修改原始输入
    input_mask = None if mask is None else mask.copy()

    # 恢复相机旋转和平移
    valid_count, R21, t21, valid_mask = cv2.recoverPose(
        E,
        pts1,
        pts2,
        K,
        mask=input_mask
    )

    return valid_count, R21, t21, valid_mask


def camera_center_in_first(R21, t21):
    """T7: 求相机2中心在相机1坐标系中的坐标"""
    R21 = matrix(R21, (3, 3), 'R21')
    t21 = translation(t21)

    # 相机2中心在自身坐标系中为原点
    C2 = -R21.T @ t21

    return C2


def scale_invariance_pixels(P_w, R_cw, t_cw, K, scale):
    """T8: 验证场景和变换平移同比例缩放时投影不变"""

    if not np.isscalar(scale) or not np.isfinite(scale) or scale <= 0:
        raise ValueError('scale must be positive')

    P_w = points(P_w, 3)
    R_cw = matrix(R_cw, (3, 3), 'R_cw')
    t_cw = translation(t_cw)
    K = intrinsics(K)

    # 原始场景投影
    P_c = world_to_camera(P_w, R_cw, t_cw)
    original_pixels = project_pinhole(P_c, K)

    # 同时缩放世界点和平移
    P_w_scaled = P_w * scale
    t_cw_scaled = t_cw * scale

    # 缩放后的场景投影
    P_c_scaled = world_to_camera(
        P_w_scaled,
        R_cw,
        t_cw_scaled
    )

    scaled_pixels = project_pinhole(P_c_scaled, K)

    return original_pixels, scaled_pixels
