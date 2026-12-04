# 第五周 · 人工结构影响 LLM 编排

使用 Qwen3.5-Plus 生成流程，由课程前后端与原生 RSI-Flow 注册、执行并复核。人工结构来自上周确认的「复跑原程序 → 匹配失败经验 → 运行一次修订候选 → 同输入复核」。本周比较了把经验作为完整示例、简短规则或执行前校验时，各自对流程的影响。

## 本周收尾结果

四份定向错稿中，一条反例正式通过 0/4，增加一条能排除局部修法的反例后通过 2/4。三份仍失败的转人工错稿中，只给执行回执通过 1/3，额外给出参与者参考 AI 提示后核对的诊断通过 2/3，多通过的是罐头题。团队比赛题随后通过中间状态追查修复，独立通过 14/14 组正式测试。最后的三组对照仅一份归档稿配对完整，两份使用相同诊断文本的候选均通过；新稿上人工核对的额外收益仍待验证。[逐项结果与限制](results.md#一条反例与两条区分性反例)

在本目录运行 `python verify_final.py`，可离线核对收尾五项实验的判分回执、候选代码与协议指纹。原版 Linux 重判使用同一脚本的 `--candidate <完整SHA-256> --data <对应题目JSON>` 参数，按下方说明配置固定镜像和 LiveCodeBench。公开的小规模留出输入位于 [holdouts](evidence/holdouts)，完整正式数据来自课程授权环境。[冻结证据](evidence) · [新增候选](candidates/final)

| 验收项 | 完成情况 | 回执 |
| --- | --- | --- |
| 数据接入和正式判分 | 固定测试集首轮通过 75/86。四份参考修订分别通过完整正式复判，按替换后的版本累计通过 **79/86** | [首轮前 19 题](evidence/first19-official-results.json) · [首轮后 67 题](evidence/remaining-67-official-results.json) · [两份反例修订](evidence/counterexample-formal-repairs.json) · [两份分流修订](evidence/gated-reference-results.json) |
| 原生 Skill 与人工引导 | 原生 Skill 编排和十题配对完成。无结构提示 5/10，完整结构和签名模板均为 10/10 | [十题汇总](evidence/paired-summary.json) · [消融](evidence/signature-ablation-summary.json) · [案例 6](evidence/dynamic-case6.json) |
| 结构检索与适用性 | 新十题的四组对照中，完整结构和模板均为 4/10，开启执行前校验后均为 5/10。加两条额外输入后，两组均从 4/12 升至 7/12 | [结构检索](evidence/structure-control-results.json) · [适用性](evidence/applicability-comparison.json) · [新题四组](evidence/prospective-structure-results.json) |
| 递归、独立验收与回退 | 两道进化案例的人工确认由 4 次降至 0 次。四个故障候选被拦截，合格对照成功晋升 | [递归进化](evidence/recursive-evolution-results.json) · [回退](evidence/rollback-stress-results.json) |
| 成本与负结果 | 简短规则与完整示例通过数相同，提示词 token 减少 28.1%。基线复用使 24 次调用降至 12 次。新题正式复判仅 1/10 道修订通过 | [成本](evidence/prospective-structure-results.json) · [正式复判](evidence/prospective-structure-official.json) |

[详细复盘与各项实验口径](results.md)

## 后续两组对照

| 问题 | 实验结果 | 证据 |
| --- | --- | --- |
| 人需要每题确认反例吗？ | 七题中逐题确认耗时 103.16 秒，通过 1/7。改为自动选例、遇到歧义先复查程序实际输出，七题均无需询问，复用同一提示下的候选后正式复判仍为 1/7。 | [人工选择及配对结果](evidence/confirmation-pairs-results.json) · [自动分流及正式复判](evidence/selective-repair-results.json) |
| 给模型一次重写机会，能多修好几道新题？ | 另选 12 道与原测试集无重合的训练划分题。初稿、直接重写、带执行诊断重写均通过相同的 9/12；两种修订各新增 0 题、回归 0 题。 | [入组清单](evidence/second-revision-cohort.json) · [逐题三组正式判分](evidence/second-revision-results.json) |

在本目录运行 `python verify_followup.py` 即可从回执重算上述三项结果并核对 37 份候选的 SHA-256，无需密钥。要实际重判某份新题程序，配置下文的 Docker 镜像与 `WEEK5_LCB_CHECKOUT`，运行 `python verify_followup.py --task abc312_f --arm diagnosed --data-dir <原始题目JSON目录>`。目录须包含与清单指纹一致的 `abc312_f.json`。[四份参考程序](candidates/reference) · [十二题实验的冻结程序](candidates/second-revision) · [独立检查生成器](second_revision_probes.py)

## 项目入口与启动

[课程前端实现](https://github.com/156281529-bit/rsi-data-platform/tree/d5df54979fb5b473b75daff1c3e4b89469503b8e/app/week5) · [课程后端与 SDK 配置](https://github.com/156281529-bit/rsi-data-spring-boot/tree/89875c39ff58a3169266c82d64360133443f41b2)

1. 在后端仓库按 README 安装课程 RSI-Flow SDK 0.4.15，运行 `mvn -s maven-settings.xml -DskipTests install`，然后运行 `python start-cases.py`。
2. 在前端仓库运行 `npm ci`、`npm run build`、`npm start`，访问本机 `http://127.0.0.1:3000/week5`。若要重新请求模型，在前端服务进程配置 `WEEK5_LLM_URL`、`WEEK5_LLM_MODEL`、`WEEK5_LLM_KEY`。密钥只用于本机服务。
3. 从本成果目录运行 `python replay.py --case 26`。它会用真实引擎复跑一个公开输入上的归档 Qwen 提案并核对候选 SHA-256。省略 `--case` 可复跑 12 条公开输入，无需重新请求模型。

## 完整测试组判题

`official_judge.py` 复用禁网 Linux 容器中的原版判题器。单次重判须具备课程授权的完整测试数据、已冻结候选、固定 Docker 镜像与 LiveCodeBench checkout。设置 `WEEK5_FULL_JOB_DIR` 指向包含 `manifest.json`、`data/<题号>.json`、`programs/<题号>-<阶段>.py` 的本地目录，设置 `WEEK5_LCB_CHECKOUT` 指向 LiveCodeBench 仓库，再运行 `python official_judge.py --preflight` 或 `python official_judge.py --task arc194_a --stage revision`。前后端的完整判题入口额外读取本地 `prompts/<题号>.json`，并要求后端配置 `WEEK5_FULL_JUDGE_SCRIPT`。

本目录提供公开输入的编排回放、代码指纹与正式判题回执。完整测试组数据和课程 SDK 由课程授权环境提供。
