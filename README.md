# ACM / ICPC 算法模板

**[按算法名查源码](INDEX.md)** · [204 页主册](pdf/acm_template.pdf) · [29 页赛时核心板](pdf/acm_template_core.pdf)

一套以 C++ 为主、附 Python 速查的中文竞赛手册。主册把使用条件、公式、代码和易错点放在一起，精简版适合赛前回顾和快速定位接口。

## 选哪一份

| 内容 | PDF | 可编辑源文件 |
| --- | --- | --- |
| 主册 · 14 章，385 个代码块 | [204 页](pdf/acm_template.pdf) | [acm_template.tex](acm_template.tex) |
| 赛时核心板 · 调试、数据结构、图与树、字符串、数论、DP 与几何 | [29 页](pdf/acm_template_core.pdf) | [acm_template_core.tex](acm_template_core.tex) |
| Tarjan 专题 · 集中复习搜索树与连通性 | [19 页](pdf/tarjan_template.pdf) | [tarjan_template.tex](tarjan_template.tex) |
| 英文题面速查 · 竞赛术语与易误读表达 | [28 页](pdf/contest_statement_dictionary.pdf) | [contest_statement_dictionary.tex](contest_statement_dictionary.tex) |

## 从题目找到代码

| 题目线索 | 源码入口 |
| --- | --- |
| 容量限制下的最大流 | [Dinic](acm_template.tex#L4339) |
| 非负边权单源最短路 | [堆优化 Dijkstra](acm_template.tex#L5600) |
| 字符串模式匹配 | [KMP](acm_template.tex#L6804) |
| 按位运算后统计贡献 | [FWT 使用条件](acm_template.tex#L14265) · [XOR](acm_template.tex#L14625) · [AND](acm_template.tex#L14652) · [OR](acm_template.tex#L14672) |
| 区间询问可以离线 | [普通莫队](acm_template.tex#L17446) · [带修莫队](acm_template.tex#L17500) · [树上莫队](acm_template.tex#L17584) |

完整[索引](INDEX.md)按主册章节排列，也可以直接按 Ctrl+F 搜索。复制模板前请检查下标起点、整数宽度、全局数组和多测清空约定。部分片段依赖章首的公共定义。

## 本地编译

使用带中文支持的 TeX Live 和 XeLaTeX。在仓库根目录执行以下命令，生成文件放入 `build/`。主册需要保留同目录中的封面图 `tx1.jpg`。

```sh
mkdir build
xelatex -no-shell-escape -halt-on-error -output-directory=build acm_template.tex
xelatex -no-shell-escape -halt-on-error -output-directory=build acm_template.tex
xelatex -no-shell-escape -halt-on-error -output-directory=build acm_template.tex
```

多轮编译用于生成目录并更新交叉引用。其他册子替换文件名即可。不同字体与 TeX 版本可能引起分页变化。

## 结构检查

```sh
python tools/verify_acm_tex.py
```

该脚本检查主册结构、关键接口、知识讲解与代码块的对应关系。当前主册有 165 处理论导读和 385 个代码块。结构检查不覆盖每道题的正确性与复杂度，使用前仍应结合题目约束做样例和边界测试。

手册在相关章节保留参考资料链接。现场使用前请遵守对应比赛的资料规则。
