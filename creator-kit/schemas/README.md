# 地勤站作者与社区目录 · JSON Schema

三份文件均使用 JSON Schema Draft 2020-12，只引用各自的 `$defs`，可直接交给支持该草案的编辑器、验证器或编程助手。工具采用 GPL-3.0-only，许可文本见 [LICENSE](../LICENSE)。

| 要检查的文件 | 使用的 Schema | 谁负责填 |
|---|---|---|
| [plan.json](../plan.json) | [plan.schema.json](plan.schema.json) | 作者编辑发布计划。ID、版本和 API 从 ZIP 根目录的 mod.json 读取。 |
| groundcrew-mods.json 和 groundcrew-mods-v2.json | [groundcrew-mods.schema.json](groundcrew-mods.schema.json) | publish.py 生成。v1 禁止 authorUrl，v2 按条目选填。 |
| featured.json | [featured.schema.json](featured.schema.json) | 社区维护者只填仓库、Mod ID 和推荐理由。精选不提供下载地址或安装授权。 |

在工具包根目录运行以下命令。生成目录须为新目录。运行发布工具只需要 Python 3.9 及以上版本的标准库。

```sh
python publish.py --plan plan.json --out release-001
python -B -m unittest -q test_publish.py
```

使用 PowerShell 7.5 及以上版本时，也可在工具包根目录单独预检。每条命令应返回 `True`。如果没有填写作者主页，工具只生成 v1，跳过最后一条。

```powershell
Test-Json -LiteralPath plan.json -SchemaFile schemas/plan.schema.json
Test-Json -LiteralPath release-001/groundcrew-mods.json -SchemaFile schemas/groundcrew-mods.schema.json
Test-Json -LiteralPath release-001/groundcrew-mods-v2.json -SchemaFile schemas/groundcrew-mods.schema.json
```

**编辑器请使用外部文件关联。** 不要在实际数据中插入 `$schema`、注释、签名、安装指令或其他扩展字段。三个协议都会检查字段集合。请用 UTF-8 无 BOM 保存，不允许重复对象键。

## 静态规则能查什么

- 计划每仓 1–128 个 Mod。每项至少填 zip、author、buildId。文件路径相对于计划文件。可选 name、description 覆盖展示文本。省略 tags 和 mirrors 时，工具生成空数组。
- 作者目录保留完整快照。普通条目仅有一个 mod 文件。wop.fc 同一项内有 mod 和 adapter 两个不同角色，文件名固定。每个 ZIP 大小为 1–134217728 字节，摘要为 64 位小写十六进制。文件对象不接受下载 URL。
- `schema: 1` 对应 groundcrew-mods.json，始终生成。只要任一 Mod 填了 authorUrl，就额外生成 `schema: 2` 的 groundcrew-mods-v2.json。两份目录共用所有 ZIP。未填写作者主页的条目应省略该字段，不填空串或 null。
- 精选允许空列表，最多 128 项。revision 是 1–2147483647 的整数。repository 只填作者仓库的 owner/repo，不能指向精选仓库自身。reason 应先去掉首尾空白，长度为 1–160，不含控制字符和双向控制符。

## 仍需工具、启动器或维护者复核

| 检查点 | 实际规则 |
|---|---|
| 文件和数值 | Schema 无法核对原始编码和字节数。每份作者目录最多 256 KiB，精选最多 128 KiB。JSON Schema 把数值上等于整数的 2.0 也视作整数，请实际写成 2。 |
| 字符和链接 | Schema 长度按 Unicode 码点计，程序按 UTF-16 单元计。链接规则仅预筛，仍需解析 HTTPS 域名、默认端口、IDNA、百分号转义和控制字符。作者主页不是网盘链接。工具不检查实际 DNS、网页归属或可用性。 |
| ZIP 与目录 | 发布工具检查本地 ZIP、CRC、路径、API、ID、版本、配套关系及哈希。普通附件名应精确等于 ID 加 .zip。仅火控必须在计划提供 adapter。文件名和 ID 之间的动态对应、不同条目间的名称冲突不能靠 Schema 完整判断。 |
| 去重与数量 | uniqueItems 仅比较完全相同的值。仍要检查 Mod ID 唯一、文件名唯一、标签去空白后忽略大小写去重。精选按仓库与 ID 组合忽略大小写去重，不同来源仓库最多 32 个。 |
| 来源与时序 | 两版目录应只差 schema 和可选 authorUrl，随全部 ZIP 放入同一最新正式 Release。由启动器检查仓库、标签、附件和摘要。维护者应在精选变更时递增 revision，并确认作者目录仍列出该 ID。 |

给编程助手的最小输入是对应的 Schema、实际计划或目录，以及验证器输出。让它修改计划并重跑工具，避免手填 ZIP 大小和哈希。
