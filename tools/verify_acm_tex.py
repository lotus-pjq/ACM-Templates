#!/usr/bin/env python3
"""对生成的单文件板子做不依赖 TeX 发行版的结构检查。"""

import re
import sys
from pathlib import Path


path = Path(sys.argv[1] if len(sys.argv) > 1 else "acm_template.tex")
text = path.read_text(encoding="utf-8")
compact_text = re.sub(r"\s+", "", text)

joined_command = re.search(r"\\[A-Za-z]+[\u4e00-\u9fff]", text)
if joined_command:
    line = text.count("\n", 0, joined_command.start()) + 1
    raise SystemExit(f"第 {line} 行的 LaTeX 命令紧接中文，请用花括号或空格分隔并检查数学文本")

if any(cmd in text for cmd in (r"\toprule", r"\midrule", r"\bottomrule")):
    if not re.search(r"\\usepackage(?:\[[^]]*\])?\{[^}]*\bbooktabs\b[^}]*\}", text):
        raise SystemExit("表格使用了 booktabs 命令，但导言区未加载 booktabs")


def has_marker(marker):
    # 接口签名允许在逗号/运算符边界换行；LaTeX 结构标记仍精确检查。
    plain = text.replace(r"\subsection{【知识】", r"\subsection{")
    plain = plain.replace(r"\subsection{【模板】", r"\subsection{")
    compact_plain = re.sub(r"\s+", "", plain)
    return marker in text or marker in plain or ("\\" not in marker
                              and re.sub(r"\s+", "", marker) in compact_plain)

document_class = re.search(r"\\documentclass\[([^]]*)\]\{ctexart\}", text)
if not document_class:
    raise SystemExit("未找到 ctexart 文档类设置")
zihao = re.search(r"(?:^|,)\s*zihao\s*=\s*([^,]+)", document_class.group(1))
if zihao and zihao.group(1).strip() not in {"5", "-4", "false"}:
    raise SystemExit(f"当前 ctexart 不支持类选项 zihao={zihao.group(1).strip()}")

cover_contract = {
    "标题": r"\title{2026ICPC沈阳区域赛}",
    "作者": r"\author{Lotus}",
    "封面无页眉页脚": r"\thispagestyle{empty}",
    "封面图片": r"\includegraphics[height=0.4\textheight,keepaspectratio]{tx1.jpg}",
}
for label, marker in cover_contract.items():
    if marker not in text:
        raise SystemExit(f"封面缺少{label}设置")
if r"\section*{使用说明}" in text:
    raise SystemExit("仍保留了使用说明")
cover_pos = text.find("2026ICPC沈阳区域赛", text.find(r"\begin{document}"))
break_pos = text.find(r"\clearpage", cover_pos)
toc_pos = text.find(r"\tableofcontents")
if not (0 <= cover_pos < break_pos < toc_pos):
    raise SystemExit("封面与目录之间没有强制分页，目录不能保证从第 2 页开始")
cover_path = path.parent / "tx1.jpg"
if not cover_path.is_file():
    raise SystemExit(f"缺少封面图片：{cover_path}")

euclid_contract = {
    "扩欧推导专题": r"\subsection{扩展欧几里得：公式与常用短接口}",
    "扩欧直接递归": "int g=exgcd(b,a%b,y,x);",
    "扩欧128位特解": "bool getsol(int a,int b,int c,lll &x,lll &y)",
    "扩欧直接返回逆元": "int invmod(int a,int m)",
    "取整公式专题": r"\subsection{取整函数赛时速查：公式、负数与代码语义}",
    "整除分块变形": r"\subsubsection*{整除分块变形 Trick：先把式子改成常商}",
    "类欧推导专题": r"\subsection{类欧几里得：从建模到接口选择}",
    "有符号上取整接口": "cdiv",
    "非负模接口": "norm",
    "区间倍数接口": "cntmul",
    "双商分块接口": "qsum2",
    "等差分母接口": "qaff",
    "有界方程接口": "cntsol",
    "线性同余接口": "cong",
    "非负闭区间接口": "fsum0",
    "有符号闭区间接口": "lll fsum(",
    "任意区间接口": "fsumlr",
    "递减式接口": "fsumdec",
    "二维数点接口": "cntpt",
    "模等差和接口": "summod",
    "模区间计数接口": "cntmod",
    "类欧三元组接口": "node euclid(int n,int a,int b,int c)",
    "三元组区间接口": "euclidlr",
}
for label, marker in euclid_contract.items():
    if not has_marker(marker):
        raise SystemExit(f"欧几里得专题缺少{label}")

for obsolete in ("struct DioSolution", "solve_diophantine(", "exgcd_nonnegative("):
    if obsolete in text:
        raise SystemExit(f"扩欧仍含旧封装：{obsolete}")

discrete_segment_tree_contract = {
    "离散化线段树专题": r"\subsection{离散化线段树：从巨大坐标到真实区间}",
    "P4433 模板": r"\subsection{离散化线段树（P4433 ALADIN）}",
    "半开端点": r"\{L_i,R_i+1:\text{所有修改与询问}\}",
    "用户整数码风": "#define int long long",
    "用户线段树宏": "#define ls x<<1",
    "真实区间求值": "void apply(int x,int l,int r,int a,int b,int st)",
    "函数覆盖接口": "void change(int x,int l,int r,int ql,int qr,int a,int b,int L)",
    "原坐标查询接口": "int query(int x,int l,int r,int ql,int qr)",
    "完整调用": "signed main()",
    "模型总表": r"\subsection{离散化 + 线段树 / 树状数组：模型与 Trick}",
    "真实区间加": "离散化 + 线段树：真实区间加与区间和",
    "候选点最大值": "离散化 + 线段树：候选点区间加与全局最大值",
    "区间染色": "solve",
    "坐标点权": "离散化 + 树状数组：点权与坐标区间和",
    "稀疏双 BIT": "query",
    "值域第 k 小": "int kth(int k)",
    "动态值域知识点": "动态值域统计：叶子存频率，不是数组下标",
    "线段树值域统计": "离散化 + 线段树：动态值域统计",
    "严格前驱": "bool pre(int x,int &y)",
    "严格后继": "bool nxt(int x,int &y)",
    "逆序对": "revpair",
}
for label, marker in discrete_segment_tree_contract.items():
    if not has_marker(marker):
        raise SystemExit(f"离散化线段树专题缺少{label}")

sweep_line_contract = {
    "扫描线专题": r"\subsection{扫描线专题：事件、覆盖与离线询问}",
    "事件顺序说明": r"\subsubsection*{同坐标事件的顺序由边界语义决定}",
    "一维区间扫描": "scan",
    "矩形面积周长并": "rectunion",
    "至少 K 次覆盖": "rectcov",
    "横竖线段交点": "crosscnt",
    "离线二维数点": "count2d",
}
for label, marker in sweep_line_contract.items():
    if not has_marker(marker):
        raise SystemExit(f"扫描线专题缺少{label}")

combinatorial_identity_contract = {
    "组合恒等式总表": r"\subsection{组合恒等式赛时速查表}",
    "Vandermonde 恒等式": r"\boxed{\sum_k\binom rk\binom s{n-k}=\binom{r+s}n}",
    "有限差分恒等式": r"\Delta^nP(0)",
    "有界插板容斥": r"\lfloor n/(u+1)\rfloor",
    "Catalan 与 Ballot": r"\subsubsection*{Catalan、反射原理、Ballot 与 Narayana}",
    "Stirling 与 Bell": r"\subsubsection*{Stirling 数、Bell 数、满射与错排}",
    "单位根筛": r"\subsubsection*{同余类求和：单位根筛}",
    "Burnside 与环形染色": r"\subsubsection*{Burnside、Pólya 与环形染色}",
    "模数组合数边界": r"Kummer 定理",
    "斯特林四种符号": r"\subsection{斯特林数：第一类、第二类与整行整列求法}",
    "第一类整列 EGF": r"\left(\log\frac1{1-x}\right)^k",
    "第二类整列 OGF": r"\prod_{j=1}^k(1-jx)",
    "斯特林 DP 接口": "s1col_dp",
    "斯特林快速行接口": "s2row",
    "斯特林快速列接口": "s1col",
}
for label, marker in combinatorial_identity_contract.items():
    if not has_marker(marker):
        raise SystemExit(f"组合恒等式专题缺少{label}")

stern_brocot_contract = {
    "SB 理论专题": r"\subsection{Stern--Brocot（SB）树：实数的有理逼近}",
    "精确有理数上下界": "sb_bounds",
    "矩形限制最近值": "sb_box",
    "分母限制最近值": "sb_den",
    "平方根上下界": "sb_sqrt",
    "浮点便捷接口": "sb_real",
    "P1298 调用例": r"\subsection{SB 使用例：P1298 最接近的分数}",
    "P5172 调用例": r"\subsection{SB 使用例：P5172 锁定根式下取整}",
}
for label, marker in stern_brocot_contract.items():
    if not has_marker(marker):
        raise SystemExit(f"Stern--Brocot 专题缺少{label}")

checks = {
    "document": (text.count(r"\begin{document}"), text.count(r"\end{document}")),
    "code": (text.count(r"\begin{ACMCode}"), text.count(r"\end{ACMCode}")),
    "theory": (text.count(r"\begin{TheoryBlock}"), text.count(r"\end{TheoryBlock}")),
    "details": (text.count(r"\begin{AlgorithmDetails}"), text.count(r"\end{AlgorithmDetails}")),
    "explanation": (text.count(r"\begin{ACMCode}"), text.count(r"\TemplateInfo{")),
}
for name, pair in checks.items():
    if pair[0] != pair[1]:
        raise SystemExit(f"{name} 数量不匹配：{pair}")
if len(re.findall(r"^\\section\{", text, re.M)) != 14:
    raise SystemExit("一级模块数量不是 14（含末尾Python速查）")
if checks["theory"][0] < 12:
    raise SystemExit("理论讲解模块数量少于 12")
if checks["details"][0] != checks["code"][0]:
    raise SystemExit("仍有代码块缺少公式/原理和调用说明")
subsections = re.findall(r"^\\subsection\{([^\n]*)\}$", text, re.M)
template_sections = [s for s in subsections if s.startswith("【模板】")]
knowledge_sections = [s for s in subsections if s.startswith("【知识】")]
unknown_sections = [s for s in subsections
                    if not s.startswith("【模板】") and not s.startswith("【知识】")]
if len(template_sections) != checks["code"][0]:
    raise SystemExit(f"模板目录数与代码块不一致：{len(template_sections)} != {checks['code'][0]}")
if len(knowledge_sections) < 40:
    raise SystemExit("知识目录数量异常偏少")
if unknown_sections:
    raise SystemExit(f"存在未分类二级目录：{unknown_sections[:3]}")
if "（补充模板）" in "".join(subsections):
    raise SystemExit("目录中仍残留旧的补充模板标签")
if re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", text):
    raise SystemExit("文件中存在非法控制字符")
if re.search(r"\ba\s*=\s*,", text):
    raise SystemExit("仍存在未填写的非法 C++ 占位表达式")


def find_text_mode_subscript_or_power(source: str) -> tuple[int, str] | None:
    """寻找代码环境之外、未进入数学模式却直接出现的 _ 或 ^。"""
    in_code = False
    in_math = False
    for line_no, line in enumerate(source.splitlines(), 1):
        if r"\begin{ACMCode}" in line or r"\begin{Verbatim}" in line:
            in_code = True
            continue
        if r"\end{ACMCode}" in line or r"\end{Verbatim}" in line:
            in_code = False
            continue
        if in_code:
            continue
        # hyperref 的 URL 参数允许原始下划线；仍检查其后显示文字。
        line = re.sub(r"\\(?:href|url)\{[^{}]*\}", "", line)
        line = line.replace(r"\begin{FitDisplay}", r"\[").replace(r"\end{FitDisplay}", r"\]")
        index = 0
        while index < len(line):
            if line.startswith(r"\[", index) or line.startswith(r"\(", index):
                in_math = True
                index += 2
                continue
            if line.startswith(r"\]", index) or line.startswith(r"\)", index):
                in_math = False
                index += 2
                continue
            char = line[index]
            escaped = index > 0 and line[index - 1] == "\\"
            if char == "%" and not escaped:
                break
            if char == "$" and not escaped:
                in_math = not in_math
            elif char in "_^" and not escaped and not in_math:
                return line_no, char
            index += 1
    return None


assert find_text_mode_subscript_or_power(r"\href{https://a/b_c}{链接}") is None
assert find_text_mode_subscript_or_power(r"\href{https://a/b_c}{bad_name}") == (1, "_")
bad_math_marker = find_text_mode_subscript_or_power(text)
if bad_math_marker:
    raise SystemExit(
        f"第 {bad_math_marker[0]} 行在文本模式直接使用了 {bad_math_marker[1]}，"
        "请转义或放入数学环境"
    )

for marker in (
    "单调栈：子数组最小值贡献", "整数三分：单谷函数最小值位置",
    "组合路径：少量障碍点", "模行列式：高斯消元", "矩阵树：无向图生成树计数",
    "Bash 博弈：判胜与胜着", "Fibonacci Nim：判胜与胜着", "LCS：滚动数组",
    "斜率优化：单调斜率与任意查询", "离散李超树：任意斜率与任意查询",
    "根号分块：区间加与阈值计数", "几何赛时模型与接口边界补遗",
    "int kth(lll k)",
):
    if not has_marker(marker):
        raise SystemExit(f"旧纸稿补遗缺少：{marker}")

# 页脚基线位于正文底部以下 footskip 处；若 bottom 不大于 footskip，页码会落到纸张外。
for marker in (
    "决策分治优化：先检查依赖，再证明单调",
    "决策分治：恰好 k 个非空段", "决策分治：每段长度在 A 到 B",
    "决策分治例题：P4767 邮局", "决策分治例题：CF321E 两两分组代价",
    "决策分治：带合法列区间的行最大值", "决策分治：非负矩阵固定周长最大和",
    "Knuth 优化：非负石子合并", "斜率 DP：非负序列的平方段和",
    "斜率 DP：任意高度的二次转移", "斜率优化 DP：从展开式到调用顺序",
    "solve(t,n,t-1,n-1)", "lll run(vector<int> h,int c)",
):
    if not has_marker(marker):
        raise SystemExit(f"DP 优化补充缺少：{marker}")

geometry = re.search(r"\\usepackage\[([^]]+)\]\{geometry\}", text, re.S)
if not geometry:
    raise SystemExit("未找到 geometry 页面设置")
options = geometry.group(1)


def geometry_mm(name: str, default_mm: float) -> float:
    match = re.search(rf"(?:^|,)\s*{name}\s*=\s*([0-9.]+)mm\b", options)
    return float(match.group(1)) if match else default_mm


bottom_mm = geometry_mm("bottom", 10.0)
# LaTeX 标准类默认 \footskip=30pt，约为 10.54mm。
footskip_mm = geometry_mm("footskip", 30 * 25.4 / 72.27)
if bottom_mm - footskip_mm < 3.0:
    raise SystemExit(
        f"页脚安全区不足：bottom={bottom_mm:.2f}mm, "
        f"footskip={footskip_mm:.2f}mm"
    )

for marker in (
    r"\section{高等数学与概率论}",
    "高数速查：导数、极限、泰勒与最值", "高数速查：积分、求和估计与数值稳定",
    "面积与体积积分：区域、坐标系和上下限",
    "极坐标：角度决定射线，半径决定在线段的哪一段",
    "平面面积：直角坐标、参数曲线和极坐标",
    "体积三种基本切法：截面、圆盘/圆环、柱壳",
    "柱坐标、球坐标和一般三维换元", "常见立体结论表：同时记住积分来源",
    "常见离散分布：先分清随机变量数的是什么", "连续分布、随机变量变换与顺序统计量",
    "连续求根：异号区间二分", "自适应 Simpson：分配误差预算",
    "概率 DP：不同成功率的独立试验", "期望 DP：DAG 带自环的均值与二阶矩",
    "吸收马尔可夫链：均值与二阶矩", "集齐物品：非均匀概率集合 DP",
    "单模式串首次出现：KMP border 期望", "二项分布：对数计算单点概率",
): 
    if not has_marker(marker):
        raise SystemExit(f"高数概率补充缺少：{marker}")

for marker in (
    "模 p 群与循环群同构：先分清集合和运算",
    "阶的公式、原根存在性与判定推导", "循环群子群、固定阶元素与幂映射计数",
    "同构建模：离散对数、模 k 次根与乘法卷积", "单位根、二次剩余与 NTT 的群论解释",
    "合数模数的边界：CRT、Carmichael 与有限域区别",
    "int ord(int a,int p)", "bool isroot(int g,int p)",
    "int cntroot(int k,int a,int p)", "int unity(int n,int p,int g)",
    "int min_rt(int p)",
):
    if not has_marker(marker):
        raise SystemExit(f"模乘法群补充缺少：{marker}")

for marker in (
    "STL 赛时速查：容器选择与复杂度",
    "STL 算法：排序、二分、选择与序列变换",
    "关联容器、堆与比较器的常见坑", "字符串、哈希与 bitset 用法",
    r"STL nth\_element：第 k 小", "STL 二分：下标、严格前驱与严格后继",
    "STL multiset：只删除一个等值元素", "STL multiset：严格前驱与严格后继",
    r"STL priority\_queue：自定义最小堆", "STL 有序序列：多重集合交集",
    "STL string：按单个字符切分", r"STL unordered\_map：pair 哈希",
    "STL bitset：01 背包可达性", "void eraseone(multiset<int> &s,int x)",
):
    if not has_marker(marker):
        raise SystemExit(f"STL 补充缺少：{marker}")

for name in ("FWT：XOR 独立变换", "FWT：AND 独立变换", "FWT：OR 独立变换",
             "FWT：三种位运算卷积入口", "FWT：位运算卷积、公式与赛时套用"):
    if name not in text:
        raise SystemExit("缺少FWT内容："+name)

for name in (
    "Tarjan 扎口袋：SCC、桥、割点与双连通",
    "void get_scc(int n)", "void build_dag()",
    "void get_edcc(int n)", "void build_tree(int m)",
    "void get_vdcc(int n)", "vector<vector<int>> build_tree(int n)",
    "id==pe", "low[v]>dfn[u]", "low[v]>=dfn[u]",
):
    if not has_marker(name):
        raise SystemExit("缺少Tarjan专题内容："+name)

for name in (
    "差分约束：建边公式、可行性与最值",
    "bool bf_min(int s=-1)", "bool bf_max(int s=-1)",
    "bool spfa_min(int s=-1,bool slf=true,bool lll=false)",
    "bool spfa_max(int s=-1,bool slf=true,bool lll=false)",
    "差分约束 D5：P5960 可行解调用示范",
    "差分约束 D6：前缀和等式与最小总和",
    "sum+=(__int128)nd-d[v]",
):
    if not has_marker(name):
        raise SystemExit("缺少差分约束内容："+name)

for i in range(1,18):
    if text.count(r"\label{geo:G"+f"{i:02d}"+"}") != 1:
        raise SystemExit(f"几何手敲接口G{i:02d}缺失或编号重复")

for name in (
    "Prüfer：标号树、度数、叶子与森林计数",
    "Burnside 与 Pólya：从轨道到固定点数",
    "Pólya 模板题一至四", "Pólya 模板题五至九",
    "Pólya 模板题十至十三", "Pólya 赛时套用",
    "vector<int> encode(", "vector<pair<int,int>> decode(",
    "int degcnt(", "int leafcnt(", "int necklace(",
    "int bracelet(", "int quota(", "int burnred(",
    "int primitive(", "int proper(", "int sparse(",
    "int graphs(", "int evenfix(", "int neck_lift(", "int colorflip(",
):
    if not has_marker(name):
        raise SystemExit("缺少 Prüfer/Pólya 内容："+name)
for i in range(1,21):
    if text.count(r"\subsection{【模板】高精度 H"+str(i)+"：") != 1:
        raise SystemExit(f"高精度接口H{i}缺失或重复")
for name in (
    "高精度整数：表示、进借位与长除法", "高精度手敲：依赖表、复杂度与边界",
    "高精度常见套用：精确计数、负数除法与模幂",
    "string tran(int x)", "pair<string,int> divmod(string a,int b)",
    "pair<string,string> divmod(string a,string b)",
    "int powmod(string a,string b,int p)",
    "pair<string,string> sdiv(string a,string b)", "string comb(int n,int k)",
):
    if not has_marker(name):
        raise SystemExit("缺少高精度内容："+name)

for name in (
    "线性筛非积性函数：最大质因数指数",
    "欧拉线性筛：最大质因数指数（非积性）",
    "int32_t f[N],cnt[N]", "if(p>n/i) break;",
    "f[x]=max(f[i],cnt[x]);", r"f(36)=2\ne f(4)f(9)=4",
    "最大指数函数的莫比乌斯变换：等指数支撑与幂枚举",
    "最大指数莫比乌斯变换：g 与前缀和（幂枚举）",
    "最大指数 gcd 求和：g 前缀整除分块",
    "void init_mu(int n)", "void init_g(int n)",
    "g[x]-=mu[d];", "s[i]=s[i-1]+g[i];", "if(x>n/d) break;",
    r"g(6)=-1\ne g(2)g(3)",
):
    if not has_marker(name):
        raise SystemExit("缺少非积性线性筛内容："+name)

for name in ("公共点向量", "线段包含与相交", "有界半平面交短版", "圆与多边形交面积"):
    if name not in text:
        raise SystemExit("几何手敲缺少模型："+name)

for name in (
    "分数几何：独立完整板、数值范围与调用",
    r"计算几何分数型（\_\_int128完整板）",
    "int fcmp(u128 a,u128 b,u128 c,u128 d)",
    "struct F", "optional<F> closest2(vector<point> a)",
    "vector<point> halfplanes(const vector<line> &a,F M)",
    "int circle_circle_count(circle a,circle b)",
):
    if not has_marker(name):
        raise SystemExit("分数几何完整板缺少内容："+name)

for i in range(1,18):
    if text.count(r"\subsection{【模板】Python PY"+f"{i:02d}"+"：") != 1:
        raise SystemExit(f"Python接口PY{i:02d}缺失或重复")
for name in (
    r"\section{Python 火车头与语法速查}",
    "Python 先看这里：大整数除法与济南 E",
    "Python 从 C++ 迁移：语法与运算速查",
    "Python 整除与小数输出：公式先于接口",
    "Python 容器、版本与赛时易错点",
    'sys.set_int_max_str_digits(0)', 'def cut(a,b,k):',
    'def fix(a,b,k):', 'def digit(a,b,k):',
):
    if not has_marker(name):
        raise SystemExit("缺少Python附录内容："+name)

print(
    f"ok: 14 modules, {checks['theory'][0]} theory guides, "
    f"{checks['details'][0]} detailed algorithms, "
    f"{checks['code'][0]} code blocks, "
    f"{checks['explanation'][1]} explanations, {len(text.splitlines())} lines"
)
