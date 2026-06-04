# Traffic Card Info Parser

一个用于解析 lot-ml / haokawx 风格号卡店铺的 Python 工具。输入店铺链接后，脚本会读取商品列表接口、逐个解析商品详情页，并导出 Excel 表格。

## 功能

- 支持 `ProductEn/Index/{shop_id}` 店铺链接
- 自动解析商品列表和详情页
- 导出 `.xlsx` 表格
- 输出产品名、发货地区限制、套餐优惠期、优惠价格、原价、归属地、年龄限制、套餐用量、通话时长、缴费日期、运营商等字段
- Windows 双击运行，macOS 可双击 `.command` 运行

## Windows 使用

推荐普通用户直接到 [Releases](https://github.com/guoji1hao/traffic-card-info-parser/releases) 下载 Windows 安装包：

```text
TrafficCardInfoParser-Windows-Setup-*.exe
```

安装后从开始菜单或桌面快捷方式启动即可。导出的 Excel 默认保存在桌面的 `TrafficCardExports` 文件夹。

### 从源码运行

优先双击：

```text
start_windows.cmd
```

也可以双击：

```text
run_windows.bat
```

打开命令行窗口后，粘贴店铺链接并回车。

如果窗口闪退或没有输出，查看同目录下的：

```text
run_windows.log
```

## macOS 使用

推荐普通用户直接到 [Releases](https://github.com/guoji1hao/traffic-card-info-parser/releases) 下载 macOS 安装包：

```text
TrafficCardInfoParser-macOS-*.pkg
```

安装后打开：

```text
/Applications/Traffic Card Info Parser/Run Traffic Card Info Parser.command
```

导出的 Excel 默认保存在桌面的 `TrafficCardExports` 文件夹。

### 从源码运行

第一次使用先在终端执行：

```bash
chmod +x run_mac.command
```

之后双击 `run_mac.command`，或在终端运行它。

## 命令行使用

```bash
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt
.venv/Scripts/python -m traffic_card_parser.cli --url "https://haokawx.lot-ml.com/ProductEn/Index/6193264caacec90b"
```

macOS / Linux:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m traffic_card_parser.cli --url "https://haokawx.lot-ml.com/ProductEn/Index/6193264caacec90b"
```

## 输出

默认输出到 `output/` 目录，文件名形如：

```text
traffic_cards_店铺ID_年月日_时分秒.xlsx
```

表格包含两个 sheet：

- `流量卡产品`：商品解析结果
- `解析信息`：来源链接、生成时间和说明

## 开发与测试

```bash
python -m pytest
python -m compileall traffic_card_parser tests
```

## 说明

“发货地区限制、套餐优惠期、归属地、缴费日期”等字段来自详情页文本和关键词规则提取。脚本会保留优惠详情、合约期、充值说明、详情链接等原始信息，方便人工复核。

## 免责声明

本项目仅用于公开网页信息解析和个人数据整理。请遵守目标网站条款、当地法律法规和合理访问频率。导出的套餐信息可能随商家更新而变化，请以运营商或商家最终页面为准。

## License

MIT
