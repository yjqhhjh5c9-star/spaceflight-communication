# Projects 目录 — 自包含实验管理

## 约定

1. 每个实验一个编号目录：`01_xxx/`、`02_xxx/`……
2. 两位数字前缀保证按时间顺序排列
3. 新建实验：复制 `_template/` → 修改为自己的实验名

```powershell
Copy-Item -Recurse projects/_template projects/02_xxx/
```

4. 每个实验是自包含的：
   - 自己的 `config.yaml`
   - 自己的 `run.py`（Python 入口）和/或 `run.m`（MATLAB 入口）
   - 自己的 `results/` 目录（不进 Git）
   - import 共享库代码从 `sim/` 或 `matlab/`

5. `_template/` 不是真实实验，仅作模板用，不要往里加实验代码

## 编号速查

| 编号 | 实验名 | 状态 | 日期 |
|------|--------|------|------|
| 01 | LEO 下行链路（轨道→链路预算→BPSK BER） | 框架完成，可运行 | 2026-07-31 |
