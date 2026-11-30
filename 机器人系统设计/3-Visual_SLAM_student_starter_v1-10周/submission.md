# 学生提交说明
姓名/学号：劳浩东
同组成员（若有）：无
Python/NumPy/OpenCV版本：Python 3.11.6
NumPy: 2.4.3
OpenCV: 5.0.0

## 1. 完成状态（PASS / 未完成 / 环境阻塞）
T1：PASS
T2：PASS
T3：PASS
T4：PASS
T5：PASS
T6：PASS
选做T7/T8：PASS

## 2. 运行证据
实际运行了哪些命令？哪些测试SKIP？附终端输出。
1.python -m unittest tests.test_core.TestT1 -v
python -m unittest tests.test_core.TestT2 -v
python -m unittest tests.test_core.TestT3 -v
python -m unittest tests.test_core.TestT4 -v
python -m unittest tests.test_opencv.TestT5 -v
python -m unittest tests.test_opencv.TestT6 -v
终端：test_bad_input (tests.test_core.TestT1.test_bad_input) ... ok
test_example (tests.test_core.TestT1.test_example) ... ok
test_zero_and_all (tests.test_core.TestT1.test_zero_and_all) ... ok

----------------------------------------------------------------------
Ran 3 tests in 0.000s

OK
test_rows_and_rotation (tests.test_core.TestT2.test_rows_and_rotation) ... ok
test_translation (tests.test_core.TestT2.test_translation) ... ok

----------------------------------------------------------------------
Ran 2 tests in 0.092s

OK
test_depth_and_center (tests.test_core.TestT3.test_depth_and_center) ... ok
test_invalid_depth (tests.test_core.TestT3.test_invalid_depth) ... ok
test_reading_example (tests.test_core.TestT3.test_reading_example) ... ok

----------------------------------------------------------------------
Ran 3 tests in 0.080s

OK
test_multi_point_rmse (tests.test_core.TestT4.test_multi_point_rmse) ... ok
test_one_point (tests.test_core.TestT4.test_one_point) ... ok
test_shape_error (tests.test_core.TestT4.test_shape_error) ... ok

----------------------------------------------------------------------
Ran 3 tests in 0.124s

OK
test_binary_hamming (tests.test_opencv.TestT5.test_binary_hamming) ... ok
test_sort_and_empty (tests.test_opencv.TestT5.test_sort_and_empty) ... ok

----------------------------------------------------------------------
Ran 2 tests in 0.003s

OK
test_known_synthetic_geometry (tests.test_opencv.TestT6.test_known_synthetic_geometry) ... ok

----------------------------------------------------------------------
Ran 1 test in 0.068s

OK
2.python -m unittest discover -s tests -v
终端：test_bad_input (test_core.TestT1.test_bad_input) ... ok
test_example (test_core.TestT1.test_example) ... ok
test_zero_and_all (test_core.TestT1.test_zero_and_all) ... ok
test_rows_and_rotation (test_core.TestT2.test_rows_and_rotation) ... ok
test_translation (test_core.TestT2.test_translation) ... ok
test_depth_and_center (test_core.TestT3.test_depth_and_center) ... ok
test_invalid_depth (test_core.TestT3.test_invalid_depth) ... ok
test_reading_example (test_core.TestT3.test_reading_example) ... ok
test_multi_point_rmse (test_core.TestT4.test_multi_point_rmse) ... ok
test_one_point (test_core.TestT4.test_one_point) ... ok
test_shape_error (test_core.TestT4.test_shape_error) ... ok
test_binary_hamming (test_opencv.TestT5.test_binary_hamming) ... ok
test_sort_and_empty (test_opencv.TestT5.test_sort_and_empty) ... ok
test_known_synthetic_geometry (test_opencv.TestT6.test_known_synthetic_geometry) ... ok

----------------------------------------------------------------------
Ran 14 tests in 0.118s

OK
3.数学与评分：python run_lab.py --stage core --out outputs
直接检查T6：python run_lab.py --stage pose --out outputs
匹配后几何：python run_lab.py --stage matching --out outputs
全部合成实验：python run_lab.py --stage all --out outputs

终端：core : completed; inspect reports and explain units
pose : completed; inspect reports and explain units
matching : completed; inspect reports and explain units

## 3. 用自己的话解释
1. 汉明距离2为什么不是2像素？
汉明距离用于比较两个二进制字符串中不同位的数量。例如101101和100001，对应位置有2位不同，所以汉明距离为2。
2. 本次t表示哪个方向的坐标变换，是否就是相机世界位置？
本次实验中，世界坐标转换为相机坐标的公式为：
[P_c=R_{cw}P_w+t_{cw}]
其中t_cw表示世界坐标系中的点经过旋转后转换到相机坐标系时所需的平移项。
不是
3. u从420变为370，哪个量减半？
根据针孔相机投影公式：[{u=f_x\frac{X}{Z}+c_x}]
归一化横向坐标 X/Z 减半了。
4. 一个点残差(-3,2)的平方和、残差长度各是什么，单位是什么？
平方和：(-3)^2+2^2=9+4=13  单位：像素平方
残差长度：根号平方和，约为3.606  单位：像素
5. 本任务pixel_rmse为什么除以N，而不是2N？
因为本任务计算的是每个二维点的欧氏距离均方根误差，而不是每个坐标分量的均方根误差。一个点包含u和v两个方向的误差。但这两个误差合起来表示一个点的整体误差。因此，计算时先将两个方向的误差平方相加，再除以点的总数N，最后开平方。
6. recoverPose的t长度接近1，为什么不能报告“前进1米”？
因为recoverPose从本质矩阵中恢复的平移向量主要表示方向，不能确定真实移动距离。
7. 候选A/B谁更符合这次多点观测？这能证明真实地图正确吗？
B更符合；不能。
## 4. 边界声明
本次数据属于：合成 
是否完成了完整ORB-SLAM：否
是否有独立真值、能否报告真实米制精度：
本次实验没有独立测量的真实场景位姿真值，因此不能报告真实环境中的米制定位精度。虽然合成数据包含已知的几何信息，但这不能代替真实场景中的独立测量结果。尤其是recoverPose恢复的平移存在尺度不确定性，无法仅凭其结果确定真实移动距离。

## 5. 反思
一个错误及修复过程：
在完成T2世界坐标到相机坐标的转换（旋转矩阵）时，
数学公式采用列向量表示：
[P_c=R_{cw}P_w+t_{cw}]
但是程序中三维点按照每行一个点的方式保存，所以实际计算时应使用：
P_c = P_w @ R_cw.T + t_cw
如果直接把矩阵乘法顺序照搬到代码中，就可能出现维度错误或计算结果不符合预期。

一个仍不能得出的结论：不能证明算法在真实环境中具有较高的SLAM定位精度。
