# GameController 通信协议附录

## 文档说明

本文档补充以下内容：

- 每种协议的二进制字段偏移表
- `RoboCupGameControlData` 的完整字段长度表
- `RoboCupGameControlReturnData` 的完整字段长度表
- 第三方对接示例：Python / C++

主文档见：

- [COMMUNICATION_PROTOCOLS.md](/d:/Deskpot/GameController/COMMUNICATION_PROTOCOLS.md:1)

## 1. 二进制协议快速总表

| 协议 | Header | Version | 长度 | 端口 | 方向 |
| --- | --- | --- | --- | --- | --- |
| 普通控制消息 | `RGme` | `19` | `198` 字节 | `3838/udp` | GameController -> Robot |
| 监控控制消息 | `RGTD` | `19` | `198` 字节 | `3838/udp` | GameController -> Monitor |
| 状态回传消息 | `RGrt` | `4` | `32` 字节 | `3939/udp` | Robot -> GameController |
| Monitor Request | `RGTr` | `0` | `5` 字节 | `3636/udp` | Monitor -> GameController |
| Forwarded Status | 无固定头 | 无 | `4 + 32 = 36` 字节 | `3940/udp` | GameController -> Monitor |
| Team Message | 无固定头 | 无 | `<= 512` 字节 | `10000 + teamNumber` | Team -> GameController |

## 2. Control Message 长度与偏移

控制消息结构对应：

- `struct RoboCupGameControlData`

总长度可以根据仓库头文件与 Rust 序列化实现计算为：

- `18 + 2 * 90 = 198` 字节

其中：

- 消息头部固定区域：`18` 字节
- 每个 `TeamInfo`：`90` 字节
- 两支队伍共 `180` 字节

## 3. RoboCupGameControlData 顶层字段偏移表

| 偏移 | 长度 | 类型 | 字段 | 说明 |
| --- | --- | --- | --- | --- |
| `0` | `4` | `char[4]` | `header` | `RGme` 或 `RGTD` |
| `4` | `1` | `uint8` | `version` | `19` |
| `5` | `1` | `uint8` | `packetNumber` | 包序号，循环递增 |
| `6` | `1` | `uint8` | `playersPerTeam` | 每队场上人数 |
| `7` | `1` | `uint8` | `competitionType` | 比赛组别 |
| `8` | `1` | `uint8` | `stopped` | `1` 停表，`0` 否 |
| `9` | `1` | `uint8` | `gamePhase` | 比赛阶段 |
| `10` | `1` | `uint8` | `state` | 比赛状态 |
| `11` | `1` | `uint8` | `setPlay` | 定位球状态 |
| `12` | `1` | `uint8` | `firstHalf` | `1` 上半场，`0` 否 |
| `13` | `1` | `uint8` | `kickingTeam` | 当前开球/罚球队伍编号 |
| `14` | `2` | `int16_le` | `secsRemaining` | 主计时器剩余秒数 |
| `16` | `2` | `int16_le` | `secondaryTime` | 次级计时器秒数 |
| `18` | `90` | `TeamInfo` | `teams[0]` | 左侧队伍或按 side mapping 排列后的第 1 队 |
| `108` | `90` | `TeamInfo` | `teams[1]` | 第 2 队 |

## 4. TeamInfo 完整字段长度表

`TeamInfo` 总长度为：

- `10 + 20 * 4 = 90` 字节

其中：

- 前 10 字节为队伍固定字段
- `players[20]` 共 80 字节

### TeamInfo 字段偏移表

以下偏移为 **相对于 TeamInfo 起始位置** 的局部偏移。

| 局部偏移 | 长度 | 类型 | 字段 | 说明 |
| --- | --- | --- | --- | --- |
| `0` | `1` | `uint8` | `teamNumber` | 队伍编号 |
| `1` | `1` | `uint8` | `fieldPlayerColour` | 场上球员颜色 |
| `2` | `1` | `uint8` | `goalkeeperColour` | 守门员颜色 |
| `3` | `1` | `uint8` | `goalkeeper` | 守门员球员号 |
| `4` | `1` | `uint8` | `score` | 比分 |
| `5` | `1` | `uint8` | `penaltyShot` | 点球次数/计数 |
| `6` | `2` | `uint16_le` | `singleShots` | 点球结果位图 |
| `8` | `2` | `uint16_le` | `messageBudget` | 剩余消息预算 |
| `10` | `80` | `RobotInfo[20]` | `players` | 20 名球员状态 |

### TeamInfo 的绝对偏移

#### `teams[0]`

| 字段 | 绝对偏移 |
| --- | --- |
| `teams[0].teamNumber` | `18` |
| `teams[0].fieldPlayerColour` | `19` |
| `teams[0].goalkeeperColour` | `20` |
| `teams[0].goalkeeper` | `21` |
| `teams[0].score` | `22` |
| `teams[0].penaltyShot` | `23` |
| `teams[0].singleShots` | `24` |
| `teams[0].messageBudget` | `26` |
| `teams[0].players[0]` | `28` |
| `teams[0].players[19]` | `104` |

#### `teams[1]`

| 字段 | 绝对偏移 |
| --- | --- |
| `teams[1].teamNumber` | `108` |
| `teams[1].fieldPlayerColour` | `109` |
| `teams[1].goalkeeperColour` | `110` |
| `teams[1].goalkeeper` | `111` |
| `teams[1].score` | `112` |
| `teams[1].penaltyShot` | `113` |
| `teams[1].singleShots` | `114` |
| `teams[1].messageBudget` | `116` |
| `teams[1].players[0]` | `118` |
| `teams[1].players[19]` | `194` |

## 5. RobotInfo 完整字段长度表

每个球员 `RobotInfo` 固定长度：

- `4` 字节

### RobotInfo 字段偏移表

以下偏移为 **相对于单个 RobotInfo 起始位置** 的局部偏移。

| 局部偏移 | 长度 | 类型 | 字段 | 说明 |
| --- | --- | --- | --- | --- |
| `0` | `1` | `uint8` | `penalty` | 处罚类型 |
| `1` | `1` | `uint8` | `secsTillUnpenalised` | 距离解除处罚还剩秒数 |
| `2` | `1` | `uint8` | `warnings` | 警告次数 |
| `3` | `1` | `uint8` | `cautions` | 黄牌次数 |

### 第 N 个球员偏移公式

某队第 `n` 个球员（从 0 开始）在 `players` 数组中的偏移：

```text
player_offset = team_base + 10 + n * 4
```

其中：

- `team_base = 18` 表示 `teams[0]`
- `team_base = 108` 表示 `teams[1]`

例如：

- `teams[0].players[0].penalty` 在偏移 `28`
- `teams[0].players[7].penalty` 在偏移 `56`
- `teams[1].players[0].penalty` 在偏移 `118`

## 6. RoboCupGameControlData 完整长度拆解

### 顶层固定区域

| 字段 | 长度 |
| --- | --- |
| `header` | `4` |
| `version` | `1` |
| `packetNumber` | `1` |
| `playersPerTeam` | `1` |
| `competitionType` | `1` |
| `stopped` | `1` |
| `gamePhase` | `1` |
| `state` | `1` |
| `setPlay` | `1` |
| `firstHalf` | `1` |
| `kickingTeam` | `1` |
| `secsRemaining` | `2` |
| `secondaryTime` | `2` |
| 小计 | `18` |

### 单个 TeamInfo

| 字段 | 长度 |
| --- | --- |
| `teamNumber` | `1` |
| `fieldPlayerColour` | `1` |
| `goalkeeperColour` | `1` |
| `goalkeeper` | `1` |
| `score` | `1` |
| `penaltyShot` | `1` |
| `singleShots` | `2` |
| `messageBudget` | `2` |
| `players[20]` | `80` |
| 小计 | `90` |

### 总长度

```text
18 + 90 + 90 = 198 bytes
```

## 7. RoboCupGameControlReturnData 完整字段长度表

状态回传消息对应：

- `struct RoboCupGameControlReturnData`

总长度为：

- `32` 字节

长度拆解如下：

| 字段 | 长度 |
| --- | --- |
| `header[4]` | `4` |
| `version` | `1` |
| `playerNum` | `1` |
| `teamNum` | `1` |
| `fallen` | `1` |
| `pose[3]` | `12` |
| `ballAge` | `4` |
| `ball[2]` | `8` |
| 总计 | `32` |

## 8. RoboCupGameControlReturnData 偏移表

| 偏移 | 长度 | 类型 | 字段 | 说明 |
| --- | --- | --- | --- | --- |
| `0` | `4` | `char[4]` | `header` | 固定为 `RGrt` |
| `4` | `1` | `uint8` | `version` | 固定为 `4` |
| `5` | `1` | `uint8` | `playerNum` | 球员编号，从 1 开始 |
| `6` | `1` | `uint8` | `teamNum` | 队伍编号 |
| `7` | `1` | `uint8` | `fallen` | `0` / `1` |
| `8` | `4` | `float_le` | `pose[0]` | x |
| `12` | `4` | `float_le` | `pose[1]` | y |
| `16` | `4` | `float_le` | `pose[2]` | theta |
| `20` | `4` | `float_le` | `ballAge` | 上次见球到现在的秒数 |
| `24` | `4` | `float_le` | `ball[0]` | 球相对机器人 x |
| `28` | `4` | `float_le` | `ball[1]` | 球相对机器人 y |

## 9. Monitor Request 偏移表

Monitor Request 总长度固定为 `5` 字节。

| 偏移 | 长度 | 类型 | 字段 | 说明 |
| --- | --- | --- | --- | --- |
| `0` | `4` | `char[4]` | `header` | 固定为 `RGTr` |
| `4` | `1` | `uint8` | `version` | 固定为 `0` |

## 10. Forwarded Status Message 偏移表

GameController 向 monitor 转发状态消息时，格式为：

```text
4字节源IPv4地址 + 32字节原始状态消息
```

总长度为：

- `36` 字节

| 偏移 | 长度 | 类型 | 字段 | 说明 |
| --- | --- | --- | --- | --- |
| `0` | `4` | `uint8[4]` | `sourceIpv4` | 机器人发送者 IPv4 地址 |
| `4` | `32` | `bytes` | `statusPayload` | 原始 `RoboCupGameControlReturnData` |

## 11. 十六进制报文示例

下面给出两份可用于对照偏移表的完整样例：

- 一份 `RoboCupGameControlData` monitor 版控制消息样例，头部为 `RGTD`
- 一份 `RoboCupGameControlReturnData` 状态回传样例，头部为 `RGrt`

### 11.1 Control Message 十六进制示例

这个示例表示一条长度为 `198` 字节的 monitor 控制消息，含义大致如下：

- Header = `RGTD`
- Version = `19`
- Packet Number = `1`
- Players Per Team = `7`
- Competition Type = `0`（small）
- Stopped = `0`
- Game Phase = `0`（normal）
- State = `3`（playing）
- Set Play = `0`
- First Half = `1`
- Kicking Team = `1`
- Secs Remaining = `600`
- Secondary Time = `0`
- Team 0:
  - teamNumber = `1`
  - fieldPlayerColour = `0`（blue）
  - goalkeeperColour = `2`（yellow）
  - goalkeeper = `1`
  - score = `2`
  - penaltyShot = `0`
  - singleShots = `0`
  - messageBudget = `1200`
- Team 1:
  - teamNumber = `2`
  - fieldPlayerColour = `1`（red）
  - goalkeeperColour = `3`（black）
  - goalkeeper = `1`
  - score = `1`
  - penaltyShot = `0`
  - singleShots = `0`
  - messageBudget = `1200`
- 两队 20 名球员状态都填 0

```text
0000: 52 47 54 44 13 01 07 00 00 00 03 00 01 01 58 02
0010: 00 00 01 00 02 01 02 00 00 00 B0 04 00 00 00 00
0020: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
0030: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
0040: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
0050: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
0060: 00 00 00 00 00 00 00 00 00 00 00 00 02 01 03 01
0070: 01 00 00 00 B0 04 00 00 00 00 00 00 00 00 00 00
0080: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
0090: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
00A0: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
00B0: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
00C0: 00 00 00 00 00 00
```

### 11.2 Status Message 十六进制示例

这个示例表示一条长度为 `32` 字节的状态回传消息，含义大致如下：

- Header = `RGrt`
- Version = `4`
- Player Num = `3`
- Team Num = `1`
- Fallen = `0`
- Pose = `(1250.0, -340.5, 1.5707964)`
- Ball Age = `0.8`
- Ball = `(420.0, -35.0)`

```text
0000: 52 47 72 74 04 03 01 00 00 40 9C 44 00 40 AA C3
0010: DB 0F C9 3F CD CC 4C 3F 00 00 D2 43 00 00 0C C2
```

## 12. Team Message 偏移说明

Team Message 在这个仓库里不定义内部负载格式，因此没有统一字段偏移表。

约束只有：

- 端口：`10000 + teamNumber`
- 最大长度：`512` 字节

所以第三方接入时，你只能将其视为：

- 无头部
- 无版本号
- 任意二进制 payload

## 13. Python 对接示例

下面给出三类常见示例：

1. 发送 Monitor Request
2. 解析 Status Message
3. 接收并解析 Control Message

### 13.1 发送 Monitor Request

```python
import socket

GC_IP = "10.0.0.2"
GC_MONITOR_REQUEST_PORT = 3636

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
payload = b"RGTr" + bytes([0])
sock.sendto(payload, (GC_IP, GC_MONITOR_REQUEST_PORT))
print("Monitor request sent")
```

### 13.2 解析 Status Message

```python
import struct

STATUS_FORMAT = "<4sBBBBfff fff"
STATUS_SIZE = 32

def parse_status_message(data: bytes):
    if len(data) != STATUS_SIZE:
        raise ValueError(f"unexpected status message length: {len(data)}")

    header, version, player_num, team_num, fallen, pose_x, pose_y, pose_theta, ball_age, ball_x, ball_y = struct.unpack(
        STATUS_FORMAT, data
    )

    if header != b"RGrt":
        raise ValueError(f"unexpected header: {header!r}")
    if version != 4:
        raise ValueError(f"unexpected version: {version}")

    return {
        "player_num": player_num,
        "team_num": team_num,
        "fallen": bool(fallen),
        "pose": (pose_x, pose_y, pose_theta),
        "ball_age": ball_age,
        "ball": (ball_x, ball_y),
    }
```

### 13.3 接收 Status Message

```python
import socket

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(("0.0.0.0", 3939))

while True:
    data, addr = sock.recvfrom(1024)
    try:
        status = parse_status_message(data)
        print(addr, status)
    except Exception as e:
        print("invalid status message:", addr, e)
```

### 13.4 解析 Control Message

控制消息较长，通常建议分段解析。

```python
import struct

CONTROL_SIZE = 198
TEAM_SIZE = 90
PLAYER_SIZE = 4

def parse_robot_info(data: bytes, offset: int):
    penalty, secs_till_unpenalized, warnings, cautions = struct.unpack_from("<BBBB", data, offset)
    return {
        "penalty": penalty,
        "secs_till_unpenalized": secs_till_unpenalized,
        "warnings": warnings,
        "cautions": cautions,
    }

def parse_team_info(data: bytes, offset: int):
    (
        team_number,
        field_player_colour,
        goalkeeper_colour,
        goalkeeper,
        score,
        penalty_shot,
        single_shots,
        message_budget,
    ) = struct.unpack_from("<BBBBBBHH", data, offset)

    players = []
    players_offset = offset + 10
    for i in range(20):
        players.append(parse_robot_info(data, players_offset + i * PLAYER_SIZE))

    return {
        "team_number": team_number,
        "field_player_colour": field_player_colour,
        "goalkeeper_colour": goalkeeper_colour,
        "goalkeeper": goalkeeper,
        "score": score,
        "penalty_shot": penalty_shot,
        "single_shots": single_shots,
        "message_budget": message_budget,
        "players": players,
    }

def parse_control_message(data: bytes):
    if len(data) != CONTROL_SIZE:
        raise ValueError(f"unexpected control message length: {len(data)}")

    (
        header,
        version,
        packet_number,
        players_per_team,
        competition_type,
        stopped,
        game_phase,
        state,
        set_play,
        first_half,
        kicking_team,
        secs_remaining,
        secondary_time,
    ) = struct.unpack_from("<4sBBBBBBBBBBhh", data, 0)

    if header not in (b"RGme", b"RGTD"):
        raise ValueError(f"unexpected header: {header!r}")
    if version != 19:
        raise ValueError(f"unexpected version: {version}")

    return {
        "header": header.decode("ascii"),
        "version": version,
        "packet_number": packet_number,
        "players_per_team": players_per_team,
        "competition_type": competition_type,
        "stopped": bool(stopped),
        "game_phase": game_phase,
        "state": state,
        "set_play": set_play,
        "first_half": bool(first_half),
        "kicking_team": kicking_team,
        "secs_remaining": secs_remaining,
        "secondary_time": secondary_time,
        "teams": [
            parse_team_info(data, 18),
            parse_team_info(data, 108),
        ],
    }
```

### 13.5 接收控制消息

```python
import socket

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
sock.bind(("0.0.0.0", 3838))

while True:
    data, addr = sock.recvfrom(2048)
    try:
        message = parse_control_message(data)
        print(addr, message["header"], message["state"], message["secs_remaining"])
    except Exception as e:
        print("invalid control message:", addr, e)
```

## 14. Python 实时监听 monitor 的完整脚本

仓库中已经补了一个可以直接运行的脚本：

- [scripts/monitor_listener.py](/d:/Deskpot/GameController/scripts/monitor_listener.py:1)

它会完成以下事情：

1. 向 GameController 发送 `Monitor Request`
2. 监听 `3838/udp` 上的 `RGTD` true control message
3. 监听 `3940/udp` 上的 forwarded status message
4. 实时打印比赛状态、比分和机器人状态

示例运行方式：

```powershell
python .\scripts\monitor_listener.py --gc-ip 10.0.0.2
```

如果 GameController 和脚本在同一台机器上，也可以使用：

```powershell
python .\scripts\monitor_listener.py --gc-ip 127.0.0.1
```

## 15. C++ 对接示例

下面示例采用最稳妥方式：

- 用 `recvfrom`
- 收到字节后手工 `memcpy` 到结构体
- 假定与协议一致的小端环境

如果要做跨平台/跨字节序兼容，建议不要直接 `reinterpret_cast`，而是逐字段解析。

### 15.1 发送 Monitor Request

```cpp
#include <array>
#include <cstdint>
#include <cstring>
#include <iostream>

#ifdef _WIN32
#include <winsock2.h>
#include <ws2tcpip.h>
#pragma comment(lib, "Ws2_32.lib")
#else
#include <arpa/inet.h>
#include <sys/socket.h>
#include <unistd.h>
#endif

int main() {
#ifdef _WIN32
  WSADATA wsa_data;
  WSAStartup(MAKEWORD(2, 2), &wsa_data);
#endif

  int sock = socket(AF_INET, SOCK_DGRAM, 0);
  if (sock < 0) {
    std::cerr << "socket failed\n";
    return 1;
  }

  sockaddr_in addr{};
  addr.sin_family = AF_INET;
  addr.sin_port = htons(3636);
  inet_pton(AF_INET, "10.0.0.2", &addr.sin_addr);

  std::array<std::uint8_t, 5> request = {'R', 'G', 'T', 'r', 0};
  sendto(sock,
         reinterpret_cast<const char*>(request.data()),
         static_cast<int>(request.size()),
         0,
         reinterpret_cast<sockaddr*>(&addr),
         sizeof(addr));

  std::cout << "monitor request sent\n";

#ifdef _WIN32
  closesocket(sock);
  WSACleanup();
#else
  close(sock);
#endif
  return 0;
}
```

### 15.2 解析 Status Message

```cpp
#include <array>
#include <cstdint>
#include <cstring>
#include <iostream>

struct StatusMessage {
  char header[4];
  std::uint8_t version;
  std::uint8_t player_num;
  std::uint8_t team_num;
  std::uint8_t fallen;
  float pose[3];
  float ball_age;
  float ball[2];
};

static_assert(sizeof(StatusMessage) == 32, "StatusMessage size must be 32");

bool parse_status_message(const std::uint8_t* data, std::size_t len, StatusMessage& out) {
  if (len != 32) {
    return false;
  }

  std::memcpy(&out, data, 32);

  if (std::memcmp(out.header, "RGrt", 4) != 0) {
    return false;
  }
  if (out.version != 4) {
    return false;
  }

  return true;
}
```

### 15.3 接收 Status Message

```cpp
#include <array>
#include <cstdint>
#include <cstring>
#include <iostream>

#ifdef _WIN32
#include <winsock2.h>
#include <ws2tcpip.h>
#pragma comment(lib, "Ws2_32.lib")
#else
#include <arpa/inet.h>
#include <sys/socket.h>
#include <unistd.h>
#endif

int main() {
#ifdef _WIN32
  WSADATA wsa_data;
  WSAStartup(MAKEWORD(2, 2), &wsa_data);
#endif

  int sock = socket(AF_INET, SOCK_DGRAM, 0);
  if (sock < 0) {
    std::cerr << "socket failed\n";
    return 1;
  }

  sockaddr_in bind_addr{};
  bind_addr.sin_family = AF_INET;
  bind_addr.sin_port = htons(3939);
  bind_addr.sin_addr.s_addr = INADDR_ANY;

  if (bind(sock, reinterpret_cast<sockaddr*>(&bind_addr), sizeof(bind_addr)) < 0) {
    std::cerr << "bind failed\n";
    return 1;
  }

  std::array<std::uint8_t, 1024> buf{};
  while (true) {
    sockaddr_in from{};
    socklen_t from_len = sizeof(from);
    int n = recvfrom(sock,
                     reinterpret_cast<char*>(buf.data()),
                     static_cast<int>(buf.size()),
                     0,
                     reinterpret_cast<sockaddr*>(&from),
                     &from_len);
    if (n <= 0) {
      continue;
    }

    StatusMessage msg{};
    if (parse_status_message(buf.data(), static_cast<std::size_t>(n), msg)) {
      std::cout << "team=" << static_cast<int>(msg.team_num)
                << " player=" << static_cast<int>(msg.player_num)
                << " fallen=" << static_cast<int>(msg.fallen)
                << " ball_age=" << msg.ball_age << "\n";
    }
  }
}
```

### 15.4 解析 Control Message 的建议

C++ 侧不建议直接把 `RoboCupGameControlData` 用本地结构体强行映射后长期依赖，因为：

- 不同编译器的结构体对齐规则可能存在差异
- 后续协议升级时风险更大

更稳妥的方式是：

1. 先校验 `198` 字节长度
2. 校验前 4 字节头部是否为 `RGme` 或 `RGTD`
3. 校验版本是否为 `19`
4. 按固定偏移读取字段
5. 对 `teams[0]` 从偏移 `18` 开始解析
6. 对 `teams[1]` 从偏移 `108` 开始解析

示例：

```cpp
#include <cstdint>
#include <cstring>

std::uint16_t read_u16_le(const std::uint8_t* p) {
  return static_cast<std::uint16_t>(p[0]) |
         (static_cast<std::uint16_t>(p[1]) << 8);
}

std::int16_t read_i16_le(const std::uint8_t* p) {
  return static_cast<std::int16_t>(read_u16_le(p));
}

bool parse_control_header(const std::uint8_t* data, std::size_t len) {
  if (len != 198) {
    return false;
  }
  if (std::memcmp(data, "RGme", 4) != 0 && std::memcmp(data, "RGTD", 4) != 0) {
    return false;
  }
  if (data[4] != 19) {
    return false;
  }

  std::uint8_t packet_number = data[5];
  std::uint8_t state = data[10];
  std::int16_t secs_remaining = read_i16_le(data + 14);

  (void)packet_number;
  (void)state;
  (void)secs_remaining;
  return true;
}
```

## 16. 对接建议

如果你要写第三方客户端，建议按以下优先级来：

1. 对 `Monitor Request`、`Status Message`、`Control Message` 都先做长度检查
2. 所有多字节数值按 little-endian 读取
3. 对 `header` 和 `version` 做硬校验
4. Team Message 视为不透明字节流，不要假设它有固定格式
5. 如果需要可视化调试，优先先实现 `Status Message` 和 `Monitor Request`

## 17. 最小可用接入方案

如果你只是想快速接入一个外部监控程序，最小方案如下：

1. 向 `3636/udp` 发送 `RGTr + 0x00`
2. 在本地监听 `3838/udp`，接收 `RGTD` 头的 true control message
3. 在本地监听 `3940/udp`，接收 `4字节源IP + 原始状态消息`

这样就能在不参与机器人通信的前提下，拿到完整比赛状态和机器人状态回传。
