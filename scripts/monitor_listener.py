#!/usr/bin/env python3
"""Minimal GameController monitor client.

Features:
- sends monitor registration requests to the GameController
- listens for true control messages on UDP/3838
- listens for forwarded status messages on UDP/3940
- prints concise live updates to stdout

Usage:
    python ./scripts/monitor_listener.py --gc-ip 10.0.0.2
"""

from __future__ import annotations

import argparse
import select
import socket
import struct
import time
from typing import Dict, Tuple


CONTROL_PORT = 3838
MONITOR_REQUEST_PORT = 3636
STATUS_FORWARD_PORT = 3940
MONITOR_REQUEST = b"RGTr" + bytes([0])
CONTROL_SIZE = 198
STATUS_SIZE = 32
FORWARDED_STATUS_SIZE = 4 + STATUS_SIZE
REGISTER_INTERVAL_SECONDS = 3.0


GAME_PHASES = {
    0: "normal",
    1: "penalty_shootout",
    2: "extra_time",
    3: "timeout",
}

STATES = {
    0: "initial",
    1: "ready",
    2: "set",
    3: "playing",
    4: "finished",
}

SET_PLAYS = {
    0: "none",
    1: "direct_free_kick",
    2: "indirect_free_kick",
    3: "penalty_kick",
    4: "throw_in",
    5: "goal_kick",
    6: "corner_kick",
}

COLORS = {
    0: "blue",
    1: "red",
    2: "yellow",
    3: "black",
    4: "white",
    5: "green",
    6: "orange",
    7: "purple",
    8: "brown",
    9: "gray",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Listen to GameController monitor traffic.")
    parser.add_argument("--gc-ip", required=True, help="GameController IPv4 address")
    parser.add_argument("--bind-ip", default="0.0.0.0", help="Local bind address")
    parser.add_argument(
        "--register-interval",
        type=float,
        default=REGISTER_INTERVAL_SECONDS,
        help="Seconds between repeated monitor requests",
    )
    return parser.parse_args()


def make_udp_socket(bind_ip: str, port: int) -> socket.socket:
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind((bind_ip, port))
    sock.setblocking(False)
    return sock


def parse_robot_info(data: bytes, offset: int) -> Dict[str, int]:
    penalty, secs_till_unpenalized, warnings, cautions = struct.unpack_from("<BBBB", data, offset)
    return {
        "penalty": penalty,
        "secs_till_unpenalized": secs_till_unpenalized,
        "warnings": warnings,
        "cautions": cautions,
    }


def parse_team_info(data: bytes, offset: int) -> Dict[str, object]:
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
    for index in range(20):
        players.append(parse_robot_info(data, offset + 10 + index * 4))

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


def parse_control_message(data: bytes) -> Dict[str, object]:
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
        raise ValueError(f"unexpected control header: {header!r}")
    if version != 19:
        raise ValueError(f"unexpected control version: {version}")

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


def parse_status_message(data: bytes) -> Dict[str, object]:
    if len(data) != STATUS_SIZE:
        raise ValueError(f"unexpected status message length: {len(data)}")

    header, version, player_num, team_num, fallen = struct.unpack_from("<4sBBBB", data, 0)
    if header != b"RGrt":
        raise ValueError(f"unexpected status header: {header!r}")
    if version != 4:
        raise ValueError(f"unexpected status version: {version}")

    pose_x, pose_y, pose_theta = struct.unpack_from("<fff", data, 8)
    (ball_age,) = struct.unpack_from("<f", data, 20)
    ball_x, ball_y = struct.unpack_from("<ff", data, 24)

    return {
        "player_num": player_num,
        "team_num": team_num,
        "fallen": bool(fallen),
        "pose": (pose_x, pose_y, pose_theta),
        "ball_age": ball_age,
        "ball": (ball_x, ball_y),
    }


def parse_forwarded_status(data: bytes) -> Tuple[str, Dict[str, object]]:
    if len(data) != FORWARDED_STATUS_SIZE:
        raise ValueError(f"unexpected forwarded status length: {len(data)}")
    source_ip = socket.inet_ntoa(data[:4])
    status = parse_status_message(data[4:])
    return source_ip, status


def color_name(value: int) -> str:
    return COLORS.get(value, f"unknown({value})")


def print_control_summary(message: Dict[str, object]) -> None:
    teams = message["teams"]
    left = teams[0]
    right = teams[1]
    phase = GAME_PHASES.get(message["game_phase"], str(message["game_phase"]))
    state = STATES.get(message["state"], str(message["state"]))
    set_play = SET_PLAYS.get(message["set_play"], str(message["set_play"]))

    print(
        "[CONTROL]"
        f" header={message['header']}"
        f" packet={message['packet_number']}"
        f" phase={phase}"
        f" state={state}"
        f" set_play={set_play}"
        f" stopped={int(message['stopped'])}"
        f" first_half={int(message['first_half'])}"
        f" kick_team={message['kicking_team']}"
        f" remaining={message['secs_remaining']}"
        f" secondary={message['secondary_time']}"
        f" left=team{left['team_number']}({left['score']},fp={color_name(left['field_player_colour'])},gk={color_name(left['goalkeeper_colour'])},budget={left['message_budget']})"
        f" right=team{right['team_number']}({right['score']},fp={color_name(right['field_player_colour'])},gk={color_name(right['goalkeeper_colour'])},budget={right['message_budget']})"
    )


def print_status_summary(source_ip: str, status: Dict[str, object]) -> None:
    pose_x, pose_y, pose_theta = status["pose"]
    ball_x, ball_y = status["ball"]
    print(
        "[STATUS]"
        f" source={source_ip}"
        f" team={status['team_num']}"
        f" player={status['player_num']}"
        f" fallen={int(status['fallen'])}"
        f" pose=({pose_x:.1f},{pose_y:.1f},{pose_theta:.3f})"
        f" ball_age={status['ball_age']:.2f}"
        f" ball=({ball_x:.1f},{ball_y:.1f})"
    )


def main() -> None:
    args = parse_args()

    request_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    control_socket = make_udp_socket(args.bind_ip, CONTROL_PORT)
    status_socket = make_udp_socket(args.bind_ip, STATUS_FORWARD_PORT)

    last_register = 0.0

    print(
        f"Listening for monitor traffic on {args.bind_ip}:{CONTROL_PORT} and {args.bind_ip}:{STATUS_FORWARD_PORT}"
    )
    print(f"Registering against GameController at {args.gc_ip}:{MONITOR_REQUEST_PORT}")

    while True:
        now = time.time()
        if now - last_register >= args.register_interval:
            request_socket.sendto(MONITOR_REQUEST, (args.gc_ip, MONITOR_REQUEST_PORT))
            last_register = now

        readable, _, _ = select.select([control_socket, status_socket], [], [], 0.5)
        for sock in readable:
            data, _ = sock.recvfrom(4096)
            try:
                if sock is control_socket:
                    control = parse_control_message(data)
                    if control["header"] == "RGTD":
                        print_control_summary(control)
                else:
                    source_ip, status = parse_forwarded_status(data)
                    print_status_summary(source_ip, status)
            except Exception as exc:
                kind = "control" if sock is control_socket else "status"
                print(f"[WARN] invalid {kind} packet: {exc}")


if __name__ == "__main__":
    main()
