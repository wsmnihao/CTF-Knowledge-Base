# AI 打靶记录归档

本目录统一存放 AI 辅助打靶（THM / VulnHub / HTB / 自建靶机）的全部记录与成果。

## 归档约定

- 每**一台靶机一个子目录**，命名格式：`<平台>-<靶机名>-<目标IP>`，例如 `THM-Support-10.48.132.178`。
- 每个靶机目录内建议包含：
  - `report/final-report.md` — 完整渗透报告（攻击链、flag、加固建议）
  - `evidence/` — 原始证据（截图 HTML、flag 页面、泄露的配置等）
  - `red-team/` — 自动化/手工扫描的分阶段原始数据与报告
  - `scope.md` / `targets.txt` — 授权范围与目标
  - 辅助脚本（如 `runkali.py`）

## 目录索引

| 靶机 | 平台 | 目标 IP | 状态 | 关键成果 |
|---|---|---|---|---|
| Support | TryHackMe | 10.48.132.178 | 已通关 | `THM{I_AM_ADMIN999}`、`THM{GOT_THE_FLAG001}`；爆破→Cookie 伪造→IDOR→LFI→RCE |

## 记录

- 2026-12-09 — THM Support：完整利用链打通，详见 `THM-Support-10.48.132.178/report/final-report.md`。
