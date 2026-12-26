# 激光扫描线填充 V3

A single-file, offline demo of parallel scanline hatch fill for laser and CNC toolpaths. It uses Clipper for contour offset, an analytic scanline algorithm for fill, and exports millimeter DXF with built-in tests.

用于演示激光与 CNC 的轮廓偏置、扫描线填充和 DXF 导出。打开 [在线演示](https://xqj0423.github.io/laser-scanline-fill/) 即可试用。

![带孔矩形，实线为原轮廓，蓝色虚线为内缩后的轮廓，编号彩线为按加工顺序生成的填充线段](docs/screenshot.png)

## Try it · Verify a DXF

Open `index.html` offline. Click **计算填充** with the defaults, then **导出 DXF**. Expect two closed contours and six hatch lines in millimeters. The separate offset example below uses different settings.

```bash
python -m pip install playwright==1.66.1 ezdxf==1.4.5
python -m playwright install chromium
python tests/browser.py
```

脚本在两种视口下断网运行内置测试，再用 ezdxf 独立读取浏览器下载文件。默认样例与下方八线段样例的参数不同。此检查不涉及设备控制或实机加工。

## 原理

- **平行扫描线**：将轮廓投影到扫描方向和法向坐标，按线距及起点偏移生成扫描行。每行求交并排序，两两配对，仅填充位于材料内的线段。相邻有效行采用蛇形方向。
- **半开区间与奇偶配对**：非平行边只在法向区间「含低端、舍高端」内参与求交。扫描线穿过普通顶点时交点计一次。切触局部极值时交点计零次或两次，奇偶性保持不变。与扫描线平行的边跳过，边界行由两侧非平行边确定。
- **轮廓偏置**：按环的嵌套深度归一化绕向，外框逆时针、孔洞顺时针。Clipper 只计算切缝补偿的几何偏置。正偏置扩大外框并缩小孔洞，负偏置缩小外框并扩大孔洞。偏置后检查绕向和拓扑，填充使用偏置后的轮廓。角连接采用 Miter。
- **DXF 导出**：AutoCAD 2000 ASCII（`AC1015`），坐标和插入单位均为毫米。`CONTOUR` 保存闭合多段线，`HATCH` 保存按加工顺序排列的 `LINE` 实体。

## 版本对比

三版使用相同的 100 × 100 mm 矩形、0.001 mm 线距，生成 100,000 段。表中为无头 Edge 的算法耗时，V3 压测使用零偏置。

| 版本 | 几何分工 | 10 万段算法耗时 |
| --- | --- | ---: |
| V1 | 解析扫描线求交、奇偶配对 | 约 52 ms |
| V2 | Clipper 逐行裁剪开放扫描线 | 743–783 ms，约为 V1 的 14 倍 |
| V3 | Clipper 轮廓偏置，V1 解析法填充 | 约 50–55 ms |

在这组实测中，通用布尔裁剪不适合逐扫描行执行。V3 将它用于轮廓偏置，取消逐行裁剪。

## 测试结果

| 用例 | 实测结果 |
| --- | --- |
| V1 回归与 V3 新增用例 | **18/18 通过**，Node.js 和无头 Edge 各运行一遍 |
| 带孔矩形，零偏置 | 4 行、6 段、36 mm |
| 普通矩形内缩 1 mm | 10 × 8 mm → 8 × 6 mm，面积 80 → 48 mm² |
| 带孔矩形内缩 0.5 mm | 孔面积 8 → 15 mm²，材料面积 72 → 48 mm² |
| 带孔矩形外扩 0.5 mm | 孔面积 8 → 3 mm²，材料面积 72 → 96 mm² |
| 下载的 DXF 独立回读 | ezdxf 1.4.3 读取 2 个闭合轮廓和 8 条直线，共 10 个实体。最大坐标差 0 mm，审计 0 错误、0 修复 |

## 已知局限

- 圆使用 128 边多边形近似。
- 非零偏置采用 10⁻⁶ mm 的整数网格。
- 真实 CAD 导入和激光实机加工未测。
- 路径长度只累计填充段，不含空走。

## 怎么跑

双击 `index.html` 即可离线打开，也可以使用 [在线演示](https://xqj0423.github.io/laser-scanline-fill/)。选择预置轮廓或手绘轮廓，设置参数并点击「计算填充」。页面可逐段播放、运行内置测试和导出 DXF。

项目代码采用 MIT 许可，内嵌的 clipper2-ts 继续适用其 Boost Software License 1.0，许可文本随 HTML 提供。
