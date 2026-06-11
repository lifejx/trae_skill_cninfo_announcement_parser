# 巨潮资讯网公告类型解析器

基于 TRAE 平台的巨潮资讯网公告类型解析 Skill，支持根据公告编码和标题自动解析公告类型并返回标准分类结果。

## 功能特性

- ✅ 支持多编码输入（用 `||` 分隔）
- ✅ 优先选择位数最多的编码
- ✅ 标题关键词优先匹配
- ✅ 正确识别情绪倾向（positive/negative/neutral）
- ✅ 错误处理（缺少参数、格式错误）

## 编码体系

### 编码结构
`2位大类 + 2位中类 + 2位小类 + 可选2位子细类`

### 大类编码映射

| 编码 | 名称 |
|------|------|
| 01 | 业绩信息 |
| 02 | 分红送配 |
| 03 | 股份变动 |
| 04 | 融资公告 |
| 05 | 重大事项 |
| 06 | 关联交易 |
| 07 | 股权激励 |
| 08 | 回购公告 |
| 09 | 风险提示 |
| 10 | 其他公告 |

## 标题关键词规则

| 关键词 | 类型 |
|--------|------|
| 回购、股份回购 | 回购公告(08) |
| 募集资金、募投项目 | 融资公告(04) |
| 减持、减持计划 | 股份变动(03) |
| 重组、重大资产重组 | 重大事项(05) |
| 股权激励、限制性股票、股票期权 | 股权激励(07) |
| 业绩预告、业绩快报 | 业绩信息(01) |
| 分红、送股、转增 | 分红送配(02) |
| 风险提示、警示 | 风险提示(09) |

## 情绪判断规则

| 情绪 | 类型 |
|------|------|
| positive | 分红送配、股权激励、回购公告、业绩预增 |
| negative | 风险提示、减持公告、业绩预减 |
| neutral | 其他类型 |

## 使用方法

### 输入格式

```
编码：xxx||xxx（多个编码用||分隔）
标题：xxx公告标题
```

### 输出格式

```json
{
    "majorCategory": "大类名称",
    "majorCode": "大类编码",
    "subCategory": "中类名称",
    "subCode": "中类编码",
    "minorCategory": "小类名称",
    "minorCode": "小类编码",
    "description": "类型描述",
    "sentiment": "情绪倾向（positive/negative/neutral）",
    "confidence": "置信度（0-100）"
}
```

## 项目结构

```
trae_skill_cninfo_announcement_parser/
├── .trae/
│   └── skills/
│       └── announcement-type-parser/
│           ├── SKILL.md      # Skill 描述文件
│           └── parser.py     # 解析器实现
├── 01_巨潮公告编码自动匹配Skill/
│   ├── README.md
│   ├── st_risk_monitor.py
│   └── 使用示例.md
├── README.md                 # 项目主文档
├── 使用示例.md                # 使用示例
├── match_ann_code.py         # 匹配脚本
└── ann_code_map.json         # 编码映射配置
```

## 测试示例

### 示例1：业绩预告
**输入：**
```
编码：01010501||010112||010115||012399
标题：*ST东智2026年半年度业绩预告
```

**输出：**
```json
{"majorCategory":"业绩信息","majorCode":"01","subCategory":"","subCode":"01","minorCategory":"","minorCode":"05","description":"业绩预告公告","sentiment":"neutral","confidence":95}
```

### 示例2：回购公告
**输入：**
```
编码：080101||0802
标题：关于公司股份回购进展的公告
```

**输出：**
```json
{"majorCategory":"回购公告","majorCode":"08","subCategory":"","subCode":"01","minorCategory":"","minorCode":"01","description":"股份回购公告","sentiment":"positive","confidence":95}
```

### 示例3：风险提示
**输入：**
```
编码：090101||0902
标题：关于公司股票交易异常波动的风险提示
```

**输出：**
```json
{"majorCategory":"风险提示","majorCode":"09","subCategory":"","subCode":"01","minorCategory":"","minorCode":"01","description":"风险提示公告","sentiment":"negative","confidence":95}
```

## 技术栈

- Python 3.x
- TRAE Skill Framework

## 安装与运行

```bash
# 进入项目目录
cd c:\IO\skills\trae_skills

# 运行解析器
python .trae/skills/announcement-type-parser/parser.py "编码：xxx||xxx 标题：xxx公告标题"
```

## 许可证

MIT License