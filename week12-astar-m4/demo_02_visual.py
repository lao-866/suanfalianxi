import heapq
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch


# ==========================================
# 1. 定义实验地图
# ==========================================
# 0 = 普通道路，代价1
# 1 = 墙壁，不可通行
# 2 = 泥地，代价3
# 3 = 沼泽，代价5

GRID = np.array([
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
    [1, 0, 0, 3, 3, 3, 3, 3, 0, 0, 1],
    [1, 0, 0, 2, 2, 2, 2, 2, 0, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
])

START = (3, 1)
GOAL = (3, 9)

WEIGHTS = [0.0, 1.0, 5.0]

MOVE_COST = {
    0: 1.0,
    2: 3.0,
    3: 5.0
}

# 四方向移动
DIRECTIONS = [
    (-1, 0),
    (1, 0),
    (0, -1),
    (0, 1)
]

# 动画播放速度，单位为秒
DELAY = 0.15


# ==========================================
# 2. 曼哈顿距离
# ==========================================

def manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


# ==========================================
# 3. A* 路径规划
# ==========================================

def astar(grid, start, goal, weight):

    rows, cols = grid.shape

    # 优先队列：(f, g, 坐标)
    pq = [
        (weight * manhattan(start, goal), 0.0, start)
    ]

    came_from = {start: None}
    cost_so_far = {start: 0.0}

    closed = set()
    visited_order = []

    while pq:

        _, cur_g, cur = heapq.heappop(pq)

        # 防止重复扩展
        if cur in closed:
            continue

        closed.add(cur)
        visited_order.append(cur)

        # 到达目标
        if cur == goal:

            # 回溯最终路径
            path = []
            node = goal

            while node is not None:
                path.append(node)
                node = came_from[node]

            path.reverse()

            return {
                "found": True,
                "path": path,
                "visited": visited_order,
                "cost": cur_g,
                "steps": len(path) - 1,
                "expanded": len(visited_order)
            }

        # 遍历四方向邻居
        for dr, dc in DIRECTIONS:

            nr = cur[0] + dr
            nc = cur[1] + dc

            # 检查地图边界
            if not (0 <= nr < rows and 0 <= nc < cols):
                continue

            # 墙壁不可通行
            if grid[nr, nc] == 1:
                continue

            nxt = (nr, nc)

            # 计算实际累计代价 g
            new_g = cur_g + MOVE_COST[grid[nr, nc]]

            # 松弛操作
            if nxt not in cost_so_far or new_g < cost_so_far[nxt]:

                cost_so_far[nxt] = new_g
                came_from[nxt] = cur

                # 计算启发式代价 h
                h = manhattan(nxt, goal)

                # A* 综合评分
                f = new_g + weight * h

                heapq.heappush(
                    pq,
                    (f, new_g, nxt)
                )

    return {
        "found": False,
        "path": [],
        "visited": visited_order,
        "cost": float("inf"),
        "steps": 0,
        "expanded": len(visited_order)
    }


# ==========================================
# 4. 定义可视化颜色
# ==========================================

COLORS = [
    "#FFFFFF",   # 0 普通道路：白色
    "#333333",   # 1 墙壁：黑色
    "#D2B48C",   # 2 泥地：浅棕色
    "#8B4513",   # 3 沼泽：深棕色
    "#87CEEB",   # 4 已访问节点：浅蓝色
    "#FFD700",   # 5 最终路径：黄色
    "#32CD32",   # 6 起点：绿色
    "#FF4444",   # 7 终点：红色
    "#FF8C00"    # 8 当前节点：橙色
]

cmap = ListedColormap(COLORS)

norm = BoundaryNorm(
    np.arange(-0.5, 9.5, 1),
    cmap.N
)


# ==========================================
# 5. 初始化地图画面
# ==========================================

def init_map(ax, grid, title):

    display = grid.copy()

    display[START] = 6
    display[GOAL] = 7

    im = ax.imshow(
        display,
        cmap=cmap,
        norm=norm
    )

    rows, cols = grid.shape

    ax.set_xticks(np.arange(cols))
    ax.set_yticks(np.arange(rows))

    # 绘制网格线
    ax.set_xticks(
        np.arange(-0.5, cols, 1),
        minor=True
    )

    ax.set_yticks(
        np.arange(-0.5, rows, 1),
        minor=True
    )

    ax.grid(
        which="minor",
        color="gray",
        linewidth=0.6
    )

    ax.tick_params(
        which="minor",
        bottom=False,
        left=False
    )

    ax.set_title(title)

    ax.set_xlabel("Column")
    ax.set_ylabel("Row")

    return im


# ==========================================
# 6. 动态渲染
# ==========================================

def animate_search(results):

    fig, axes = plt.subplots(
        1, 3,
        figsize=(17, 6)
    )

    titles = [
        "Dijkstra (w=0.0)",
        "Standard A* (w=1.0)",
        "Weighted A* (w=5.0)"
    ]

    images = []

    for ax, title in zip(axes, titles):

        im = init_map(ax, GRID, title)

        images.append(im)

    # 图例
    legend_items = [
        Patch(facecolor=COLORS[0], edgecolor="gray",
              label="Normal: 1"),
        Patch(facecolor=COLORS[1], label="Wall"),
        Patch(facecolor=COLORS[2], label="Mud: 3"),
        Patch(facecolor=COLORS[3], label="Swamp: 5"),
        Patch(facecolor=COLORS[4], label="Visited"),
        Patch(facecolor=COLORS[5], label="Final Path"),
        Patch(facecolor=COLORS[6], label="Start"),
        Patch(facecolor=COLORS[7], label="Goal"),
        Patch(facecolor=COLORS[8], label="Current")
    ]

    fig.legend(
        handles=legend_items,
        loc="lower center",
        ncol=5
    )

    fig.suptitle(
        "A* Heuristic Weight Comparison",
        fontsize=18
    )

    plt.tight_layout(
        rect=[0, 0.15, 1, 0.92]
    )

    # 找到最长的搜索过程
    max_frames = max(
        len(result["visited"])
        for result in results
    )

    # 动态播放探索过程
    for frame in range(max_frames):

        for i, result in enumerate(results):

            display = GRID.copy()

            visited = result["visited"]
            path = result["path"]

            # 显示已经扩展的节点
            for node in visited[:frame + 1]:
                display[node] = 4

            # 当前正在扩展的节点
            if frame < len(visited):
                display[visited[frame]] = 8

            # 搜索完成后显示最终路径
            if frame >= len(visited) - 1:

                for node in path:
                    display[node] = 5

                axes[i].set_title(
                    f"{titles[i]}\n"
                    f"Cost: {result['cost']:.1f} | "
                    f"Steps: {result['steps']} | "
                    f"Expanded: {result['expanded']}"
                )

            else:

                axes[i].set_title(
                    f"{titles[i]}\n"
                    f"Searching... "
                    f"Expanded: {frame + 1}"
                )

            # 起点和终点始终保持原颜色
            display[START] = 6
            display[GOAL] = 7

            images[i].set_data(display)

        # 刷新画面
        fig.canvas.draw_idle()

        plt.pause(DELAY)

    plt.show()


# ==========================================
# 7. 主程序
# ==========================================

def main():

    results = []

    print("=" * 65)
    print("A* Heuristic Weight Comparison")
    print("=" * 65)

    print(
        f"{'Weight':<12}"
        f"{'Cost':<12}"
        f"{'Steps':<12}"
        f"{'Expanded':<12}"
    )

    print("-" * 65)

    for weight in WEIGHTS:

        result = astar(
            GRID,
            START,
            GOAL,
            weight
        )

        results.append(result)

        print(
            f"{weight:<12.1f}"
            f"{result['cost']:<12.1f}"
            f"{result['steps']:<12}"
            f"{result['expanded']:<12}"
        )

    # 比较标准 A* 和加权 A*
    standard = results[1]
    weighted = results[2]

    print("-" * 65)

    if weighted["cost"] > standard["cost"]:

        print("Successfully reproduced a suboptimal path!")

        print(
            f"Standard A* cost: {standard['cost']}"
        )

        print(
            f"Weighted A* cost: {weighted['cost']}"
        )

        increase = (
            (weighted["cost"] - standard["cost"])
            / standard["cost"] * 100
        )

        print(f"Cost increase: {increase:.1f}%")

    # 播放动态搜索动画
    animate_search(results)


if __name__ == "__main__":
    main()