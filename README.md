# CampusSec Lab：校园二手交易平台渗透测试项目

## 项目定位

这是一个专为网络安全实习作品集准备的本地 Web 渗透测试项目。你将扮演授权安全测试人员，对一个模拟校园二手交易平台执行测试，发现并验证 3 类常见 Web 漏洞，随后观察修复方式并通过自动化测试完成复测。

> 授权范围：仅测试本项目在本机 `http://127.0.0.1:5000` 运行的应用。不要将文档中的请求或载荷用于没有明确书面授权的系统。

## 项目亮点（可写入简历）

**项目名称：** CampusSec Lab 本地 Web 渗透测试与修复验证  
**技术栈：** Python、Flask、SQLite、HTML/CSS、`unittest`  
**项目描述：** 搭建模拟校园交易业务的本地靶场，对 SQL 注入、反射型 XSS、IDOR 越权进行黑盒验证和代码层定位；完成参数化查询、输出编码、对象级授权修复对照，并编写自动化复测用例验证风险闭环。  
**产出结果：** 3 项漏洞验证记录、3 项修复方案、安全模式对照演示、4 项自动化回归测试、项目操作说明文书。

## 目录结构

```text
CyberSec_Internship_Pentest_Lab/
|-- app.py                         # Flask 应用及脆弱/安全功能逻辑
|-- requirements.txt               # 依赖
|-- run_lab.bat                    # Windows 一键启动
|-- templates/                     # 页面模板
|-- static/style.css               # 页面样式
|-- data/                          # 运行后生成 SQLite 数据库
|-- tests/test_security_lab.py     # 自动化复测
|-- docs/
|   |-- CampusSec_Lab_项目说明与复现手册.docx
|   `-- generate_report.py         # DOCX 生成脚本
```

## 快速启动

1. 双击 `run_lab.bat`，脚本会创建 `.venv` 并安装依赖。
2. 浏览器访问 `http://127.0.0.1:5000`。
3. 实验过程中需要恢复状态时，点击首页的“重置演示数据”。

也可以在 PowerShell 中手动运行：

```powershell
cd D:\CyberSec_Internship_Pentest_Lab
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

## 漏洞复现清单

| 漏洞 | 演示入口 | 本地实验输入/操作 | 脆弱模式结果 | 安全模式结果 |
|---|---|---|---|---|
| SQL 注入 | `/lab/sqli/search` | 输入 `' OR 1=1 -- ` | 返回全部 3 件商品 | 0 条匹配记录 |
| 反射型 XSS | `/lab/xss/feedback` | 输入 `<script>document.body.dataset.xss='triggered'</script>` | 页面执行脚本 | 标签仅作为文本显示 |
| IDOR 越权 | `/lab/idor/order/1002` | 用 `alice / alice123` 登录并访问 Bob 订单 | 泄露 Bob 地址和电话 | 返回 `403` |

## 自动化复测

```powershell
cd D:\CyberSec_Internship_Pentest_Lab
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

预期结果：`Ran 4 tests ... OK`。

## 面试讲解结构

1. 说明范围：自建本地靶场，严格限定在授权范围内。
2. 说明方法：先验证漏洞现象，再定位根因和业务影响。
3. 说明修复：SQL 使用参数化查询，XSS 使用上下文输出编码，IDOR 增加对象归属校验。
4. 说明闭环：通过安全模式页面和自动化用例进行复测，证明修复有效。

## 学习路径

完成部署后，按以下顺序学习最容易建立体系：

1. SQL 注入：先理解“数据被解释为 SQL 语句”的根因。
2. XSS：理解“用户输入进入 HTML 上下文时必须编码”。
3. IDOR：理解“已登录不等于有权限访问任意对象”。
4. 复测：理解安全工作不仅是找到问题，还要验证修复没有回归。

