# GameController 通信协议整理

## 文档目的

本文档整理这个仓库中实际使用到的网络通信协议、端口、消息格式和实现约束，便于开发、联调、部署和对接第三方工具。

整理依据主要来自以下位置：

- `README.md` 的 `Network Communication` 章节
- `game_controller_msgs/headers/RoboCupGameControlData.h`
- `game_controller_msgs/src/*`
- `game_controller_net/src/*`
- `game_controller_runtime/src/lib.rs`

## 总体说明

当前 GameController 的网络通信以 **UDP + IPv4** 为主。

虽然部分代码结构可以兼容 IPv6，但从仓库说明和当前实现来看，实际协议和典型运行方式仍以 IPv4 为核心，尤其是：

- 机器人控制消息
- 机器人状态回传
- 队伍通信消息
- 监控程序请求和转发

系统中主要有四类通信对象：

1. GameController
2. Robot Players（机器人球员）
3. Team Message Sender（队内通信）
4. Monitor Applications（监控工具，例如 TeamCommunicationMonitor / EventRecorder）

## 协议总览

| 通信类型 | 方向 | 传输方式 | 端口 | 格式 |
| --- | --- | --- | --- | --- |
| Control Message | GameController -> 机器人 | UDP Broadcast / UDP Unicast | `3838` | `RoboCupGameControlData` |
| Status Message | 机器人 -> GameController | UDP Unicast | `3939` | `RoboCupGameControlReturnData` |
| Team Message | 机器人/队伍 -> GameController | UDP Broadcast | `10000 + teamNumber` | 自定义负载，最大 512 字节 |
| Monitor Request | 监控程序 -> GameController | UDP Unicast | `3636` | 固定 5 字节 |
| Forwarded Status | GameController -> 监控程序 | UDP Unicast | `3940` | `4字节源IPv4 + 原始状态消息` |
| True Control Message | GameController -> 监控程序 | UDP Unicast | `3838` | `RoboCupGameControlData` 变体，头部不同 |

## 1. Control Message

### 作用

GameController 向机器人发送比赛控制状态。

机器人通过该消息获知：

- 比赛阶段
- 当前状态
- 哪支队伍开球
- 剩余时间
- 各队比分
- 球员处罚状态
- 消息预算等

### 传输方式

- 默认：UDP Broadcast
- 目标端口：`3838`

常量来源：

- `GAMECONTROLLER_DATA_PORT = 3838`
- `CONTROL_MESSAGE_PORT = 3838`

### 发送频率

根据 `game_controller_net/src/control_message_sender.rs`：

- 常规频率：`2 Hz`，即每 `500 ms` 发送一次
- 停表后临时加速：`5 Hz`，即每 `200 ms` 发送一次
- 快速发送持续 `5` 个包后恢复常规频率

### 广播地址

实际使用的目的地址来自运行时配置：

- 默认可发到所选网卡的广播地址
- 也可以配置为有限广播地址 `255.255.255.255`

### 数据结构

结构定义在：

- `game_controller_msgs/headers/RoboCupGameControlData.h`

Rust 序列化实现位于：

- `game_controller_msgs/src/control_message.rs`

### 协议头与版本

- 普通控制消息头：`RGme`
- 协议版本：`19`

### 面向监控程序时的特殊头

当消息发送给 monitor 应用时，二进制结构基本相同，但头部不再是 `RGme`，而是：

- `RGTD`

这一点由 `ControlMessage::from` 中的 `to_monitor` 分支决定。

### 主要字段

`RoboCupGameControlData` 的关键字段包括：

- `header[4]`
- `version`
- `packetNumber`
- `playersPerTeam`
- `competitionType`
- `stopped`
- `gamePhase`
- `state`
- `setPlay`
- `firstHalf`
- `kickingTeam`
- `secsRemaining`
- `secondaryTime`
- `teams[2]`

### TeamInfo 字段

每支队伍包含：

- `teamNumber`
- `fieldPlayerColour`
- `goalkeeperColour`
- `goalkeeper`
- `score`
- `penaltyShot`
- `singleShots`
- `messageBudget`
- `players[MAX_NUM_PLAYERS]`

### RobotInfo 字段

每名球员包含：

- `penalty`
- `secsTillUnpenalised`
- `warnings`
- `cautions`

### 颜色枚举

协议中定义了以下颜色编号：

- `TEAM_BLUE = 0`
- `TEAM_RED = 1`
- `TEAM_YELLOW = 2`
- `TEAM_BLACK = 3`
- `TEAM_WHITE = 4`
- `TEAM_GREEN = 5`
- `TEAM_ORANGE = 6`
- `TEAM_PURPLE = 7`
- `TEAM_BROWN = 8`
- `TEAM_GRAY = 9`

### 比赛阶段枚举

- `GAME_PHASE_NORMAL = 0`
- `GAME_PHASE_PENALTY_SHOOT_OUT = 1`
- `GAME_PHASE_EXTRA_TIME = 2`
- `GAME_PHASE_TIMEOUT = 3`

### 状态枚举

- `STATE_INITIAL = 0`
- `STATE_READY = 1`
- `STATE_SET = 2`
- `STATE_PLAYING = 3`
- `STATE_FINISHED = 4`

### Set Play 枚举

- `SET_PLAY_NONE = 0`
- `SET_PLAY_DIRECT_FREE_KICK = 1`
- `SET_PLAY_INDIRECT_FREE_KICK = 2`
- `SET_PLAY_PENALTY_KICK = 3`
- `SET_PLAY_THROW_IN = 4`
- `SET_PLAY_GOAL_KICK = 5`
- `SET_PLAY_CORNER_KICK = 6`

### 实现说明

Rust 侧构建消息时做了这些映射：

- 内部 `Color` -> 协议颜色编号
- 内部 `Phase/State/SetPlay` -> 协议枚举
- 内部 `Penalty` -> 协议处罚编号
- 内部 `SideMapping` 决定消息中两支队伍的排列顺序

此外，README 说明对机器人发送的控制消息不总是“真实状态”：

- 某些切换到 `playing` 的场景下，会继续短时间维持旧状态
- 监控程序收到的 true control message 才是“真实状态”

## 2. Status Message

### 作用

机器人向 GameController 回传自身状态。

### 传输方式

- UDP Unicast
- 端口：`3939`

常量来源：

- `GAMECONTROLLER_RETURN_PORT = 3939`
- `STATUS_MESSAGE_PORT = 3939`

### 数据结构

结构定义在：

- `game_controller_msgs/headers/RoboCupGameControlData.h`

对应结构体：

- `RoboCupGameControlReturnData`

Rust 解析实现位于：

- `game_controller_msgs/src/status_message.rs`

### 协议头与版本

- Header：`RGrt`
- Version：`4`

### 主要字段

- `header[4]`
- `version`
- `playerNum`
- `teamNum`
- `fallen`
- `pose[3]`
- `ballAge`
- `ball[2]`

字段含义：

- `playerNum`：球员编号，范围 `1..=MAX_NUM_PLAYERS`
- `teamNum`：队伍编号
- `fallen`：是否倒地
- `pose`：机器人位姿 `[x, y, theta]`
- `ballAge`：距上次看到球的时间
- `ball`：球相对机器人位置 `[x, y]`

### Rust 侧校验

`StatusMessage::try_from(Bytes)` 会进行基础合法性校验：

- 长度必须正确
- Header 必须为 `RGrt`
- Version 必须为 `4`
- `playerNum` 必须在合法范围内
- `fallen` 只能为 `0` 或 `1`
- `pose` 不能包含 `NaN`
- `ballAge` 不能是 `NaN`
- `ball` 不能包含 `NaN`

### 频率要求

README 中说明机器人应以如下频率发送状态消息：

- 不低于 `0.5 Hz`
- 不高于 `2 Hz`

### 实现用途

运行时收到状态消息后会：

1. 记录日志
2. 将其作为球员在线状态依据
3. 向已注册的 monitor 主机转发原始状态消息
4. 若发送方之前注册过 monitor，则取消其 monitor 身份

## 3. Team Message

### 作用

机器人之间或队伍内部使用的通信消息，GameController 只负责接收、计数和判定是否合法。

### 传输方式

- UDP Broadcast
- 端口：`10000 + teamNumber`

常量来源：

- `TEAM_MESSAGE_PORT_BASE = 10000`

例如：

- 队伍编号为 `1` 时，端口为 `10001`
- 队伍编号为 `15` 时，端口为 `10015`

### 数据格式

Team Message 的 payload 在这个仓库里 **不做协议层定义**，属于任意二进制内容。

约束只有：

- 最大长度：`512` 字节

常量来源：

- `TEAM_MESSAGE_MAX_SIZE = 512`

### 运行时行为

`TeamMessageReceiver` 按队伍分别监听对应端口，并将数据包装为：

- `host`
- `team`
- `data`
- `too_long`

然后交给上层逻辑处理。

### 业务含义

README 说明：

- 在 `Ready`、`Set`、`Playing` 状态下会统计 team message
- penalty shoot-out 期间不计数
- 消息过长或超出预算会触发非法通信处理
- 发生非法通信后，比分和消息计数会改变显示状态

### Multicast 支持

`TeamMessageReceiver` 支持可选的 multicast 监听，用于仿真环境：

- IPv4 组播地址：`239.0.0.1`

README 明确说明：

- 这个选项只适用于 simulated games
- 不应在真实比赛中使用

## 4. Monitor Request

### 作用

监控程序通过该消息向 GameController 注册，表示希望接收真实比赛状态和转发的机器人状态消息。

### 传输方式

- UDP Unicast
- 端口：`3636`

常量来源：

- `MONITOR_REQUEST_PORT = 3636`

### 数据长度

- 固定长度：`5` 字节

常量来源：

- `MONITOR_REQUEST_SIZE = 5`

### 协议格式

Rust 解析逻辑定义在：

- `game_controller_msgs/src/monitor_request.rs`

格式为：

- 前 4 字节：Header = `RGTr`
- 第 5 字节：Version = `0`

如果不满足上述条件，则请求无效。

### 运行时限制

GameController 不会无条件接收 monitor 请求。

根据运行时实现：

- 如果某个主机已经发送过状态消息，则视为机器人，不再接受其 monitor 请求
- 如果某个主机先前注册为 monitor，之后又发送状态消息，则其 monitor 资格会被移除

该规则的目的是：

- 防止机器人获取“真实状态”数据

## 5. Forwarded Status Message

### 作用

GameController 将收到的机器人状态消息转发给 monitor 应用。

### 传输方式

- UDP Unicast
- 端口：`3940`

常量来源：

- `STATUS_MESSAGE_FORWARD_PORT = STATUS_MESSAGE_PORT + 1 = 3940`

### 数据格式

并不是直接发送原始状态消息，而是：

- `4字节发送方IPv4地址`
- `原始状态消息payload`

即：

`forwarded = source_ipv4_octets + original_status_message`

### 说明

- 当前实现只明确支持 IPv4 源地址转发
- IPv6 转发处仍是 `todo!`
- 转发时不重新校验 payload

README 也明确指出：

- forwarded payload 没有经过验证

## 6. True Control Message for Monitor

### 作用

monitor 应用会收到“真实比赛状态”的控制消息，而非机器人收到的那种可能存在短暂延迟语义的控制消息。

### 传输方式

- UDP Unicast
- 端口：`3838`

也就是说，端口与普通 control message 相同，但接收对象不同。

### 数据格式差异

结构主体仍然是 `RoboCupGameControlData`，但头部改为：

- `RGTD`

这是区分 monitor 版控制消息与普通机器人控制消息的关键。

### 注册方式

只有先成功发送 `Monitor Request` 的主机，才会被纳入 true control message 的发送列表。

## 7. 端口与常量汇总

| 名称 | 值 | 说明 |
| --- | --- | --- |
| `CONTROL_MESSAGE_PORT` | `3838` | 控制消息发送端口 |
| `STATUS_MESSAGE_PORT` | `3939` | 机器人状态消息接收端口 |
| `STATUS_MESSAGE_FORWARD_PORT` | `3940` | 状态转发给 monitor 的端口 |
| `MONITOR_REQUEST_PORT` | `3636` | monitor 注册请求端口 |
| `TEAM_MESSAGE_PORT_BASE` | `10000` | 队伍通信端口基数 |
| `TEAM_MESSAGE_MAX_SIZE` | `512` | 队伍通信最大长度 |
| `MONITOR_REQUEST_SIZE` | `5` | monitor 请求固定长度 |

## 8. 序列化与字节序

从 `control_message.rs` 和 `status_message.rs` 可以看出：

- 整体是手工按字段顺序编码/解码
- 整数和浮点数使用 **little-endian**

具体体现在：

- `put_i16_le`
- `put_u16_le`
- `get_f32_le`

因此，对接第三方客户端时应按小端序解释这些字段。

## 9. Windows 平台上的一个实现细节

在 `game_controller_net/src/workaround.rs` 中，仓库对 Windows 上的 UDP 行为做了兼容处理：

- 如果收到的 UDP 报文长度超过缓冲区，Windows 会报 `WSAEMSGSIZE`
- 此时包装函数会返回“缓冲区长度 + 本地地址”

这意味着：

- 对于超长 UDP 报文，Windows 下记录到的来源地址不可靠
- 该行为主要影响 overlong team/status/monitor 报文的来源识别

## 10. 防火墙与部署要求

README 明确指出，用户需要确保以下通信通道未被防火墙阻挡：

- `3636/udp`
- `3838/udp`
- `3939/udp`
- `3940/udp`
- `10000 + teamNumber/udp`

同时，GameController 运行时依赖一个明确选中的网络接口：

- 控制消息一般从该网卡发出
- 状态消息一般绑定在该本地地址上接收
- monitor request 和 team message 的接收更偏向“任意地址进入”

## 11. 一句话理解整个通信模型

可以把整个系统理解为以下数据流：

1. GameController 周期性广播控制消息给机器人
2. 机器人通过状态回传向 GameController 报告自身状态
3. 队伍通过 team message 进行队内通信，GameController 只做接收与监管
4. monitor 工具先发送注册请求
5. GameController 再把真实控制状态和机器人状态转发给 monitor

## 12. 建议的后续补充

如果你后续希望把这个文档继续完善，下一步最值得补的是：

- 每种协议的二进制字段偏移表
- `RoboCupGameControlData` 的完整字段长度表
- `RoboCupGameControlReturnData` 的完整字段长度表
- 一份 Wireshark 抓包对照说明
- 一份第三方对接示例（Rust / Python / C++）
