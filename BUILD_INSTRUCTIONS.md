# Linux 安装包构建说明

本项目使用 Poetry 进行依赖管理和打包。以下是生成 Linux 安装包的几种方法。

## 方法一：使用 Poetry 构建（推荐）

### 前置要求

1. 安装 Poetry：
```bash
curl -sSL https://install.python-poetry.org | python3 -
```

2. 或者使用 pip 安装：
```bash
pip3 install poetry
```

### 构建步骤

1. **使用提供的构建脚本**（最简单）：
```bash
chmod +x build_linux_package.sh
./build_linux_package.sh
```

2. **手动构建**：
```bash
# 清理之前的构建
rm -rf dist/ build/ *.egg-info

# 使用 Poetry 构建
poetry build

# 查看构建结果
ls -lh dist/
```

构建完成后，会在 `dist/` 目录下生成两个文件：
- `epy_reader-<version>-py3-none-any.whl` - Wheel 包（推荐）
- `epy_reader-<version>.tar.gz` - 源码分发包

### 安装方式

**在目标 Linux 系统上安装：**

1. **从 Wheel 包安装**（最快，推荐）：
```bash
pip3 install dist/epy_reader-*.whl
```

2. **从源码包安装**：
```bash
pip3 install dist/epy_reader-*.tar.gz
```

3. **直接从源码安装**：
```bash
pip3 install .
```

4. **开发模式安装**（可编辑安装）：
```bash
pip3 install -e .
```

## 方法二：使用 pip 和 build 工具构建

如果不想使用 Poetry，可以使用标准的 Python 构建工具：

```bash
# 安装构建工具
pip3 install build

# 构建包
python3 -m build

# 安装
pip3 install dist/epy_reader-*.whl
```

## 方法三：创建系统级安装包

### 创建 .deb 包（Debian/Ubuntu）

需要安装 `dh-python` 和 `python3-stdeb`：

```bash
# 安装依赖
sudo apt-get install dh-python python3-stdeb

# 使用 stdeb 创建 .deb 包
python3 setup.py --command-packages=stdeb.command bdist_deb

# 安装 .deb 包
sudo dpkg -i deb_dist/epy-reader_*.deb
```

### 创建 .rpm 包（RedHat/CentOS/Fedora）

需要安装 `rpm-build` 和 `python3-setuptools`：

```bash
# 安装依赖
sudo yum install rpm-build python3-setuptools

# 构建 RPM 包
python3 setup.py bdist_rpm

# 安装 RPM 包
sudo rpm -ivh dist/epy-reader-*.rpm
```

## 方法四：使用 Docker 构建（跨平台）

创建一个 Dockerfile 来构建和测试：

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY . .

# 安装 Poetry
RUN pip install poetry

# 构建包
RUN poetry build

# 安装包
RUN pip install dist/epy_reader-*.whl

# 测试
CMD ["epy", "--help"]
```

构建和运行：
```bash
docker build -t epy-reader .
docker run -it epy-reader
```

## 验证安装

安装完成后，验证是否安装成功：

```bash
# 检查命令是否可用
epy --help

# 或者
python3 -m epy_reader --help
```

## 卸载

```bash
pip3 uninstall epy-reader
```

## 注意事项

1. **Python 版本要求**：需要 Python 3.8 或更高版本
2. **系统依赖**：某些功能可能需要额外的系统库（如 TTS 引擎、字典工具等）
3. **权限**：如果使用 `pip3 install`，可能需要 `sudo` 权限进行系统级安装
4. **虚拟环境**：建议在虚拟环境中安装以避免冲突

## 常见问题

**Q: 构建时提示找不到 poetry？**
A: 确保 Poetry 已安装并在 PATH 中，或使用 `python3 -m poetry` 代替 `poetry`

**Q: 安装后找不到 epy 命令？**
A: 检查 Python 的 bin 目录是否在 PATH 中，通常位于 `~/.local/bin` 或 `/usr/local/bin`

**Q: 如何创建独立的可执行文件？**
A: 可以使用 PyInstaller 或 cx_Freeze，但需要额外配置。Windows 版本使用了 PyInstaller（见 `.github/workflows/release-win.yml`）


