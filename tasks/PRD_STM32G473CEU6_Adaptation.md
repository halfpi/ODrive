# 产品需求文档 (PRD)

## 项目名称：ODrive 固件适配 STM32G473CEU6 硬件平台

**版本：** 1.0  
**日期：** 2026-04-25  
**作者：** Steven  
**状态：** 草稿

---

## 1. 概述

### 1.1 项目背景

当前 ODrive 固件基于 STM32F405 微控制器和 DRV8301 门极驱动器设计，支持双轴电机控制。现需要将固件适配到新的硬件平台，该平台采用 STM32G473CEU6 微控制器、DRV8316CR 驱动器、KTM5910 磁编码器，用于单轴无刷电机控制。

### 1.2 项目目标

1. 将 ODrive 固件从 STM32F4 平台迁移到 STM32G4 平台
2. 适配 DRV8316CR 三相 PWM 驱动器
3. 集成 KTM5910 24-bit 磁编码器驱动
4. 保持 ODrive 核心控制算法和通信协议不变
5. 确保代码可维护性和可扩展性

---

## 2. 硬件规格

### 2.1 微控制器 (MCU)

| 参数 | 规格 |
|------|------|
| 型号 | STM32G473CEU6 |
| 内核 | ARM Cortex-M4F |
| 主频 | 170 MHz |
| Flash | 512 KB |
| RAM | 128 KB |
| 封装 | UFQFPN-48 |
| 温度范围 | -40°C ~ 85°C |

### 2.2 引脚映射

#### 2.2.1 PWM 输出 (TIM1, FOC 驱动)

| 引脚 | 功能 | 说明 | AF |
|------|------|------|-----|
| PA8 | TIM1_CH1 | U 相上管 PWM | AF6 |
| PA9 | TIM1_CH2 | V 相上管 PWM | AF6 |
| PA10 | TIM1_CH3 | W 相上管 PWM | AF6 |
| PA12 | TIM1_CH2N | V 相下管 (互补) | AF6 |
| PB13 | TIM1_CH1N | U 相下管 (互补) | AF6 |
| PB15 | TIM1_CH3N | W 相下管 (互补) | AF2 |

#### 2.2.2 磁编码器 KTM5910 (SPI3)

| 引脚 | 功能 | 说明 |
|------|------|------|
| PB6 | SPI3_CS | 片选 (软件控制) |
| PC10 | SPI3_SCK | 时钟 |
| PC11 | SPI3_MISO | 主机入 |
| PB5 | SPI3_MOSI | 主机出 |

#### 2.2.3 电流/电压采样 (ADC)

| 引脚 | ADC 通道 | 功能 |
|------|----------|------|
| PA0 | ADC1_IN1 | SOA (A 相电流) |
| PA1 | ADC2_IN2 | SOB (B 相电流) |
| PA2 | ADC1_IN3 | SOC (C 相电流，备用) |
| PA3 | ADC1_IN4 | V_BAT (电池电压) |
| PB0 | ADC1_IN15 | NTC_MOTOR (电机温度) |
| PB1 | ADC1_IN12 | NTC_MOS (MOS 温度) |

#### 2.2.4 驱动器控制

| 引脚 | 功能 | 方向 | 说明 |
|------|------|------|------|
| PC13 | DRVOFF | 输出 | 高电平关闭驱动 |
| PB12 | nFAULT | 输入 | 低电平表示故障 |
| PB14 | nSLEEP | 输出 | 低电平睡眠模式 |

#### 2.2.5 通信接口

| 引脚 | 功能 | 说明 |
|------|------|------|
| PB10 | USART3_TX | 串口发送 |
| PB11 | USART3_RX | 串口接收 |
| PB3 | FDCAN3_RX | CAN 接收 |
| PB4 | FDCAN3_TX | CAN 发送 |

#### 2.2.6 LED

| 引脚 | 功能 | 说明 |
|------|------|------|
| PC15 | LED | 指示灯 (GPIO 输出) |

### 2.3 驱动器规格 (DRV8316CR)

| 参数 | 规格 |
|------|------|
| 型号 | DRV8316CR |
| 工作电压 | 4.5V - 60V |
| 连续电流 | 8A (峰值 12A) |
| 死区时间 | 典型 500ns |
| 电流检测增益 | 0.15 V/A |
| 接口 | 三相 PWM (硬件死区) |

### 2.4 编码器规格 (KTM5910)

| 参数 | 规格 |
|------|------|
| 型号 | KTM5910 |
| 分辨率 | 24-bit (可配置 16-bit) |
| 接口 | SPI Mode 0 |
| 最大频率 | 36 MHz |
| CRC 校验 | 支持 |

### 2.5 电机参数

| 参数 | 默认值 |
|------|--------|
| 极对数 | 10 |
| 母线电压 | 24V (默认) |
| 电流检测增益 | 0.15 V/A |

---

## 3. 功能需求

### 3.1 核心功能 (P0 - 必须实现)

#### 3.1.1 MCU 平台迁移

| ID | 需求描述 | 验收标准 |
|----|----------|----------|
| MCU-001 | 创建 STM32G473CE 板级支持包 | 新建 Board/STM32G473CE 目录，包含所有 HAL 初始化代码 |
| MCU-002 | 配置系统时钟为 170MHz | 使用 HSI + PLL，系统时钟稳定在 170MHz |
| MCU-003 | 配置 TIM1 为中心对齐 PWM 模式 | PWM 频率 22kHz，死区 500ns，三相互补输出 |
| MCU-004 | 配置双 ADC 同步采样 | ADC1/ADC2 注入通道由 TIM1 TRGO 触发 |
| MCU-005 | 配置 SPI3 用于编码器通信 | SPI Mode 0，时钟 21.25MHz |
| MCU-006 | 配置 DMA 用于 ADC 和 SPI | ADC2 使用 DMA，SPI 使用 DMA |

#### 3.1.2 驱动器适配 (DRV8316CR)

| ID | 需求描述 | 验收标准 |
|----|----------|----------|
| DRV-001 | 实现 DRV8316CR 驱动类 | 创建 Drivers/DRV8316 目录，实现初始化、故障检测 |
| DRV-002 | 实现 GPIO 控制接口 | DRVOFF、nSLEEP、nFAULT 引脚控制 |
| DRV-003 | 实现电流采样接口 | 使用片上电流放大器，增益 0.15V/A |
| DRV-004 | 实现故障检测和处理 | 检测 nFAULT 信号，上报故障类型 |

#### 3.1.3 编码器适配 (KTM5910)

| ID | 需求描述 | 验收标准 |
|----|----------|----------|
| ENC-001 | 移植 KTM5910 驱动代码 | 从参考项目移植 ktm5910.c/h |
| ENC-002 | 集成到 ODrive Encoder 类 | 支持 MODE_SPI_ABS 模式 |
| ENC-003 | 实现 16-bit 角度读取 | get_angle_primitive() 返回 0-65535 |
| ENC-004 | 实现 CRC 校验 | 可选开启，验证数据完整性 |
| ENC-005 | 实现零点校准 | 支持写入 F.OFS 寄存器 |

#### 3.1.4 电流采样

| ID | 需求描述 | 验收标准 |
|----|----------|----------|
| CUR-001 | 实现双 ADC 同步注入采样 | ADC1 采样 A 相，ADC2 采样 B 相 |
| CUR-002 | 实现 ADC 中断处理 | 注入转换完成中断，触发电流环计算 |
| CUR-003 | 实现电流校准 | 偏置校准，增益校准 |
| CUR-004 | 实现母线电压采样 | 规则通道采样 V_BAT |

#### 3.1.5 FOC 控制

| ID | 需求描述 | 验收标准 |
|----|----------|----------|
| FOC-001 | 适配现有 FOC 算法 | 保持 MotorControl 模块不变，仅适配硬件接口 |
| FOC-002 | 实现电流环控制 | 电流环频率 11kHz (PWM/2) |
| FOC-003 | 实现速度环控制 | 速度环频率可配置 |
| FOC-004 | 实现位置环控制 | 位置环频率可配置 |

#### 3.1.6 通信接口

| ID | 需求描述 | 验收标准 |
|----|----------|----------|
| COM-001 | 实现 UART3 通信 | 支持 ODrive ASCII 协议 |
| COM-002 | 实现 FDCAN3 通信 | 支持 CAN 总线控制 |
| COM-003 | 保留 USB CDC 接口 (可选) | 如有 USB 硬件则支持 |

### 3.2 扩展功能 (P1 - 应该实现)

| ID | 需求描述 | 验收标准 |
|----|----------|----------|
| EXT-001 | 实现电机温度保护 | NTC_MOTOR 采样，过温保护 |
| EXT-002 | 实现 MOS 温度保护 | NTC_MOS 采样，过温保护 |
| EXT-003 | 实现参数持久化 | Flash 存储配置参数 |
| EXT-004 | 实现固件升级 | 支持 UART/OTA 升级 |

### 3.3 优化功能 (P2 - 可以实现)

| ID | 需求描述 | 验收标准 |
|----|----------|----------|
| OPT-001 | 使用 STM32G4 CORDIC 加速 | 硬件三角函数计算 |
| OPT-002 | 使用 FMAC 加速滤波 | 硬件滤波器 |
| OPT-003 | 实现低功耗模式 | 待机时进入低功耗 |

---

## 4. 技术架构

### 4.1 目录结构

```
Firmware/
├── Board/
│   ├── v3/                          # 现有 ODrive v3 板
│   └── STM32G473CE/                 # 新增：STM32G473CE 板
│       ├── Inc/
│       │   ├── board.h              # 板级配置头文件
│       │   ├── main.h               # 引脚定义
│       │   ├── stm32g4xx_hal_conf.h # HAL 配置
│       │   ├── FreeRTOSConfig.h     # FreeRTOS 配置
│       │   └── ...
│       ├── Src/
│       │   ├── board.cpp            # 板级初始化
│       │   ├── main.c               # 主函数
│       │   ├── tim.c                # TIM1 PWM 配置
│       │   ├── adc.c                # ADC 配置
│       │   ├── spi.c                # SPI3 配置
│       │   ├── gpio.c               # GPIO 配置
│       │   ├── dma.c                # DMA 配置
│       │   └── ...
│       ├── Drivers/                 # STM32G4 HAL 驱动
│       ├── CMakeLists.txt           # CMake 构建配置
│       └── STM32G473CEU6.ld         # 链接脚本
├── Drivers/
│   ├── DRV8301/                     # 现有 DRV8301 驱动
│   ├── DRV8316/                     # 新增：DRV8316CR 驱动
│   │   ├── drv8316.hpp
│   │   └── drv8316.cpp
│   ├── KTM5910/                     # 新增：KTM5910 编码器驱动
│   │   ├── ktm5910.h
│   │   └── ktm5910.c
│   └── STM32/                       # STM32 通用驱动
├── MotorControl/                    # 电机控制算法 (保持不变)
│   ├── motor.cpp
│   ├── motor.hpp
│   ├── encoder.cpp
│   ├── encoder.hpp
│   └── ...
└── ThirdParty/
    └── STM32G4xx_HAL_Driver/        # STM32G4 HAL 库
```

### 4.2 软件架构

```
┌─────────────────────────────────────────────────────────────┐
│                    Application Layer                         │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │  ODrive API │  │  ASCII Cmd  │  │  CAN Protocol       │  │
│  └─────────────┘  └─────────────┘  └─────────────────────┘  │
├─────────────────────────────────────────────────────────────┤
│                   Motor Control Layer                        │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │   Axis      │  │  Controller │  │  Sensorless Est.    │  │
│  ├─────────────┼──┼─────────────┼──┼─────────────────────┤  │
│  │   Motor     │  │  Encoder    │  │  Thermistor         │  │
│  └─────────────┘  └─────────────┘  └─────────────────────┘  │
├─────────────────────────────────────────────────────────────┤
│                     Driver Layer                             │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │  DRV8316    │  │  KTM5910    │  │  STM32 GPIO/SPI     │  │
│  │  Gate Driver│  │  Encoder    │  │  Timer/ADC/DMA      │  │
│  └─────────────┘  └─────────────┘  └─────────────────────┘  │
├─────────────────────────────────────────────────────────────┤
│                     HAL Layer                                │
│  ┌─────────────────────────────────────────────────────────┐│
│  │              STM32G4 HAL Driver                         ││
│  └─────────────────────────────────────────────────────────┘│
├─────────────────────────────────────────────────────────────┤
│                     Hardware                                 │
│  ┌───────────┐  ┌───────────┐  ┌───────────┐  ┌──────────┐ │
│  │STM32G473CE│  │ DRV8316CR │  │  KTM5910  │  │   PMSM   │ │
│  └───────────┘  └───────────┘  └───────────┘  └──────────┘ │
└─────────────────────────────────────────────────────────────┘
```

### 4.3 关键配置参数

```c
// main.h - 系统配置
#define MOTOR_TIM_PWM_FREQUENCY   22000       // PWM 频率 22kHz
#define MOTOR_TIM_CLOCK_HZ        170000000   // TIM1 时钟 170MHz
#define MOTOR_TIM_PERIOD_VALUE    (MOTOR_TIM_CLOCK_HZ / MOTOR_TIM_PWM_FREQUENCY / 2)  // 中心对齐

// 死区配置
#define DRV8316_DEADTIME_NS       500         // DRV8316 典型死区 500ns
#define TIM_1_8_DEADTIME_CLOCKS   85          // (85+1)/170MHz ≈ 506ns

// 电流采样
#define CURRENT_MEAS_HZ           (MOTOR_TIM_PWM_FREQUENCY / 2)  // 11kHz

// board_config.h - 硬件参数
#define POLE_PAIRS                10          // 电机极对数
#define PHASE_CURRENT_OPAMP_GAIN  (0.15f)     // 电流增益 0.15V/A
#define VBUS_S_DIVIDER_RATIO      ((100.0f + 10.0f) / 10.0f)  // 母线分压比
#define VBUS_DEFAULT_VOLTS        (24.0f)     // 默认母线电压
#define ADC_REF_VOLTAGE           3.284f      // ADC 参考电压

// 编码器
#define KTM5910_CPR               65536       // 16-bit 模式
```

---

## 5. 实施计划

### 5.1 阶段一：基础平台搭建 (预计 3 天)

| 任务 | 描述 | 产出 |
|------|------|------|
| 1.1 | 创建 Board/STM32G473CE 目录结构 | 目录框架 |
| 1.2 | 配置 STM32CubeMX 生成初始化代码 | main.c, tim.c, adc.c, spi.c, gpio.c |
| 1.3 | 配置 CMake 构建系统 | CMakeLists.txt |
| 1.4 | 移植 FreeRTOS | FreeRTOSConfig.h, freertos.c |
| 1.5 | 验证系统时钟和 LED 闪烁 | 基础运行验证 |

### 5.2 阶段二：驱动层开发 (预计 4 天)

| 任务 | 描述 | 产出 |
|------|------|------|
| 2.1 | 实现 DRV8316CR 驱动类 | drv8316.hpp/cpp |
| 2.2 | 移植 KTM5910 编码器驱动 | ktm5910.h/c |
| 2.3 | 实现 ADC 双通道同步采样 | adc.c 修改 |
| 2.4 | 实现 TIM1 PWM 输出 | tim.c 修改 |
| 2.5 | 验证各驱动独立功能 | 单元测试 |

### 5.3 阶段三：控制层集成 (预计 3 天)

| 任务 | 描述 | 产出 |
|------|------|------|
| 3.1 | 实现 board.cpp 板级初始化 | board.cpp |
| 3.2 | 集成 MotorControl 模块 | 编译通过 |
| 3.3 | 实现 Encoder 接口适配 | encoder.cpp 修改 |
| 3.4 | 实现电流采样回调 | pwm_adc_cb |
| 3.5 | 验证 FOC 开环控制 | 电机转动 |

### 5.4 阶段四：通信与调试 (预计 2 天)

| 任务 | 描述 | 产出 |
|------|------|------|
| 4.1 | 实现 UART3 通信 | usart.c |
| 4.2 | 实现 FDCAN3 通信 | fdcan.c |
| 4.3 | 集成 ODrive ASCII 协议 | 命令响应 |
| 4.4 | 系统联调 | 完整功能 |

### 5.5 阶段五：测试与优化 (预计 2 天)

| 任务 | 描述 | 产出 |
|------|------|------|
| 5.1 | 功能测试 | 测试报告 |
| 5.2 | 性能优化 | 优化记录 |
| 5.3 | 文档编写 | 使用文档 |
| 5.4 | 代码审查 | 审查记录 |

---

## 6. 风险与对策

| 风险 | 影响 | 概率 | 对策 |
|------|------|------|------|
| STM32G4 HAL 与 F4 差异大 | 高 | 中 | 参考 STM32G4 官方示例代码 |
| DRV8316 与 DRV8301 接口差异 | 中 | 中 | 封装统一接口，隔离差异 |
| KTM5910 SPI 协议复杂 | 中 | 低 | 参考项目已有实现 |
| ADC 同步采样时序问题 | 高 | 中 | 使用示波器验证触发时序 |
| 电流环带宽不足 | 高 | 低 | 优化中断处理，使用 DMA |

---

## 7. 验收标准

### 7.1 功能验收

- [ ] 系统正常启动，LED 闪烁
- [ ] 编码器角度读取正确
- [ ] 电流采样数据正确
- [ ] 电机可以开环转动
- [ ] 电机可以闭环控制 (电流/速度/位置)
- [ ] UART 命令响应正确
- [ ] CAN 通信正常

### 7.2 性能验收

- [ ] PWM 频率稳定在 22kHz
- [ ] 电流环频率稳定在 11kHz
- [ ] 电流采样精度 < 5%
- [ ] 编码器读取延迟 < 50us
- [ ] 控制周期抖动 < 5us

### 7.3 代码质量

- [ ] 编译无警告
- [ ] 代码符合 ODrive 编码规范
- [ ] 关键函数有注释
- [ ] 无内存泄漏

---

## 8. 参考资料

1. STM32G473xx 数据手册 (DS12549)
2. STM32G4xx HAL 驱动用户手册 (UM1785)
3. DRV8316CR 数据手册 (SLVAF84)
4. KTM5910 数据手册 (Conntek)
5. ODrive 固件源码 (https://github.com/odriverobotics/ODrive)
6. 参考项目代码: /home/pi/work/MotorControl/code/ODrive_Steven/
7. 硬件原理图: /home/pi/work/MotorControl/hardware/STM32G473CEU6_board/

---

## 9. 附录

### 9.1 关键代码示例

#### TIM1 PWM 初始化 (tim.c)

```c
void MX_TIM1_Init(void)
{
  TIM_MasterConfigTypeDef sMasterConfig = {0};
  TIM_OC_InitTypeDef sConfigOC = {0};
  TIM_BreakDeadTimeConfigTypeDef sBreakDeadTimeConfig = {0};

  htim1.Instance = TIM1;
  htim1.Init.Prescaler = 0;
  htim1.Init.CounterMode = TIM_COUNTERMODE_CENTERALIGNED3;
  htim1.Init.Period = MOTOR_TIM_PERIOD_VALUE;
  htim1.Init.ClockDivision = TIM_CLOCKDIVISION_DIV1;
  htim1.Init.RepetitionCounter = 0;
  htim1.Init.AutoReloadPreload = TIM_AUTORELOAD_PRELOAD_ENABLE;
  HAL_TIM_PWM_Init(&htim1);

  sMasterConfig.MasterOutputTrigger = TIM_TRGO_UPDATE;
  sMasterConfig.MasterOutputTrigger2 = TIM_TRGO2_UPDATE;
  HAL_TIMEx_MasterConfigSynchronization(&htim1, &sMasterConfig);

  // 配置三路 PWM 输出
  sConfigOC.OCMode = TIM_OCMODE_PWM1;
  sConfigOC.OCPolarity = TIM_OCPOLARITY_HIGH;
  sConfigOC.OCNPolarity = TIM_OCNPOLARITY_HIGH;
  sConfigOC.OCFastMode = TIM_OCFAST_DISABLE;
  sConfigOC.OCIdleState = TIM_OCIDLESTATE_RESET;
  sConfigOC.OCNIdleState = TIM_OCNIDLESTATE_RESET;
  
  HAL_TIM_PWM_ConfigChannel(&htim1, &sConfigOC, TIM_CHANNEL_1);
  HAL_TIM_PWM_ConfigChannel(&htim1, &sConfigOC, TIM_CHANNEL_2);
  HAL_TIM_PWM_ConfigChannel(&htim1, &sConfigOC, TIM_CHANNEL_3);

  // 死区配置: 500ns
  sBreakDeadTimeConfig.DeadTime = TIM_1_8_DEADTIME_CLOCKS;  // 85
  HAL_TIMEx_ConfigBreakDeadTime(&htim1, &sBreakDeadTimeConfig);
}
```

#### ADC 双通道同步采样 (adc.c)

```c
void MX_ADC1_Init(void)
{
  ADC_InjectionConfTypeDef sConfigInjected = {0};

  hadc1.Instance = ADC1;
  hadc1.Init.ClockPrescaler = ADC_CLOCK_SYNC_PCLK_DIV4;
  hadc1.Init.Resolution = ADC_RESOLUTION_12B;
  // ... 其他配置

  // 注入通道: ADC1_IN1 (PA0) SOA/A相电流
  sConfigInjected.InjectedChannel = ADC_CHANNEL_1;
  sConfigInjected.InjectedRank = ADC_INJECTED_RANK_1;
  sConfigInjected.InjectedSamplingTime = ADC_SAMPLETIME_2CYCLES_5;
  sConfigInjected.ExternalTrigInjecConv = ADC_EXTERNALTRIGINJEC_T1_TRGO;
  sConfigInjected.ExternalTrigInjecConvEdge = ADC_EXTERNALTRIGINJECCONV_EDGE_RISING;
  HAL_ADCEx_InjectedConfigChannel(&hadc1, &sConfigInjected);
}

void MX_ADC2_Init(void)
{
  // 类似配置 ADC2_IN2 (PA1) SOB/B相电流
  sConfigInjected.InjectedChannel = ADC_CHANNEL_2;
  sConfigInjected.ExternalTrigInjecConv = ADC_EXTERNALTRIGINJEC_T1_TRGO;
  // ...
}
```

#### board_config.h 硬件配置

```c
#define POLE_PAIRS 10
#define PHASE_CURRENT_OPAMP_GAIN (0.15f)
#define PHASE_CURRENT_REV_GAIN (1.0f / PHASE_CURRENT_OPAMP_GAIN)
#define VBUS_S_DIVIDER_RATIO ((100.0f + 10.0f) / 10.0f)
#define VBUS_DEFAULT_VOLTS (24.0f)
#define ADC_REF_VOLTAGE 3.284f

// Gate Driver 配置
#define SHDN_Pin       GPIO_PIN_14
#define SHDN_GPIO_Port GPIOB
#define EN_GATE_Pin       GPIO_PIN_13
#define EN_GATE_GPIO_Port GPIOC
```

---

**文档结束**
