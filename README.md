# 单词记忆 App · B4（Android 课程设计）

- **学号 / 姓名**：202405100228 / 徐聪
- **课程**：《Android 移动终端应用开发技术》（2 学分，主 App）+《移动互联网应用开发实战》（1 学分，伴生模块）
- **选题**：B4 单词记忆（指定题目）
- **一句话定位**：本地优先的单词记忆 App —— 用艾宾浩斯遗忘曲线调度每日复习队列，支持词库导入、拼写/选择测试与学习统计。

## 核心功能

| 编号 | 功能 | 说明 |
| --- | --- | --- |
| F1 | 词库管理 | 词库列表 / 新建 / 删除；单词增删改（单词、音标、释义、例句） |
| F2 | 词库导入 | 内置示例词库 + CSV / JSON 导入（容错：跳过坏行、导入结果汇总） |
| F3 | 每日复习队列 | 基于遗忘曲线的到期单词队列；"认识 / 模糊 / 不认识"三档反馈驱动调度 |
| F4 | 测试模式 | 拼写题 + 选择题，限时/不限时，交卷后给出正确率与错词回炉 |
| F5 | 学习统计 | 今日待复习数、已复习数、连续学习天数、近 7 天正确率 |

**强制技术点（B4 要求）**

- **自定义算法**：SRS（间隔重复）调度算法 —— 见 `docs/02-技术方案.md`，不依赖第三方库。
- **通知**：每日复习提醒 + 逾期提醒（WorkManager + Notification，通知内可直接"开始复习 / 稍后提醒"）。

## 技术栈与架构

- 语言：Kotlin；UI：XML View + ViewBinding（Jetpack Compose 作为备选，不混用）
- Jetpack：Navigation、ViewModel、LiveData/Flow、Room、WorkManager、DataStore、RecyclerView
- 架构：MVVM + Repository，协程 + 结构化并发，单 Activity + 多 Fragment
- 无网络依赖（词库导入走本地文件 / SAF），保证离线可用

## 界面清单（≥4 个，含"列表 → 详情"）

1. 词库列表（Home）→ 2. 单词详情 / 词库内单词列表
3. 今日复习（卡片翻转 + 三档反馈）
4. 测试模式（选择 / 拼写）
5. 学习统计（图表 + 连续天数）
6. 设置（每日提醒时间、每日上限、导入导出）

## 伴生模块设想（1 学分）

- **首选 P3 通知提醒中心**：独立可运行的通知调度单元，读取主 App 的"今日待复习数"，定时推送提醒，通知内提供"开始复习 / 稍后 10 分钟 / 今日免打扰"三个动作（WorkManager + Notification）。
- **备选 P1 桌面小组件**：主屏 AppWidget 展示"今日待复习 N 个"与一键进入复习（AppWidget / RemoteViews）。
- 与主 App 的数据打通：通过同一 Room 数据库的只读 DAO（或 ContentProvider）读取待复习统计，模块可独立启动演示。

## 仓库结构（主 App 与伴生模块同仓库，目录区分）

```
course-design/
├─ app/                          # 主 App（2 学分）
│  ├─ build.gradle.kts           # applicationId com.xucong.wordmemory
│  └─ src/main/
│     ├─ java/com/xucong/wordmemory/
│     │  ├─ WordMemoryApp.kt              # Application：数据库/仓库单例，启动播种
│     │  ├─ MainActivity.kt               # 唯一 Activity：NavHost + BottomNav
│     │  ├─ data/
│     │  │  ├─ WordRepository.kt          # 唯一数据入口（ViewModel 只依赖它）
│     │  │  ├─ SeedData.kt                # 内置两个示例词库
│     │  │  └─ local/
│     │  │     ├─ WordDatabase.kt         # Room 数据库单例（version 1）
│     │  │     ├─ entity/                 # DeckEntity / WordEntity / ReviewRecordEntity
│     │  │     └─ dao/                    # DeckDao / WordDao / ReviewRecordDao
│     │  ├─ domain/                        # 纯 Kotlin 业务逻辑，零 Android 依赖，可直接单测
│     │  │  ├─ srs/SrsScheduler.kt         # 简化 SM-2 调度算法
│     │  │  ├─ stats/StatsCalculator.kt    # 今日进度 / 连续打卡 / 近 7 天柱状图统计
│     │  │  ├─ quiz/QuizBuilder.kt         # 测试模式出题 + 拼写判定
│     │  │  ├─ importer/WordFileImporter.kt # 词库文件解析（CSV / JSON，坏行只跳过不整份失败）
│     │  │  └─ dict/                       # 有道词典响应解析（Gson）+ 每日例句挑选（纯函数）
│     │  ├─ data/remote/                  # 在线词典：OkHttp 取数、Gson 缓存、缓存优先的仓库
│     │  ├─ notification/                 # WorkManager 每日提醒 + 通知三操作 + 权限降级
│     │  └─ ui/
│     │     ├─ common/                    # BasePlaceholderFragment、DebugWatermark（debug 学号水印）、DocumentTextReader、PronunciationPlayer
│     │     ├─ deck/                      # 词库列表：Fragment + ViewModel + Adapter
│     │     ├─ word/                      # 单词列表 / 单词详情（列表 → 详情，含测试入口）
│     │     ├─ review/                    # 复习：ViewModel 持有到期队列 + 三档反馈
│     │     ├─ quiz/                      # 测试模式：选择 / 拼写两种题型的 Fragment + ViewModel
│     │     ├─ stats/                     # 统计：Fragment + ViewModel + WeekChartView（自绘柱状图）
│     │     └─ mine/MineFragment.kt       # 我的：提醒开关、测试提醒、伴生模块状态
│     └─ res/
│        ├─ layout/                       # activity_main、fragment_*、item_deck、item_word
│        ├─ drawable/ic_notification.xml  # 通知栏小图标
│        ├─ navigation/nav_main.xml       # startDestination = deckListFragment
│        ├─ menu/menu_bottom_nav.xml      # 底部导航，item id 与目的地 id 一致
│        └─ values/strings.xml、themes.xml
│  └─ src/test/、src/androidTest/          # 纯 JVM 单测（61 个）+ 真机仪器化测试（9 个）
├─ companion/                    # 伴生模块（1 学分，Android Library）
│  ├─ README.md                  # 模块职责、依赖方向、接口契约
│  ├─ src/main/java/com/xucong/wordmemory/companion/CompanionBridge.kt
│  ├─ src/main/java/com/xucong/wordmemory/companion/widget/ReviewWidgetProvider.kt  # 桌面小组件（独立入口）
│  ├─ src/main/res/layout/widget_review.xml 等                                       # 小组件布局/背景/配置
│  └─ src/test/java/com/xucong/wordmemory/companion/CompanionBridgeTest.kt
├─ gradle/wrapper/               # Gradle 9.6.0 wrapper
├─ docs/                         # 需求、技术方案、测试记录、答辩材料
├─ README.md
├─ .gitignore
└─ .gitattributes
```

## 构建与运行

环境基线：

| 项 | 版本 |
| --- | --- |
| AGP | 9.4.0 |
| Gradle | 9.6.0（wrapper 已提交，无需本机装 Gradle） |
| compileSdk / targetSdk | 37 |
| minSdk | 24 |
| JDK | 17+（Android Studio 自带 JBR 即可） |
| Kotlin | AGP 9 **内置**，不额外应用 `org.jetbrains.kotlin.android` |
| Room | 2.8.5（`room-runtime` / `room-ktx` + KSP 编译器） |
| KSP | 2.2.10-2.0.2 |
| WorkManager | 2.12.0（每日提醒周期任务 + 延迟重发） |
| OkHttp | 5.5.1（在线词典 / 音频直链） |
| Gson | 2.15.0（词典 JSON 解析与缓存序列化） |
| JUnit | 4.13.2（纯 JVM 单元测试，不需要设备） |

命令行构建与测试：

```bash
./gradlew :app:assembleDebug        # 产物 app/build/outputs/apk/debug/app-debug.apk
./gradlew :app:testDebugUnitTest    # 纯 JVM 单元测试（61 个：SRS 11 + 统计 11 + 测试模式 6 + 导入 12 + 在线词典 21）
./gradlew :companion:testDebugUnitTest  # 伴生模块契约测试（5 个）
./gradlew test                      # 两个模块一起跑，共 66 个用例
./gradlew :app:installDebug         # 连接设备后直接安装
./gradlew :app:connectedDebugAndroidTest  # 真机仪器化测试（导入写入 3 + 联网 3 + 小组件读数 3）
```

用 Android Studio 打开根目录即可，首次同步需联网下载 AGP 与 androidx 依赖；
`local.properties`（SDK 路径）由 Android Studio 自动生成，已在 `.gitignore` 中忽略。

> **踩坑记录 1**：AGP 9 起内置 Kotlin 支持，若同时应用 `org.jetbrains.kotlin.android`
> 会报 `Cannot add extension with name 'kotlin'`。本仓库因此只在根 `build.gradle.kts`
> 声明 `com.android.application` / `com.android.library`，不再声明 Kotlin 插件。

> **踩坑记录 2**：内置 Kotlin 与 KSP 同时启用时，KSP 会报
> `Using kotlin.sourceSets DSL to add Kotlin sources is not allowed with built-in Kotlin`。
> 解决方式是在 `gradle.properties` 中显式设置 `android.disallowKotlinSourceSets=false`
> （KSP 尚未适配内置 Kotlin 的 sourceSets，属过渡期开关）。

> **踩坑记录 3**：复习页三档按钮一开始「看不见」。原因是卡片底边约束到了「显示答案」按钮上，
> 翻开答案时该按钮 `GONE`，卡片（带 `elevation`）一路铺到底部，把按钮行盖在了下层。
> 解决方式：把「显示答案 / 三档反馈」放进始终存在的 `FrameLayout`（`actionBar`），卡片锚到它，
> 两个按钮组在容器内切换可见性。教训是**不要拿会被隐藏的 View 当约束锚点**。

> **踩坑记录 4**：统计页的柱状图没有引 MPAndroidChart，而是自绘 `WeekChartView`（7 根柱不到 100 行）。
> 配色一开始用 `MaterialColors.getColor(this, com.google.android.material.R.attr.colorPrimary)`，
> 编译报 `Unresolved reference: colorPrimary` —— Material 主题属性在 `androidx.appcompat.R.attr` 下，
> 改为 `androidx.appcompat.R.attr.colorPrimary`。另外 `scaledDensity` 已废弃，
> 字号换算统一走 `TypedValue.applyDimension(COMPLEX_UNIT_SP, ...)`。

> **踩坑记录 5**：录屏水印没有塞进页面布局，而是挂到 `android.R.id.content` 这个 FrameLayout 上
> （`ui/common/DebugWatermark.kt`）：它不参与任何界面的 measure/布局，不会把按钮挤动，切 Fragment 也不会丢；
> `BuildConfig.DEBUG` 为假时直接 return，release 包没有残留。
> 另外验证时踩了个低级坑：日志 tag 是 `debug-watermark`（小写），拿 `DebugWatermark` 去 grep logcat 会一无所获——
> **先确认 tag 的字面量，再怀疑代码没执行**。

> **踩坑记录 6**：模拟器的应用跑在虚拟显示器（`mumuscreenNNN`）上，`adb exec-out screencap` 对那块屏
> 永远返回全黑（17878 字节），`screencap -d <SurfaceFlinger id>` 也一样；`uiautomator dump` 在应用被丢到
> 非主显示器时会报 `null root node`。能用的只有两种：抓模拟器窗口（PrintWindow，但窗口小于 2560 宽的虚拟屏、
> 右侧与底部会被裁掉），或者干脆**不靠截图验证**——本轮改用「12 个解析单测 + 3 个真机仪器化测试 + 直接查库」，
> 结论比截图更硬。`connectedDebugAndroidTest` 在本机模拟器上会因设备名含 ` - ` 生成空报告（`tests=0`、exit 1），
> 用 `adb shell am instrument -w -e class ...` 直接跑可以看到真实的 `OK (3 tests)`。

> **踩坑记录 7**：Gson 的 `JsonObject.getAsJsonObject(key)` 只在字段**确实是对象**时才有值。
> 道词典里 `ec.word[0].trs[].tr[].l.i` 是**数组**，`usphone` / `sentence` 是**字符串**，
> 一开始我统一用「取对象」的写法，结果全部静默取到 null，7 个用例变红却不报错——
> 表现为「解析出空内容」而不是抛异常。改用 `get(key)` 取原始 `JsonElement` 再按类型分支后通过。
> 教训：**解析第三方 JSON 时，先确认每个字段的真实类型，再决定取值函数**。

## 当前进度

| 课次 | 里程碑 | 状态 |
| --- | --- | --- |
| 1 | 选题 + 功能清单 + 建仓 | ✅ 2 次提交 |
| 2 | 技术方案 + 数据模型 | ✅ 见 `docs/02-技术方案.md` |
| 3 | 骨架 + 导航 + 基础 UI | ✅ 1 次提交（+ 1 次 .gitattributes） |
| 4 | 数据持久化（Room） | ✅ 3 次提交：实体/DAO/数据库 → 仓库层与种子数据 → 三级界面打通 |
| 5 | 自定义算法（SRS）+ 复习主流程 + 通知 | ✅ 4 次提交：调度算法与单测 → 复习页接入 → 按钮遮挡修复 → WorkManager 提醒 |
| 6 | 测试模式（选择/拼写）+ 统计页 | ✅ 2 次提交：统计页（今日进度/连续打卡/柱状图）→ 测试模式（选择 + 拼写） |
| 7 | 伴生模块骨架 + 权限降级打磨 | ✅ 2 次提交：伴生模块只读桥与通知设置引导 → debug 水印与文档 |
| 8 | 词库导入（CSV / JSON） | ✅ 3 次提交：解析层与事务写入 → 词库页接入 SAF 选文件 → 仪器化测试与文档 |
| 9 | 联网能力（在线例句 / 发音） | ✅ 4 次提交：在线词典数据层 → 详情页联网补充 → 每日例句 → 真机联网用例 |
| 10 | 结课收尾：伴生模块独立入口（桌面小组件）+ 产品化（版本记录、签名 release） | ✅ 3 次提交：小组件与只读统计出口 → 版本号/CHANGELOG/release 包 → 文档同步 |
| 11 | 录屏与答辩 | ⏳ 待做（两段录屏：主 App + 桌面小组件） |

提交节奏：按里程碑逐次提交（功能拆成「数据层 → 逻辑层 → UI 联调」多次），全周期需 **≥15 次有意义的提交**；当前 **40 余次**（main 分支 44 次、basic 分支 45 次），版本演进见 `CHANGELOG.md`。

## 发布与版本

- 版本号：`1.0.0`（versionCode 2），演进记录见 `CHANGELOG.md`。
- 结课签名包：`docs/release/wordmemory-b4-v1.0.0.apk`（V2 签名，证书 `CN=Xu Cong`）。
- 自己出包：仓库根放 `keystore.properties`（已在 `.gitignore` 中）即自动签名，缺省则按未签名构建。

## 提交规范

`feat:` 新功能 · `fix:` 修复 · `docs:` 文档 · `refactor:` 重构 · `test:` 测试 · `chore:` 构建/杂项

示例：`feat: 完成词库列表页与 Room 数据层`、`feat: 实现 SRS 调度算法与单元测试`、`docs: 补充数据库设计说明`

要求：一个功能拆成多次提交（UI → 逻辑 → 联调），全周期 ≥ 15 次有意义的提交，禁止 `update`、`111` 这类信息。

## 里程碑（对应 10 次实验课）

| 次 | 里程碑 | 现场检查点 |
| --- | --- | --- |
| 1 | 选题审核 + 功能清单 + 伴生模块设想 + 建仓首次提交 | 口头讲需求 |
| 2 | 原型图 + 技术选型 + 数据模型 | 出示设计图 |
| 3 | 主 App 骨架 + 导航 + 基础 UI | 当场运行空壳 |
| 4 | 核心功能①：数据持久化（Room） | 演示存 / 取 |
| 5 | 核心功能②：自定义算法（SRS 调度） | 演示真实调度结果 |
| 6 | 核心功能③ + 主流程整合（复习 / 测试串起来） | 演示主流程 |
| 7 | 权限、异常、空态 + 伴生模块立项与骨架 | 演示权限降级 + 模块骨架 |
| 8 | 伴生模块核心功能 + 主 App UI 打磨 | 演示模块读写主 App 数据 |
| 9 | 伴生模块完成 + 录屏 / 问答卷 / PPT | 收集异步包 |
| 10 | 正式提交 + 抽查答辩 | 面谈抽查 |
