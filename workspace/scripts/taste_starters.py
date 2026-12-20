"""Curated examples on a single fictional chart question. No participant or observed result."""

from taste_profile import DIMENSIONS, LABELS
from taste_workflow import TasteError, ident, text

QUESTION = "读折线图时，模型为什么会把两条曲线认反？"
SEEDS = [
    (
        "trace",
        "证据侦探",
        "先排除另一种解释",
        "追踪每一步需要的证据",
        [2, 1, 0, 0, 2],
        [
            (
                "先问可区分的两种解释，指出什么观察会改变判断。",
                "它读错了线条高度，还是把图例绑定到了另一条曲线？如果把标签直接写在线尾，错误还会保留吗？",
            ),
            (
                "用最小干预拆分模块，保证每次只改变一个变量。",
                "复制同一张图。A 保留图例，B 在线尾直接标注系列名。曲线、数字、问题和字号全部不变。",
            ),
            (
                "预先约定可推翻解释的对照，并保留所有负结果。",
                "按同一图表成对统计答对→答错、答错→答对和两类不变。若直标与无关文字增补带来的变化相同，就不能归因于图例绑定。",
            ),
            (
                "标题点出需要辨别的机制，明确区分假设与观察。",
                "标题草案《折线图误读源于高度估计还是图例绑定？》\\n首句草案：同一个错误答案可能对应两种完全不同的阅读失败。",
            ),
            (
                "对照图锁定坐标和数据，只突出被干预的变量。",
                "图 1　两幅图使用同一对曲线。左图读图例，右图在线尾读标签。观察同一问题需要经过哪一步。",
            ),
            (
                "优先提出能改变结论的一项竞争解释。",
                "直标也缩短了文字到曲线的距离。若加入等距离的错位标签，是否还能观察到相同变化？",
            ),
            (
                "交接时说明复核对象、责任和暂停条件。",
                "制图人交付成对样图与变更清单。复核者叠图检查数据线和图轴。发现除标签外的差异就退回制图。",
            ),
        ],
    ),
    (
        "story",
        "叙事建筑师",
        "让一个例子贯穿全文",
        "用读者的疑问组织作品",
        [3, 2, 1, 0, 1],
        [
            (
                "先展示一个能让读者立即感到矛盾的案例，再概括问题。",
                "两条曲线交叉以后，上面的线还是系列 A 吗？从这一问出发，追踪读者和模型分别在哪一步失去系列身份。",
            ),
            (
                "用一条完整的输入到输出链解释方法，每步都回答前一步的问题。",
                "先圈出目标年份，再沿线回溯到图例，最后读值。每一步保留一个中间答案，让同一案例串起整条阅读路径。",
            ),
            (
                "主案例之后给出代表性检验，配一个不符合预期的反例。",
                "引入不交叉、交叉一次、交叉多次三组图。展示各组完整统计，同时留出一例交叉后依然正确的样图。",
            ),
            (
                "开头从具体场景进入，段尾留下下一段要回答的问题。",
                "标题草案《两条曲线相交以后，模型还能认出哪条是 A 吗？》\\n开头草案：先遮住图例，沿着曲线走到最后一年。现在，哪条线属于 A？",
            ),
            (
                "用连续小图让读者沿同一案例走完推理过程。",
                "图 1　从目标年份出发，沿蓝线穿过交点，最后核对系列身份。两幅图依次标出目标和交点。",
            ),
            (
                "从第一次阅读的断点提问，并指出具体补充位置。",
                "图 1 的第二步从年份直接跳到了答案。请在交点旁补一幅放大图，说明如何延续系列身份。",
            ),
            (
                "每次交付提供可独立理解的最小作品，再用一个问题收集反馈。",
                "交给合作者一张无正文预览图。请他只看图回答“哪里最容易跟丢 A？” 把第一处误读标回原图。",
            ),
        ],
    ),
    (
        "atlas",
        "结构制图师",
        "把判断变成可比较的结构",
        "用坐标、图例与矩阵组织差异",
        [1, 0, 2, 0, 3],
        [
            (
                "将宽泛问题拆成可交叉比较的条件，标清比较单位。",
                "曲线是否交叉、编码是否冗余，分别如何影响系列识别？比较单位是一幅图和一个固定的系列问题。",
            ),
            (
                "用结构矩阵说明方法覆盖的输入条件与缺口。",
                "建立 2 × 2 版本。行区分交叉和不交叉，列区分仅用颜色和颜色加线型。每组固定轴刻度。",
            ),
            (
                "比较前统一分母、指标与不确定性表达，空白单元明确原因。",
                "每格报告有效题数、总题数和配对误差。图像无效与没有作答分别计数，禁止把缺失格记成零。",
            ),
            (
                "按比较轴安排段落，每段只交代一项差异。",
                "标题草案《线型提示如何影响交叉曲线的系列识别？》\\n段落安排：先解释交叉条件，再比较线型提示，最后讨论两个条件可能的交互。",
            ),
            (
                "用一致的空间位置、线型和标签降低跨图比较成本。",
                "图 1　A 用实线加圆点，B 用虚线加方块。两幅图使用相同刻度，右图加上线型和标记，在灰度下仍可区分。",
            ),
            (
                "逐格检查论证结构，找到缺失的必要比较。",
                "矩阵中尚缺不交叉且带线型提示的一格。没有这一格，如何判断改善来自交叉场景特有的帮助？",
            ),
            (
                "共享结构化清单，注明版本、负责人和完成标准。",
                "交接表　条件编号 / 图像版本 / 生成者 / 复核者 / 通过依据。四格齐全且轴标签一致后才交付图版。",
            ),
        ],
    ),
]
STAGES = ("idea", "method", "protocol", "writing", "figure", "review", "report")


def catalog():
    return {
        "question": QUESTION,
        "profiles": [
            {
                "id": k,
                "name": n,
                "title": t,
                "description": desc,
                "look": look,
                "items": [
                    {
                        "dimension": DIMENSIONS[i],
                        "stage": STAGES[i],
                        "rule": r,
                        "output": o.replace("\\n", "\n"),
                    }
                    for i, (r, o) in enumerate(items)
                ],
            }
            for k, n, t, desc, look, items in SEEDS
        ],
    }


def prepare(data, existing):
    """Return validated drafts before the caller commits any events."""
    project = data.get("project_id")
    if project != "*":
        project = ident(project)
    rows = data.get("items")
    if not isinstance(rows, list) or not 1 <= len(rows) <= len(DIMENSIONS):
        raise TasteError(400, "请至少选中一个维度")
    profiles = {p["id"]: p for p in catalog()["profiles"]}
    result = {}
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("template"), str):
            raise TasteError(400, "请核对示例")
        src = profiles.get(row["template"])
        dim = row.get("dimension")
        stage = row.get("stage")
        if (
            not src
            or dim not in DIMENSIONS
            or dim in result
            or not isinstance(stage, str)
            or stage not in LABELS
        ):
            raise TasteError(400, "请核对维度、环节和来源")
        rule = text(row.get("rule"), "采用的判断", 400)
        if any(
            r["project_id"] == project and stage in r["stages"] and r["rule"] == rule
            for r in existing
        ):
            raise TasteError(409, dim + " 已有同一规则，请取消该项或调整")
        result[dim] = {
            "project_id": project,
            "stages": [stage],
            "dimension": dim,
            "direction": "keep",
            "rule": rule,
            "source": None,
            "sources": [],
            "pattern": None,
            "removed": False,
            "starter": src["name"],
        }
    return list(result.values())
