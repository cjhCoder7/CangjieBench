# 仓颉评测沙箱

[← 首页](../README_zh.md) · [English](./README.md) · [启动](#启动服务) · [接口](#接口说明) · [维护题目](../README_zh.md#维护题目)

沙箱在 Docker 容器中运行，通过 HTTP 接收仓颉源代码。可使用沙箱运行指定题目的测试，或执行独立程序。如需评测智能体在任务目录中编写的代码，请参阅 [Harbor 快速开始](../README_zh.md#快速开始)。

## 准备镜像

从仓库根目录进入沙箱目录。后续下载和构建命令均在此目录下执行。

```bash
cd CangjieBench
```

<details>
<summary>从已有的 cangjie-sandbox.tar 加载镜像</summary>

```bash
# 加载镜像
docker load -i cangjie-sandbox.tar

# 验证
docker images | grep cangjie-sandbox
```

加载后可直接[启动服务](#启动服务)。

</details>

### 从源码构建

构建镜像需要适用于 Linux x86-64 的仓颉 SDK 和标准扩展库。两者均需单独下载。

**1. 仓颉 SDK 1.0.0**

从[仓颉官网](https://cangjie-lang.cn/en/download/1.0.0)下载 SDK，或运行以下命令。解压后的目录名应为 `cangjie`。

```bash
# 下载
wget "https://cangjie-lang.cn/v1/files/auth/downLoad?nsId=142267&fileName=cangjie-sdk-linux-x64-1.0.0.tar.gz&objectKey=68637fc53bcda926055851db" \
  -O cangjie-sdk-linux-x64-1.0.0.tar.gz

# 解压
tar xvf cangjie-sdk-linux-x64-1.0.0.tar.gz
```

**2. 标准扩展库 stdx 1.0.0.1**

从 [GitCode](https://gitcode.com/Cangjie/cangjie_stdx/releases/v1.0.0.1) 下载标准扩展库，或运行以下命令。

```bash
# 下载
wget https://gitcode.com/Cangjie/cangjie_stdx/releases/download/v1.0.0.1/cangjie-stdx-linux-x64-1.0.0.1.zip

# 解压
unzip cangjie-stdx-linux-x64-1.0.0.1.zip
```

**3. 构建并检查镜像**

确保 `cangjie/` 和 `linux_x86_64_llvm/` 都与 [Dockerfile](./Dockerfile) 位于同一目录。

```bash
# 构建
docker build -t cangjie-sandbox:1.0 .

# 验证
docker image ls
# REPOSITORY          TAG
# cangjie-sandbox     1.0
```

## 启动服务

```bash
docker run -it -p 127.0.0.1:8080:8080 \
  cangjie-sandbox:1.0
```

在另一个终端发送以下请求。请求成功时，响应的 `output` 字段应包含 `42`。

```bash
curl http://127.0.0.1:8080/run_code \
  -H 'Content-Type: application/json' \
  -d '{
    "solution": "main() { println(42) }",
    "timeout": 30
  }'
```

<details>
<summary>配置端口和并发参数，查看服务日志</summary>

服务使用 Gunicorn。以下示例将主机端口 9000 映射到容器端口 8080，并设置工作进程数和每个进程的线程数。

```bash
docker run -it -p 127.0.0.1:9000:8080 \
  -e GUNICORN_WORKERS=8 \
  -e GUNICORN_THREADS=4 \
  cangjie-sandbox:1.0
```

| 变量 | 默认值 | 说明 |
|:--|:--|:--|
| `GUNICORN_WORKERS` | `4` | Gunicorn 工作进程数 |
| `GUNICORN_THREADS` | `2` | 每个工作进程的线程数 |
| `APP_PORT` | `8080` | 服务器监听端口 |

用 `docker ps` 查询容器 ID，再用 `docker logs <container_id>` 查看日志。

</details>

## 接口说明

向 `http://127.0.0.1:8080` 下的相应接口发送 JSON 格式的 POST 请求。所有请求均需包含 `solution`（仓颉源代码）和 `timeout`（编译与运行共用的时间上限，单位为秒）。

| 接口 | `id` | 评测内容 |
|:--|:--|:--|
| `/evaluate_humaneval` | 整数，如 `11` | [HumanEval](./HumanEval_Cangjie.jsonl) 函数测试 |
| `/evaluate_classeval` | 字符串，如 `"0"` | [ClassEval](./ClassEval_Cangjie.jsonl) 多组测试 |
| `/run_code` | 无需传入 | 执行自带 `main` 的程序 |

### HumanEval

提交函数实现后，沙箱会在源码末尾附加对应 `id` 的测试代码并运行程序。全部测试通过时，`passed` 为 `true`。

<details>
<summary><b>响应示例（通过）</b></summary>

```json
{
    "passed": true,
    "message": "",
    "failure_kind": "passed",
    "run_result": {
        "status": [true],
        "failure_kind": ["passed"],
        "return_code": [0],
        "stdout": ["All tests passed."],
        "stderr": [null]
    }
}
```
</details>

<details>
<summary><b>响应示例（失败）</b></summary>

```json
{
    "passed": false,
    "message": "error: expected '(', found 'i'",
    "failure_kind": "compile_error",
    "run_result": {
        "status": [false],
        "failure_kind": ["compile_error"],
        "return_code": [1],
        "stdout": [""],
        "stderr": ["error: expected '(', found 'i'"]
    }
}
```
</details>

### ClassEval

提交类实现后，沙箱会对每组测试单独编译、运行和计时。只有全部测试组通过时，`passed` 才为 `true`。`main_function_passed` 仅表示最后一组测试的结果。

<details>
<summary><b>响应示例（通过）</b></summary>

```json
{
    "passed": true,
    "message": "",
    "failure_kind": "passed",
    "main_function_passed": true,
    "run_result": {
        "status": [true, true, true],
        "failure_kind": ["passed", "passed", "passed"],
        "return_code": [0, 0, 0],
        "stdout": ["...", "...", "..."],
        "stderr": [null, null, null]
    }
}
```
</details>

<details>
<summary><b>响应示例（部分失败）</b></summary>

```json
{
    "passed": false,
    "message": "",
    "failure_kind": "test_failure",
    "main_function_passed": true,
    "run_result": {
        "status": [false, true, true],
        "failure_kind": ["test_failure", "passed", "passed"],
        "return_code": [1, 0, 0],
        "stdout": ["fail", "...", "..."],
        "stderr": [null, null, null]
    }
}
```
</details>

### 独立运行

提交包含 `main` 函数的完整程序。运行成功时，`output` 返回程序的标准输出。运行失败时，可查看 `failure_kind` 和 `run_result.stderr`。

<details>
<summary><b>响应示例（通过）</b></summary>

```json
{
    "message": "",
    "failure_kind": "passed",
    "output": "Hello, Cangjie!",
    "run_result": {
        "status": [true],
        "failure_kind": ["passed"],
        "return_code": [0],
        "stdout": ["Hello, Cangjie!"],
        "stderr": [null]
    }
}
```
</details>

<details>
<summary><b>响应示例（编译错误）</b></summary>

```json
{
    "message": "error: expected '(', found 'i'",
    "failure_kind": "compile_error",
    "output": null,
    "run_result": {
        "status": [false],
        "failure_kind": ["compile_error"],
        "return_code": [1],
        "stdout": [""],
        "stderr": ["error: expected '(', found 'i'"]
    }
}
```
</details>

## 目录结构

```text
CangjieBench/
├── app.py                      # HTTP 路由和 Gunicorn 入口
├── sandbox/
│   ├── datasets.py             # 加载 JSONL，按题目 ID 索引测试
│   └── runner.py               # 编译、执行和判定单组测试结果
├── ClassEval/                  # ClassEval 逐题文件（仓颉和 Python）
├── HumanEval/                  # HumanEval 逐题文件（仓颉和 Python）
├── ClassEval_Cangjie.jsonl     # 生成的 ClassEval 数据集
├── HumanEval_Cangjie.jsonl     # 生成的 HumanEval 数据集
├── compile.sh                  # 调用 cjc 并运行程序
├── requirements.txt            # 沙箱的 Python 依赖
├── Dockerfile                  # 沙箱镜像构建文件
├── cangjie/                    # 本地下载的仓颉 SDK
└── linux_x86_64_llvm/          # 本地下载的 stdx
```
