# 01_dem_to_png.py
# 作用：
# 读取台湾 DEM GeoTIFF
# 生成 Minecraft 用的高程图 taiwan_height.png 和陆地掩码 taiwan_mask.png

from pathlib import Path
import numpy as np
import rasterio
from PIL import Image, ImageFilter

# ========== 基础配置 ==========

DEM_PATH = Path("taiwan_dem.tif")

OUT_DIR = Path("output")
OUT_DIR.mkdir(exist_ok=True)

OUT_HEIGHT = OUT_DIR / "taiwan_height.png"
OUT_MASK = OUT_DIR / "taiwan_mask.png"

# 地图宽度，第一次建议 300，确认成功后可以改成 500、600、800
# 基岩版执行大量命令容易卡，所以先别太大
TARGET_WIDTH = 400

# 台湾最高峰玉山约 3952m，这里用 4000m 做归一化上限
MAX_ELEVATION = 4000.0

# 高度增强系数
# 小于 1：低海拔和丘陵更明显
# 0.70~0.85 都可以
HEIGHT_GAMMA = 0.75

# 陆地判断阈值
# 海拔高于这个值就认为是陆地
# 如果海岸缺失，把它改小，比如 0.2
# 如果海洋混进来了，把它改大，比如 2.0
LAND_THRESHOLD = 1.0

# 是否对 mask 做去噪
CLEAN_MASK = True


def main():
    if not DEM_PATH.exists():
        raise FileNotFoundError(
            f"找不到 {DEM_PATH}。请把下载好的台湾 DEM 文件改名为 taiwan_dem.tif，并放到当前目录。"
        )

    with rasterio.open(DEM_PATH) as src:
        dem = src.read(1).astype(np.float32)
        nodata = src.nodata

        print("DEM 信息：")
        print("宽度:", src.width)
        print("高度:", src.height)
        print("坐标系:", src.crs)
        print("范围:", src.bounds)
        print("nodata:", nodata)

    # 处理 nodata
    if nodata is not None:
        dem[dem == nodata] = np.nan

    # nodata 变成 0
    dem = np.nan_to_num(dem, nan=0.0)

    # 负海拔按 0 处理
    dem[dem < 0] = 0

    print()
    print("处理后最低海拔:", float(np.min(dem)))
    print("处理后最高海拔:", float(np.max(dem)))

    # 用海拔判断陆地，不再用 ~np.isnan(dem)
    mask = dem > LAND_THRESHOLD

    # 高程归一化
    dem_clipped = np.clip(dem, 0, MAX_ELEVATION)
    norm = dem_clipped / MAX_ELEVATION

    # 增强低中海拔细节
    norm = norm ** HEIGHT_GAMMA

    height_gray = (norm * 255).astype(np.uint8)
    mask_gray = (mask.astype(np.uint8) * 255)

    # 缩放到 Minecraft 适合的大小
    h, w = height_gray.shape
    target_w = TARGET_WIDTH
    target_h = int(h * target_w / w)

    height_img = Image.fromarray(height_gray, mode="L")
    mask_img = Image.fromarray(mask_gray, mode="L")

    # 高程图平滑缩放
    height_img = height_img.resize(
        (target_w, target_h),
        Image.Resampling.LANCZOS
    )

    # mask 保持黑白边界
    mask_img = mask_img.resize(
        (target_w, target_h),
        Image.Resampling.NEAREST
    )

    # 轻微去噪，去掉海上的碎点
    if CLEAN_MASK:
        mask_img = mask_img.filter(ImageFilter.MedianFilter(size=3))

    height_img.save(OUT_HEIGHT)
    mask_img.save(OUT_MASK)

    mask_arr = np.array(mask_img)
    white_ratio = np.mean(mask_arr > 128)

    print()
    print("已生成:", OUT_HEIGHT)
    print("已生成:", OUT_MASK)
    print("输出尺寸:", target_w, "x", target_h)
    print("陆地白色比例:", round(float(white_ratio) * 100, 2), "%")

    if white_ratio > 90:
        print("警告：mask 几乎全白，LAND_THRESHOLD 可能太低。")
    elif white_ratio < 1:
        print("警告：mask 几乎全黑，LAND_THRESHOLD 可能太高。")
    else:
        print("mask 看起来正常。")

    print()
    print("下一步运行：python 02_png_to_bedrock_pack.py")


if __name__ == "__main__":
    main()