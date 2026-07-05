"""王道《数据结构》408 讲义配套辅助模块。

提供 %%c 单元魔法：把单元格内容当作一个完整的 C 程序，
用系统 clang/gcc 编译后运行，并把标准输出/错误打印到笔记本里。

用法（在笔记本首个代码单元执行一次）：

    %load_ext ds408

随后任意代码单元写：

    %%c
    #include <stdio.h>
    int main(void){ printf("hello 408\\n"); return 0; }

可选参数（写在 %%c 后面）：
    %%c -O2 -Wall        # 追加编译选项
    %%c --input 3 5      # 通过 argv 传参给程序
"""

import os
import shlex
import subprocess
import tempfile


def _pick_compiler():
    """优先使用 cc；退而求其次 clang / gcc。"""
    for name in ("cc", "clang", "gcc"):
        if _which(name):
            return name
    return "cc"


def _which(name):
    for d in os.environ.get("PATH", "").split(os.pathsep):
        p = os.path.join(d, name)
        if os.path.isfile(p) and os.access(p, os.X_OK):
            return p
    return None


def c(line, cell):
    """编译并运行单元格中的 C 代码。"""
    tokens = shlex.split(line) if line else []

    prog_args = []
    if "--input" in tokens:
        idx = tokens.index("--input")
        prog_args = tokens[idx + 1:]
        tokens = tokens[:idx]

    extra_flags = tokens
    compiler = _pick_compiler()

    with tempfile.TemporaryDirectory() as d:
        src = os.path.join(d, "main.c")
        exe = os.path.join(d, "main")
        with open(src, "w", encoding="utf-8") as f:
            f.write(cell)

        compile_cmd = [compiler, src, "-o", exe, "-std=c11", "-lm"] + extra_flags
        build = subprocess.run(compile_cmd, capture_output=True, text=True)
        if build.returncode != 0:
            print("== 编译错误 ==")
            print(build.stderr, end="")
            return
        if build.stderr.strip():
            print("== 编译警告 ==")
            print(build.stderr, end="")

        try:
            run = subprocess.run(
                [exe] + prog_args,
                capture_output=True,
                text=True,
                timeout=15,
            )
        except subprocess.TimeoutExpired:
            print("== 运行超时（>15s），可能存在死循环 ==")
            return

        if run.stdout:
            print(run.stdout, end="")
        if run.stderr:
            print(run.stderr, end="")
        if run.returncode != 0:
            print(f"\n== 程序返回码：{run.returncode} ==")


def load_ipython_extension(ip):
    ip.register_magic_function(c, "cell")


def unload_ipython_extension(ip):
    pass
