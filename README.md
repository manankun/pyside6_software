# SoftWare

## 🌱 通用软件开发框架

一款集成了菜单栏、工具栏及容器工具的通用软件开发框架

```bash
# 克隆项目
git clone http://192.168.168.6:9714/ASIMC/cloudcraft-3d.git
# 创建虚拟环境
conda create -n cloudcraft python=3.11
# 进入项目目录
cd clouldcraft-3d
# 安装依赖
pip install -r requirements.txt
# 临时使用清华源
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple some-package
```

# 软件功能要求

<p style="text-indent: 2em;">本软件集成了相关算法与硬件控制，可为用户提供直观的点云可视化界面及良好的人机交互，软件基于PySide6构建软件操作界面，使用VTK进行3D数据显示及画布渲染与交互，使用PCL、Open3d库进行点云算法的二次开发与集成，部分算法采用C++语言进行混合编程，以满足不同客户的实际需求。包含主要功能工具包如下：
3D数据显示与交互工具、特征识别测量工具、质量分析工具、数据库工具、报告生成模块、测量工程模块</p>

- 1）3D数据交互工具。提供数据交互功能，包括颜色变换、坐标拖拽、点云拾取、尺寸标注等功能，辅助用户查看扫描数据。
- 2）特征识别测量工具。借助该工具可实现特征ROI设定功能，实现特征类型的编辑，包括点、线、平面、圆角、柱面、圆孔等常见几何特征的选取，以及常见尺寸的编程工具。
- 3）质量分析工具。借助该工具可实现CPK分析，特征监控数据统计等有利于用户分析历史数据的工具手段。
- 4）数据库工具。保存用户重视的扫描数据，方便用户调取数据重新进行测量分析。
- 5）报告生成工具。采用报告编辑工具的形式确认报告的主要构成要素，如某局部的点云截图加某特征尺寸的测量结果与质量分析数据组成一份报告，之后导入该报告模板即可一键生成相同报告，节省人工抄录时间。
- 6）测量工程模块。测量工程模块功能能够实现保存所有用户该次自定义的特征、报告、质量分析等数据，下次同一型号、同一需求的测量仅需导入测量工程即可一键完成。

# 软件技术方案

<p style="text-indent: 2em;">软件框架环境配置参考下表：</p>

<div style="text-align: center;">

| 序号 | 技术        | 采用方案             |
|----|-----------|------------------|
| 1  | 编程语言      | Python 3.11      |
| 2  | 点云工具库     | PCL Open3d Numpy |
| 3  | 可视化工具库    | VTK 9.2.6        |
| 4  | GUI框架     | PySide6 6.6.2    |
| 5  | 打包工具      | PyInstaller 5.10 |
| 6  | IDE（开发环境） | PyCharm          |
| 7  | 运行环境      | Windows          |

</div>

# 软件主界面设计

<p style="text-indent: 2em;">软件主界面的布局如下图所示，软件共有3种工具和1个显示主窗口，分别是：菜单栏工具（菜单栏）、管理工具（资源管理、属性管理、日志管理）、导航栏工具（操作栏、视图栏、状态栏）和显示主窗口（点云可视化显示窗口）。</p>

<div style="text-align: center;">

![P1479C1T102\#yIS1](Introduction/Overview.png)

</div>

### 菜单栏工具

<p style="text-indent: 2em;">菜单栏工具位于主界面的顶部，其存放于UI/Tools/MenuTools目录下。其中创建1级菜单需要在该目录下，新建一个文件夹包含 主函数.py、xxLib.py、config.json、Action四个子项目。如下图所示。
其中主函数.py需要继承MenuBase基类，并进行重写显示相关的静态函数；xxLib.py需要继承LibBase基类，以便该菜单能被动态加载。<br></p>

<div style="text-align: center;">

![P1479C1T102\#yIS1](Introduction/menu.png)<br>
![img_1.png](Introduction/img_1.png)<br>
![img_2.png](Introduction/img_2.png)<br>

</div>

<p style="text-indent: 2em;">每个菜单项文件夹均有一个config.json文件，该文件用于保存菜单项的配置信息，如菜单项的名称、图标、排序、子菜单、类型、触发方式、回调函数等。 type："function" 表示该菜单项使用函数触发，"class"表示该菜单项使用类触发，可单独定制UI。 trigger: "click"表示该菜单项为点击触发， "trigger":
true/false表示该菜单项为切换显示功能菜单， "trigger": "subMenu"表示该菜单项包含子菜单，点击不触发。<br></p>

<div style="text-align: center;">

![img.png](Introduction/img.png)<br>

</div>

<p style="text-indent: 2em;">菜单栏动态加载的示例代码如下所示：<br></p>

<div style="text-align: center;">

![img_7.png](Introduction/img_7.png)<br>

</div>

<p style="text-indent: 2em;">在其他文件中可通过主界面函数UI/mainWindow.py中的self.menu_dict['xxxx']进行调用与操作<br></p>

<div style="text-align: center;">

![img_1.png](Introduction/img_12.png)<br>

</div>

### 管理工具

<p style="text-indent: 2em;">管理工具以方状容器形式显示，可关闭与悬浮，可位于主界面的任意位置，其存放于UI/Tools/Property目录下。其中创建新的管理工具需要在该目录下，新建一个文件主函数.py。如下图所示。 其中主函数.py需要继承DockTool基类，并进行重写显示相关的静态函数。<br></p>

<div style="text-align: center;">

![P1479C1T102\#yIS1](Introduction/property.png)<br>
![img_8.png](Introduction/img_8.png)<br>

</div>

<p style="text-indent: 2em;">在主函数.py还可以引入或者设计自定义的UI界面，以实现更复杂的UI交互。<br></p>

<div style="text-align: center;">

![img_9.png](Introduction/img_9.png)<br>

</div>

<p style="text-indent: 2em;">在其他文件中可通过主界面函数UI/mainWindow.py中的self.property_tool_dict['xxxx']进行调用与操作<br></p>

<div style="text-align: center;">

![img_2.png](Introduction/img_13.png)<br>

</div>

### 导航栏工具

<p style="text-indent: 2em;">导航栏工具以条状形式显示，可位于主界面的任意位置，其存放于UI/Tools/Navigation目录下。其中创建新的导航栏需要在该目录下，新建一个文件夹包含 主函数.py、xxLib.py、config.json、Action四个子项目。如下图所示。
其中主函数.py需要继承BarTool基类，并进行重写显示相关的静态函数；xxLib.py需要继承LibBase基类，以便该导航栏能被动态加载。<br></p>

<div style="text-align: center;">

![P1479C1T102\#yIS1](Introduction/navigation.png)<br>
![img_4.png](Introduction/img_4.png)<br>
![img_5.png](Introduction/img_5.png)<br>

</div>

<p style="text-indent: 2em;">每个导航栏文件夹均有一个config.json文件，该文件用于保存导航栏的配置信息，如导航栏子项的名称、图标、排序、类型、回调函数等。 type："function" 表示该导航栏子项使用函数触发，"class"表示该导航栏子项使用类触发，可单独定制UI。<br></p>

<div style="text-align: center;">

![img_3.png](Introduction/img_3.png)<br>

</div>

<p style="text-indent: 2em;">在其他文件中可通过主界面函数UI/mainWindow.py中的self.navigation_tool_dict['xxxx']进行调用与操作<br></p>

<div style="text-align: center;">

![img_2.png](Introduction/img_13.png)<br>

</div>

### 显示主窗口

<p style="text-indent: 2em;">点云可视化显示主窗口默认位于主界面的右侧，其存放于UI/Canvas目录下。<br></p>

<div style="text-align: center;">

![P1479C1T102\#yIS1](Introduction/canvas.png)<br>
![img_6.png](Introduction/img_6.png)<br>

</div>

<p style="text-indent: 2em;">在其他文件中可通过主界面函数UI/mainWindow.py中的self.vtkCanvas进行调用与操作<br></p>

<div style="text-align: center;">

![img.png](Introduction/img11.png)<br>

</div>

### 文件目录

<p style="text-indent: 2em;">本软件开发的文件目录如下所示。除上述3种工具和1个显示主窗口的UI交互开发与集成外， 还包括算法与硬件控制的相关开发与集成。 算法与硬件只需要按类别放在对应的目录，按照类或者函数的形式封装并写好注释即可。 然后在UI交互中调用算法与硬件控制的相关函数即可。 其中硬件在communicate目录下，算法在libs目录下。<br></p>

```
CloudCraft 3D             软件名称
├─.git                    软件版本管理
├─communicate             硬件通讯
│ ├─GoCator               传感器控制
│ └─Leisai                运动轴控制
├─core 
├─data                    相关数据存放目录
│ ├─config                软件配置文件存放目录
│ └─core 
├─libs                    点云算法存放目录
│ ├─EquipmentCalibration  设备标定算法
│ ├─FeatureMeasurement    点云特征测量算法
│ ├─PointCloudProcessing  点云处理算法
│ └─TrajectoryPlanning    轨迹规划算法
├─resource                资源存放目录
│ ├─icons                 图标资源
│ └─images                图片资源
├─scripts                 有关脚本存放目录
│ qrc_py.py               资源打包脚本
│ test.py 
├─tools                   软件工具包
│ ├─AlgorithmTool         算法工具
│ ├─DatabaseTool          数据库工具
│ ├─MeasurementTool       特征识别测量工具
│ ├─ProjectTool           测量工程工具
│ ├─QualityTool           质量分析工具
│ └─ReportingTool         报表工具
├─UI                      UI 相关
│ ├─Canvas                画布相关操作存放目录
│ ├─Core                  各工具UI基类
│ ├─Tools                 工具UI存放目录
│ │ ├─MenuTools           菜单栏工具
│ │ ├─NavigationTools     导航栏工具
│ │ ├─PropertyTools       管理工具
│ ├─Interface             .ui转.py文件存放目录
│ ├─UI                    .ui文件存放目录
│ ├─Utils                 通用的工具类及函数
│ ├─Widgets               通用组件存放目录
│ └─main_window.py        主程序界面
└─utils
│ app.py                  程序入口
│ setup.py                程序打包脚本
│ logo.ico                软件图标
│ README.md               说明文档
│ requirements.txt        安装要求
```

# 软件开发流程

<p style="text-indent: 2em;"><p style="text-indent: 2em;">软件开发的一般流程如下。首先先分析待开发的功能的设计要求，然后确定其应该显示的位置（菜单栏/导航栏），并根据功能需求设计算法/设计硬件控制并封装成类或者函数，存放在对应的文件目录下。
若功能较为复杂则还需要在菜单栏/导航栏工具目录下设计弹窗UI以实现响应功能；如有属性显示与日志显示需求则操作对应的管理工具进行显示，如有画布显示需求则操作画布窗口进行显示。<br></p>

<div style="text-align: center;">

![P1479C1T102\#yIS1](Introduction/flow.png)<br>

</div>

## git 常用命令

```bash
# 拉取代码
git clone xxx.git
# 配置用户名
git config --global user.name "xxx"
# 配置邮箱
git config --global user.email "xxx@example.com"
# 拉取远程分支代码
git pull origin main
# 将代码从工作区添加暂存区
git add .
# 查看尚未暂存的更新
git diff
# 添加评论信息
git commit -m "xxxx"
# 提交代码
git push origin main
# 创建分支
git branch dev
# 切换分支
git switch dev
# 回退指定 commit_id 版本
git reset --hard commit_id
# 回退上一个版本
git reset --soft HEAD^
```

## 其他配置及规范

1. Python版本统一采用python 3.11<br>
2. 变量名、类名统一使用驼峰命名法<br>
3. 函数名统一使用小写加下划线命名法，自定义函数需添加文档注释<br>

 <div style="text-align: center;">

![P1479C1T102\#yIS1](Introduction/pycharm1.png)<br>
![P1479C1T102\#yIS1](Introduction/Documentannotations.png)<br>

   </div>

4. 提交代码时必须合并冲突，且添加相关修改评论<br>
5. Pycharm设置保存时自动格式化代码，强制换行位置设置为180<br>

<div style="text-align: center;">

![P1479C1T102\#yIS1](Introduction/pycharm2.png)<br>
![P1479C1T102\#yIS1](Introduction/pycharm3.png)<br>

</div>

## 维护

- [liaoyabing]<763442432@qq.com>

## 参考

- [PCL]<https://python-pcl-fork.readthedocs.io/en/rc_patches4/tutorial/>
- [Open3D]<https://www.open3d.org/docs/release/introduction.html>
- [VTK]<https://docs.vtk.org/en/latest/>
- [PySide6]<https://doc.qt.io/qtforpython-5/PySide6/QtGui/index.html>
- [Cloud Comparer]<https://github.com/CloudCompare/CloudCompare>
- [Point Cloud Viewer]<https://github.com/luolaihua/point-cloud-viewer/tree/master>
- [PySide 图形界面编程]<https://www.bilibili.com/video/BV1cJ411R7bP/?spm_id_from=333.337.search-card.all.click>

## 其他

- 产品外观：

  <div style="text-align: center;">

  ![P1479C1T102\#yIS1](Introduction/Appearance.png)

  </div>

- 系统架构：

  <div style="text-align: center;">

  ![P1479C1T102\#yIS1](Introduction/Architecture.png)

  </div>

